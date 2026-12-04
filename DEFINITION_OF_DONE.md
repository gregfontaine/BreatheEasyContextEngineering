# Definition of Done（完了の定義）

言語 / Language: **[日本語](#日本語)** ｜ **[English](#english)**

---

## 日本語

このリポジトリへの変更は、すべてプルリクエスト（PR）で行います。PR は、次の6項目をすべて満たしたときに「完了」となり、main にマージできます。main への直接のコミットとプッシュは、GitHub のルールセットで禁止しています。

| #   | 項目                         | 内容                                                                                                   | 確認方法               |
| --- | ---------------------------- | ------------------------------------------------------------------------------------------------------ | ---------------------- |
| 1   | ファイルが開ける             | Word・Excel・PowerPoint・PDF・テキストがすべて壊れずに開ける                                           | 自動                   |
| 2   | 種明かしのメモがない         | 資料フォルダ内に、データが架空・デモ用・想定値であることを示す記述がない                               | 自動（キーワード検査） |
| 3   | 対になるファイルがそろっている | 投資家向けピッチの PowerPoint を変えたら、同じ PR で PDF も更新する（逆も同様）                        | 自動                   |
| 4   | 時系列と数字が一致している   | 日付・人数・金額・人物・機能などが資料間で矛盾しない。照合した資料と項目を PR に書く                   | 手動（PR のチェック欄） |
| 5   | README が正確                | 収録資料や設定が変わったら、日本語と英語の両方を更新する                                               | 手動（PR のチェック欄） |
| 6   | PR に説明がある              | 何を・なぜ変えたか、どう確認したかを PR に書く                                                         | 自動＋手動             |

### チェックの仕組み

- GitHub Actions の「Definition of Done」チェックが、すべての PR で、プッシュのたびと PR の説明が編集されるたびに実行されます。
- 項目1〜3はスクリプト（`.github/scripts/check_dod.py`）が確認します。
- 項目4〜6は、PR テンプレートのチェック欄で確認します。未チェックの欄が1つでも残っていると失敗します。項目6は、説明の「変更内容」「理由」「確認したこと」が空でないこともスクリプトが確認します。
- 当てはまらない項目は、チェックを入れたうえで「対象外」と理由を書きます。
- このチェックが通らない PR は main にマージできません。

### この定義を変えるとき

この文書と `.github/scripts/check_dod.py` の変更も、ほかの変更と同じく PR で行い、両方をそろえて更新します。

---

## English

Every change to this repository goes through a pull request (PR). A PR is done, and can merge into main, only when it meets all six items below. Direct commits and pushes to main are blocked by a GitHub ruleset.

| #   | Item                        | What it means                                                                                              | How it is checked       |
| --- | --------------------------- | ---------------------------------------------------------------------------------------------------------- | ----------------------- |
| 1   | Files open                  | Every Word, Excel, PowerPoint, PDF and text file opens without errors                                      | Automated               |
| 2   | No giveaway notes           | Nothing in the document folders says the data is fictional, made for a demo, or assumed                   | Automated (keyword scan) |
| 3   | Paired files stay in sync   | If the investor pitch PowerPoint changes, its PDF changes in the same PR, and the other way round          | Automated               |
| 4   | Timeline and numbers agree  | Dates, counts, amounts, people and features do not contradict each other across documents. The PR lists what was compared | Manual (PR checklist)   |
| 5   | README stays accurate       | When the contents or the scenario change, both the Japanese and English sections are updated               | Manual (PR checklist)   |
| 6   | The PR explains itself      | The PR says what changed, why, and how it was verified                                                     | Automated and manual    |

### How the check works

- A GitHub Actions check named "Definition of Done" runs on every PR, on each push and each edit to the PR description.
- Items 1 to 3 are checked by a script, `.github/scripts/check_dod.py`.
- Items 4 to 6 are ticked in the PR template's checklist. The check fails if any box is left unticked. For item 6, the script also checks that the "What changed", "Why" and "How it was verified" sections are not empty.
- If an item does not apply, tick it and write "N/A" with the reason.
- A PR that fails this check cannot merge into main.

### Changing this definition

Changes to this document and to `.github/scripts/check_dod.py` also go through a PR, and the two are updated together.
