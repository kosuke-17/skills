---
name: ship-pr
description: "type/issue-N-slug" 形式の新規ブランチを作成し、origin へプッシュして、リンクされた Issue を閉じる本文を持つ GitHub プルリクエストを作成する。ステージングとコミットは conventional-commit スキルに委譲する。実装を終えたユーザーが PR で出荷したいとき、gh pr create、git push、Issue 連携、Closes #N、または Cursor からの自動 PR 作成を求めるときに使用する。
disable-model-invocation: true
---

# ship-pr

## 使用するタイミング

以下の場合にこのワークフローを使用する:

- 実装が完了し、ユーザーが自動で PR を作成したいとき
- ユーザーが git add、commit、push、そして `gh pr create` で Issue を連携するよう求めたとき
- ユーザーが `Closes #N` によってマージ時に自動で Issue を閉じたいとき
- ユーザーが明示的に「ship-pr」を呼び出したとき

履歴の書き換え（`--force`、フック対応を除く `--amend`）、コミットの消去、**禁止事項** に記載された破壊的な git 操作にはこのワークフローを **使用しない**。

ステージングとコミットのみを行う場合は、代わりに [conventional-commit](../conventional-commit/SKILL.md) を使用する。

## 事前チェック

ブランチ作成やプッシュの前に:

1. ワークツリーを確認する: `git status` と `git diff --stat`（必要に応じて実質的な `git diff` も）。
2. 現在のブランチを確認する: `git branch --show-current`。
3. シークレット / 環境変数: `.env` のような追跡されたシークレットファイル（通常は gitignore 対象）を **ステージングしない**。シークレットが意図せず未ステージ/ステージされている場合は、作業を止めてユーザーに伝える。
4. 続行する前にマージコンフリクトをローカルで解決する。

コミットするものが何もない場合は、ステータスを報告して停止する。

## Issue 番号の解決

Issue 番号を **この順序で** 解決し、`Closes #N` を設定する前に **ユーザーの明示的な確認** を得る:

1. **ブランチ名**: ブランチのスラッグや貼り付けられたコンテキストの中で `(?:issue-|#)(\d+)` にマッチさせる（例: `feat/issue-5-project-init`、ユーザーが「#12 に紐付けて」と言う場合）。
2. **会話**: 直近の TODO/Issue への言及、貼り付けられた Issue URL、以前のメッセージ中の「fixes #…」。
3. それでも曖昧、または候補が複数ある場合は、候補を列挙してユーザーに選択してもらう。

テキスト抽出用の正規表現ヒント:

```regex
(?:issue-|#)(\d+)
```

最終的な Issue 番号を黙って推測してはならない。

## ワークフロー（順番に実行）

1. PR の説明用に、後で使うためステージ済み/未ステージの変更を要約する。
2. **Issue 番号** をユーザーに確認する（「Issue 番号の解決」参照）。
3. **必ず現在の HEAD から新しいブランチを作成する**（すでに別のフィーチャーブランチにいる場合でも）:

   ```bash
   git switch -c <type>/issue-<N>-<short-slug>
   ```

   例: `feat/issue-5-project-init`、`fix/issue-12-worker-retry`。適切な場合は Conventional Commit の `type`（`feat`、`fix`、`chore`、`docs` など）を使用する。

4. [conventional-commit](../conventional-commit/SKILL.md) を使ってステージングとコミットを行う。

5. アップストリームのブランチ追跡付きでプッシュする:

   ```bash
   git push -u origin HEAD
   ```

6. `gh pr create` で PR を作成する。本文は必ずクロージングキーワード + Issue で終える:

   ```
   ...
   Closes #<N>
   ```

   本文には HEREDOC を推奨する。デフォルトのベースブランチ: リポジトリのデフォルト（ユーザーが指定しない限り `--base` なしで `gh pr create`）。

7. PR の URL を返す（オプションで `gh pr view --web` の案内も）。

リポジトリに関する注意: プロジェクトが Issue のラベル付け / ロードマップの規約（例: `docs/development/github-project-roadmap.md`）を定義している場合は、それがあればそれに従う。なければリポジトリのデフォルトラベルを使用する。

## PR 本文テンプレート

```markdown
## Summary

-

## Test plan

- [ ]

Closes #<N>
```

ユーザーの確認後に `<N>` を置き換える。

## 失敗時の対応

- **フックが失敗する**: [conventional-commit](../conventional-commit/SKILL.md) の失敗時対応に従う。
- **プッシュが拒否される**: `git fetch` して確認する。マージ/リベースでの解決は **ユーザーが優先する戦略を確認した後にのみ** 行う。このスキルはフォースプッシュよりもアップストリームからのマージコミットを優先する。
- **gh pr create が失敗する**: `gh auth status` を確認する。ブランチがプッシュされていることを確認する。タイトル/本文の競合を修正してから `gh pr create` を再実行する。

## Git + GitHub CLI 許可リスト

以下のコマンドはエージェントのポリシー向けに分類されている。このスキルと併せて Cursor の許可リストを設定する際は、このリストを優先する。

### 自動承認（通常の読み取り + ブランチ + 出荷 + ステータス）

```text
git status
git diff
git diff --stat
git diff --staged
git log
git show
git branch
git branch --show-current
git remote -v
git rev-parse
git ls-files
git config --get
git fetch
git switch
git switch -c
git checkout
git checkout -b
git add
git restore --staged
git commit
git push -u origin HEAD
git push origin
git stash
git stash list
git stash pop
gh issue list
gh issue view
gh issue create
gh issue comment
gh issue close
gh issue edit --add-label
gh pr list
gh pr view
gh pr create
gh pr edit
gh pr checks
gh pr comment
gh pr ready
gh repo view
gh label list
gh auth status
```

### 実行前にユーザーに確認する

```text
git push origin                          # 想定外のブランチ参照への -u なしプッシュ
git push                                   # リモート/ブランチが未指定で曖昧
git merge                                  # 不明瞭なケースで共有履歴に影響する現在ブランチへのマージ
git rebase                                 # コミットの再適用（コンフリクト / ポリシーのリスク）
git commit --amend                         # フックのみの修正に合意がある場合を除き、直前コミットの書き換え
gh pr merge                                # PR レビュアーのポリシーチェックなしのマージ
git branch -D                               # ローカルブランチの削除
git branch --delete                         # ローカルブランチの削除（リモートの prune は別途）
git reset                                   # コミットの破棄（危険なバリアント）
git clean                                   # 取り消せないファイル削除のリスク
git tag                                     # バージョニングへの影響
gh pr close                                 # PR ライフサイクルに破壊的
```

### このスキルでの禁止事項（提案しない）

```text
git push --force
git push -f
git push --force-with-lease
git reset --hard
git clean -fd
git clean -ndx                              # -f との組み合わせで誤用すると破壊的
git rebase -i
git commit --amend                          # フックのみの自動修正シナリオでユーザーが明示的に承認する場合を除く
git config                                  # 読み取り専用の `--get` を除く。ここで設定を変更してはならない
git update-ref                              # 安全機構を迂回する
gh repo delete
gh issue delete
gh pr close --delete-branch                 # 意図しないブランチの混乱
ANY push to protected default branch        # 通常は main/master。ユーザーが指示しない限り
```

**`main` / `master` / 保護されたデフォルトブランチへの直接プッシュ** は、このワークフローの外でユーザーが明示的な書面による指示で上書きしない限り、禁止として扱う。

## 注意事項

- GitHub が `Closes #N` で Issue を閉じるよう、PR のマージを優先する。単独の `gh issue close` を使う場合は、`gh issue close` が下記の許可リストに含まれていても、まずユーザーに口頭で意図を確認する。
- このスキルは許可リストを文書化するのみ。Cursor のグローバル設定（`settings.json` / MCP 許可リスト）は、同等の設定を望む場合ユーザーが手動で編集する必要がある。
