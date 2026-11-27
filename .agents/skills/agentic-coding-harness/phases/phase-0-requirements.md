# Phase 0: 要件確定

## 目的

agent harness が何をするものかを明文化する。曖昧なまま実装に入ると、後工程で手戻りが発生する。

## 作業手順

1. ユーザーに以下を確認する（不明な項目は仮定を置いて明記し、後で修正可能にする）:
   - **agent にやらせたいタスクの種類**: コード生成、バグ修正、リファクタリング、テスト作成、ドキュメント生成、etc.
   - **対象リポジトリの言語・フレームワーク**: TypeScript/React、Python/FastAPI、Go、etc.
   - **agent が使う必要のあるツール**: bash、ファイル読み書き、git、パッケージマネージャ、ブラウザ、etc.
   - **ネットワークアクセスの要否**: npm registry、pip、外部 API、etc.
   - **想定される実行頻度・並行度**: 1 回きり、CI パイプラインで毎回、複数タスク並列、etc.
   - **OS/アーキテクチャ依存**: Linux x86_64 前提か、ARM 対応が必要か
   - **既存のインフラ制約**: Docker 利用可否、ネットワーク制限、etc.

2. 確認結果を `REQUIREMENTS.md` に以下の構造で書き出す:

```markdown
# Requirements

## Task Types
- (agent にやらせるタスクの種類を列挙)

## Target Environment
- Language/Framework: ...
- OS/Arch: ...
- Infrastructure constraints: ...

## Required Tools
- (agent に渡す tool の候補を列挙。詳細定義は Phase 3)

## Network Requirements
- (必要な外部接続先を列挙。全遮断が理想だが現実的な妥協点を記載)

## Execution Model
- Frequency: ...
- Concurrency: ...
- Max execution time per task: ...

## Resource Limits (Initial Estimate)
- CPU: ...
- Memory: ...
- Disk: ...

## Open Questions
- (未確定事項をここに集約。Phase 1 以降で解決する)
```

3. ユーザーにレビューを依頼し、OK をもらう

## ゲート条件（Phase 0 → Phase 1 に進むための必須条件）

- [ ] `REQUIREMENTS.md` が作業ディレクトリのルートに存在する
- [ ] Task Types が 1 つ以上列挙されている
- [ ] Required Tools が 1 つ以上列挙されている
- [ ] Network Requirements が明記されている（「全遮断」も含む）
- [ ] Resource Limits の初期見積もりがある
- [ ] ユーザーがレビュー済み

## 注意事項

- この段階では実装コードを一切書かない
- 「とりあえず動くものが見たい」という要望があっても、Phase 0 を完了させてから進む
- 完璧な要件は不要。Open Questions に未確定事項を集めておけば、後フェーズで埋められる
