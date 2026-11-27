---
name: conventional-commit
description: git の変更をステージングし、Conventional Commits 形式（英語）でコミットする。事前チェック、HEREDOC によるメッセージ整形、フック失敗時の対応を含む。ユーザーが git add、git commit、コミットメッセージの作成、変更のステージング、または PR 前に Conventional Commits に従うことを求めたときに使用する。
disable-model-invocation: true
---

# conventional-commit

## 使用する場面

次のワークフローで使用する:

- ユーザーがローカルの変更をステージングしてコミットしたいとき
- ユーザーが英語の Conventional Commits メッセージを求めたとき
- 実装は完了しており、ユーザーが（PR 全体ではなく）コミットのみを求めているとき
- 他のスキル（例: ship-pr）がコミット手順をここに委譲したとき

履歴の書き換え（`--force`、フック対応を除く `--amend`）や、**禁止事項** に記載された破壊的な git 操作には、これを使用**しない**こと。

## 事前チェック

コミット前に:

1. ワークツリーを確認する: `git status` と `git diff --stat`（必要に応じて実質的な `git diff` も）。
2. 現在のブランチを確認する: `git branch --show-current`。
3. シークレット / env: `.env` のような追跡対象のシークレットファイル（通常は gitignore される）をステージング**しない**こと。意図せずシークレットがアンステージ／ステージされている場合は、作業を止めてユーザーに知らせる。
4. マージコンフリクトはローカルで解決してから続行する。

コミットするものがなければ、ステータスを報告して停止する。

## ワークフロー（この順で実行する）

1. ステージ済み／未ステージの変更を要約し、コミット本文にまとめる。
2. 関連ファイルをステージングする:

   ```bash
   git add ...
   ```

3. **英語の Conventional Commits** に必ず従ったメッセージでコミットする:

   ```
   type(scope): short imperative subject line

   - bullet body explaining why/what changed
   - reference risk or follow-ups if any
   ```

   整形を保つため HEREDOC を推奨する:

   ```bash
   git commit -m "$(cat <<'EOF'
   feat(web): add meeting list scaffold

   - wire layout and placeholders for API hooks
   - keep scope minimal until auth lands
   EOF
   )"
   ```

4. コミット後に `git status` を実行して成功を確認する。

## コミットメッセージ早見表

| type     | 使う場面                          |
| -------- | --------------------------------- |
| feat     | ユーザーから見える機能            |
| fix      | バグ修正                          |
| chore    | ツール、依存関係、非ユーザー向け  |
| docs     | ドキュメントのみ                  |
| refactor | 挙動を変えないリファクタリング    |
| test     | テストのみ                        |

## 失敗時の対応

- **フックが失敗した場合**: フックの出力を読み、ファイルを修正する。フックが明示的にステージ済みファイルを書き換え、かつ単一のコミットへの amend がチームの慣行に合致する場合を除き、`--amend` ではなく**新しいコミットを追加する**。それ以外の場合は amend を避ける。
- **コミットするものがない場合**: `git status` を報告して停止する。ユーザーが明示的に要求しない限り、空のコミットを作成しない。

## Git 許可リスト

以下のコマンドはエージェントのポリシー向けに分類されている。このスキルとあわせて Cursor の許可リストを設定する際は、このリストを優先する。

### 自動承認（日常的な read + stage + commit）

```text
git status
git diff
git diff --stat
git diff --staged
git log
git show
git branch
git branch --show-current
git ls-files
git add
git restore --staged
git commit
git stash
git stash list
git stash pop
```

### 実行前にユーザーへ確認

```text
git commit --amend                         # フックのみの修正で合意がない限り、直前のコミットを書き換える
git reset                                   # コミットの破棄（リスクの高いバリアント）
git clean                                   # 取り消せないファイル削除のリスク
```

### このスキルでは禁止（提案しない）

```text
git push --force
git push -f
git push --force-with-lease
git reset --hard
git clean -fd
git clean -ndx                              # -f との組み合わせで誤用すると破壊的
git rebase -i
git commit --amend                          # フックのみの自動修正シナリオでユーザーが明示的に承認した場合を除く
git config                                  # 読み取り専用の `--get` を除く。ここでは決して config を変更しない
```

## 補足

- 小さくレビューしやすいコミットを優先する。ユーザーが squash 戦略を求めた場合のみまとめる（squash マージは GitHub 側で処理され、ローカル履歴の書き換えでは行わない）。
- このスキルは許可リストを記載するのみ。Cursor のグローバル設定（`settings.json` / MCP 許可リスト）を揃えたい場合は、ユーザーが手動で編集する必要がある。
