---
name: agentic-harness-audit
description: agentic-coding-harnessスキルを使って構築中・構築済みのagent harnessプロジェクトが、そのスキルが定める8フェーズのゲート条件・成果物構造(REQUIREMENTS.md、THREAT_MODEL.md、.devcontainer/、harness/tools|policy|runtime|logging|state、harness/loop.ts等)に本当に沿っているかを静的に監査し、PASS/FAIL判定と是正指摘を含むレポートを出力する評価スキル。ユーザーが「harnessができているか評価して」「agentic-coding-harnessの監査をして」「このharnessはちゃんとフェーズ通りに作れているか確認して」「Phase 3まで終わっているかチェックして」「harnessの実装がTHREAT_MODELと食い違っていないか見て」「policyがdenylistだけになっていないか確認して」などと言った際、またagentic-coding-harnessでの作業が一区切りつきレビューが必要になったタイミングで必ず使用する。agentic-coding-harnessスキルと同じ .agents/skills/ 配下にペアで配置されていることが前提。
allowed-tools: ["Bash", "Read", "Write", "Glob", "Grep"]
---

# Harness Conformance Audit

`agentic-coding-harness` スキルが定めた設計(8フェーズ・ゲート条件・成果物構造)通りに、対象リポジトリの harness が実際に作られているかを検証するスキル。作った本人は「動いているから良し」と判断しがちだが、このスキルの価値は **フェーズを飛ばしていないか・成果物が抜けていないか・典型的な失敗パターンに陥っていないか** を、実装者とは独立した視点でチェックすることにある。

このスキルは監査専用で、監査対象コードを書き換えたり、devcontainer・テストを実行したりはしない（静的監査のみ）。実行系の確認が必要な項目は「⚠️ 要手動確認」として明示し、実際に確認してもらう。

## 前提条件

- 監査対象は `agentic-coding-harness` スキルを使って harness を構築している(構築した)リポジトリ
- 本スキルは `agentic-coding-harness` の兄弟スキルとして動作する。ゲート条件やフェーズ完了条件を二重管理しないため、判定基準は毎回 `../agentic-coding-harness/phases/phase-N-*.md` を直接読みに行く。このファイルにチェックリストを複製しない — `agentic-coding-harness` 側が更新されたら監査基準も自動的に追従する
- `REQUIREMENTS.md` すら存在しない(Phase 0 未着手)リポジトリに対しては、監査ではなく `agentic-coding-harness` の Phase 0 から始めるようユーザーに案内する

## 監査手順

### 1. 到達フェーズの検出

対象リポジトリのルートで以下を確認し、存在するものから最も進んだフェーズを特定する。歯抜け(例: Phase 4 の成果物はあるが Phase 2 の成果物がない)があれば、それ自体を問題として記録する — 後段のフェーズだけ真似て前段を飛ばした典型的な兆候。

| Phase | 存在確認するもの |
|---|---|
| 0 | `REQUIREMENTS.md` |
| 1 | `THREAT_MODEL.md` |
| 2 | `.devcontainer/devcontainer.json`, `.devcontainer/Dockerfile` |
| 3 | `harness/tools/` |
| 4 | `harness/policy/` |
| 5 | `harness/runtime/` |
| 6 | `harness/logging/`, `harness/state/` |
| 7 | `harness/loop.ts`, `harness/index.ts` |
| 8 | `tests/harness.spec.ts` |

### 2. フェーズごとのゲート条件チェック

Phase 0 から検出済みの最終フェーズまで、対応する `agentic-coding-harness/phases/phase-N-*.md` の「ゲート条件」または「Phase N 完了条件」セクションを実際に開いて読み、各チェック項目を対象リポジトリのコードと照らし合わせて判定する。

各項目は3値で判定する:

- ✅ **満たしている** — 該当ファイル:行を根拠として記録する
- ❌ **満たしていない** — 何が足りないか、どのファイルを見て判断したかを記録する
- ⚠️ **静的には判定不能、要手動確認** — 実際にテストを実行する・コンテナを起動する等でしか確認できない項目(例: 「unit test が全て pass する」「timeout が動作確認済み」)。存在しないと決めつけず、テスト実行結果やCI設定など間接的な証拠がないか探した上で判定する

推測や希望的観測で ✅ にしない。ファイルを実際に開いて中身を確認すること。

### 3. 失敗パターンの明示チェック

`agentic-coding-harness/SKILL.md` の「失敗パターン」セクションに列挙された5つの典型的な逸脱を、それぞれ具体的な判定方法で検出する。これらは「ゲート条件は形式的に満たしているが、設計思想には反している」というケースを拾うためのもの。

| # | 失敗パターン | 判定方法 |
|---|---|---|
| 1 | 設計フェーズを飛ばして先にコードを書く | `git log --follow --format=%aI -- REQUIREMENTS.md THREAT_MODEL.md` と `git log --follow --format=%aI -- harness/` を比較し、`harness/` 配下の最初のコミットが `REQUIREMENTS.md`/`THREAT_MODEL.md` の最初のコミットより早ければ NG。git 履歴がない/浅い場合は ⚠️ とする |
| 2 | allowlist ではなく denylist で始める | `harness/policy/` 配下を読み、allowlist 的な仕組み(許可パス・許可コマンドの列挙とそれ以外を拒否するデフォルト方針)が存在するか確認する。denylist(禁止パターンの列挙)しかなく、デフォルト allow になっている構造は NG |
| 3 | policy 層を tool 層の中に書く | `harness/tools/` 配下のファイルが権限判定・承認フック・allow/deny 判定などの policy ロジックを直接実装していないか確認する。tool は機能提供に徹し、`wrapWithPolicy` のような形で外側から policy が wrap する構造になっているべき |
| 4 | ログは後で足す | `git log --follow --diff-filter=A --format=%aI -- harness/logging/` の最初のコミット日時が、`harness/tools/` の実装(Phase 3)より大幅に遅い(Phase 6 相当まで存在しなかった)かを確認する。ログ機構の骨組みが Phase 3 時点で用意されていなければ NG |
| 5 | 統合テストを実走せずに完了と見なす | `tests/harness.spec.ts` に Phase 8 の3カテゴリ(正常系・異常系・攻撃系、特に policy が悪意ある入力を拒否することを検証するテスト)が実装されているか確認する。ファイルが存在するだけで実行された形跡(CI設定、直近の実行ログ、README への記載)がなければ ⚠️ とし、ユーザーに実行を促す |

git 履歴が使えない(浅いclone、git管理外など)場合は該当項目を無理に判定せず ⚠️ とし、その旨をレポートに明記する。

## レポート出力

- **出力先**: 対象リポジトリの `.claude/plans/`
- **ファイル名**: `YYYY-MM-DD-HHMMSS-harness-audit.eval.md`

### レポート構成

1. **サマリー** — 到達フェーズ、フェーズ別ゲート条件充足率、失敗パターン検出数、総合判定(PASS / FAIL / PASS(要手動確認あり))
2. **フェーズ別ゲート条件チェック結果** — フェーズごとにテーブルで ✅/❌/⚠️ と根拠を列挙
3. **失敗パターン検出結果** — 5項目それぞれの判定結果と根拠
4. **検出された問題** — ❌ および重要な ⚠️ について、ファイルパス:行番号、詳細、推奨される是正手順
5. **次のアクション**

## 判定基準

- **PASS**: 到達フェーズまでの全ゲート条件が ✅、かつ失敗パターンが1件も検出されない
- **PASS(要手動確認あり)**: ❌ は0件だが ⚠️ が残っている。実行確認が済めば PASS に格上げできる状態
- **FAIL**: ❌ が1件以上、または失敗パターンが1件以上検出される

歯抜けフェーズ(前段未完了のまま後段の成果物がある)は自動的に FAIL 扱いとする。

## 次のステップ

- **PASS**: 次のフェーズ、または最終レビューに進んでよい
- **PASS(要手動確認あり)**: ⚠️ 項目について実際にテスト実行・devcontainer起動などを行い、結果を踏まえて再監査する
- **FAIL**: 指摘された該当フェーズに差し戻し、修正後に再監査する。急いでいても該当フェーズを飛ばして次に進まない — それは `agentic-coding-harness` 自体が最も避けたいとしている挙動そのもの
