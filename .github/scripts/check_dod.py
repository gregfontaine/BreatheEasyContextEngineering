#!/usr/bin/env python3
"""Check a pull request against DEFINITION_OF_DONE.md.

Items 1-3 are checked from the files. Items 4-6 are checked from the PR
description. In GitHub Actions, PR_BODY, BASE_SHA and HEAD_SHA come from
the workflow. Run locally, the PR description can be passed with
--body-file, and changed files are compared against origin/main.
"""
import argparse
import html
import os
import pathlib
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA_DIRS = ["Context - Core", "Context - Additional", "Context - Slack"]
OFFICE = {".docx", ".xlsx", ".pptx"}
TEXT = {".md", ".txt", ".csv"}

# Item 2: wording that tells the reader the data is not real.
# デモ / demo and ダミー / dummy on their own are everyday words in the team's
# Slack (sprint review demos, placeholder numbers), so only "made for a demo"
# phrasing is flagged.
GIVEAWAYS = [
    r"デモ用の?(データ|資料)", r"想定値", r"想定インタビュー", r"架空",
    r"フィクション", r"研修用", r"教材", r"コンテキストエンジニアリング", r"サンプルデータ",
    r"\b(for|made for) (a|the) demo\b", r"\bdemo (data|dataset)\b",
    r"\bfictional\b", r"\bfictitious\b",
    r"context engineering", r"lorem ipsum", r"sample data",
]

# Item 3: files that must change together, as (one, other) suffixes of the same stem.
PAIRS = [(".pptx", ".pdf")]

# Items 4-6: checklist IDs that must be ticked in the PR description.
REQUIRED_IDS = ["DoD-4", "DoD-5", "DoD-6"]
REQUIRED_SECTIONS = ["What changed", "Why", "How it was verified"]

errors = []


def fail(item, message):
    errors.append(f"[{item}] {message}")


def data_files():
    for d in DATA_DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file():
                yield p


def read_texts(p):
    """Return (part, text) pairs for a file, raising if it cannot be opened."""
    out = []
    if p.suffix in OFFICE:
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            if bad:
                raise ValueError(f"corrupt zip member {bad}")
            for n in z.namelist():
                if n.endswith((".xml", ".rels")):
                    raw = z.read(n)
                    ET.fromstring(raw)
                    out.append((n, html.unescape(re.sub(r"<[^>]+>", "", raw.decode("utf-8")))))
    elif p.suffix == ".pdf":
        reader = PdfReader(p)
        for i, page in enumerate(reader.pages, 1):
            out.append((f"page {i}", page.extract_text() or ""))
        out.append(("metadata", " ".join(str(v) for v in (reader.metadata or {}).values())))
    elif p.suffix in TEXT:
        out.append(("text", p.read_text(encoding="utf-8")))
    return out


def check_files():
    for p in data_files():
        rel = p.relative_to(ROOT).as_posix()
        try:
            texts = read_texts(p)
        except Exception as e:  # any failure to open counts against item 1
            fail("1 Files open", f"{rel} cannot be opened: {e}")
            continue
        for part, text in texts:
            for pattern in GIVEAWAYS:
                for m in re.finditer(pattern, text, re.IGNORECASE):
                    snippet = text[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
                    fail("2 No giveaway notes", f"{rel} ({part}) matches '{pattern}': ...{snippet}...")


def changed_files(base, head):
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "diff", "--name-only", "-z", f"{base}...{head}"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.decode("utf-8")
    return {f for f in out.split("\0") if f}


def check_pairs(changed):
    for path in changed:
        p = pathlib.PurePosixPath(path)
        for a, b in PAIRS:
            for mine, other in ((a, b), (b, a)):
                if p.suffix != mine:
                    continue
                partner = p.with_suffix(other).as_posix()
                if (ROOT / partner).exists() and partner not in changed:
                    fail("3 Paired files", f"{path} changed but {partner} did not")


def check_body(body):
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.DOTALL)
    boxes = re.findall(r"^\s*[-*]\s*\[([ xX])\]\s*(.*)$", body, re.MULTILINE)
    for mark, label in boxes:
        if mark == " ":
            fail("4-6 Checklist", f"unticked box: {label.strip()}")
    for item in REQUIRED_IDS:
        if not any(item in label and mark in "xX" for mark, label in boxes):
            fail("4-6 Checklist", f"{item} is missing or not ticked in the PR description")
    sections = re.split(r"^##\s+", body, flags=re.MULTILINE)
    for name in REQUIRED_SECTIONS:
        match = [s for s in sections if s.splitlines() and name in s.splitlines()[0]]
        if not match or not "\n".join(match[0].splitlines()[1:]).strip():
            fail("6 PR explains itself", f"the '{name}' section is missing or empty")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--body-file", help="PR description to check, for local runs")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    check_files()

    base, head = os.environ.get("BASE_SHA"), os.environ.get("HEAD_SHA")
    if not base:
        base, head = "origin/main", "HEAD"
    check_pairs(changed_files(base, head))

    if args.body_file:
        body = pathlib.Path(args.body_file).read_text(encoding="utf-8")
    elif "PR_BODY" in os.environ:
        body = os.environ["PR_BODY"]
    else:
        body = None
    if body is None:
        print("No PR description given, so items 4 to 6 were not checked.")
    else:
        check_body(body)

    if errors:
        for e in errors:
            print(f"::error::{e}" if os.environ.get("GITHUB_ACTIONS") else f"FAIL {e}")
        print(f"\nDefinition of Done not met: {len(errors)} problem(s). See DEFINITION_OF_DONE.md.")
        return 1
    print("Definition of Done met.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
