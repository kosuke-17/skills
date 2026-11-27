---
name: cdd-process-verdict
description: 成果物評価と自律性レビューの結果から最終プロセス判定（GO / NEEDS_REVIEW / BLOCKED）を決定する。評価と自律性レビューの両方が完了した後に使用。
allowed-tools: ["Bash", "Read", "Write", "Glob", "Grep", "TodoWrite"]
---

# プロセス判定

成果物の品質と自律性の品質に基づいて、実装がコミット可能な状態かどうかを判定する。

## 入力

- 最新の評価レポート: `ls -t .claude/plans/*.eval.md 2>/dev/null | head -1`
- 最新の自律性レビュー: `ls -t .claude/plans/*.review.md 2>/dev/null | head -1`

いずれかが欠けている場合は、先に `/cdd-eval` と自律性レビューを実行するようユーザーに案内する。

---

## 判定マトリクス

| 成果物評価 | 自律性レビュー | プロセス判定 |
| --- | --- | --- |
| PASS | PASS | **GO** |
| PASS | FAIL | **NEEDS_REVIEW** |
| FAIL | PASS | **BLOCKED** |
| FAIL | FAIL | **BLOCKED** |

---

## 判定の意味

| 判定 | 意味 | 次のアクション |
| --- | --- | --- |
| GO | 成果物と自律性の両方が基準を満たしている | コミット/プッシュに進む |
| NEEDS_REVIEW | 実装は合格だが自律性に不確実性がある | コミット前に人的レビュー |
| BLOCKED | 品質またはプロセスに問題あり | 修正して再評価 |

---

## レポート出力

- **出力先**: `.claude/plans/`
- **ファイル名**: `YYYY-MM-DD-HHMMSS-{識別子}.verdict.md`

`docs/process/templates/process-verdict.md` のテンプレートがあれば使用する。

### レポート構成

1. **サマリー** — 成果物判定、自律性判定、プロセス判定
2. **次のアクション** — GO / NEEDS_REVIEW / BLOCKED と推奨手順
3. **振り返り** — 次のイテレーションに向けたメモ（任意）

---

## 次のステップ

- **GO**: 実装完了。コミット/プッシュに進む。
- **NEEDS_REVIEW**: コミット前に人的レビューを実施。
- **BLOCKED**: 問題を修正し、`/cdd-eval` と自律性レビューを再実行。
