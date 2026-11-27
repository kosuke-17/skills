---
name: agentic-coding-harness
description: Anthropic TypeScript SDK を使った自律コーディング agent の実行基盤(harness)を、devcontainer ベースでフェーズ制御しながら構築するためのスキル。ユーザーが「agent harness を作りたい」「自律 agent の実行環境を組みたい」「coding agent の sandbox を構築したい」「Claude agent loop を TS で書きたい」「agent に安全にコードを書かせたい」「tool_use の権限設計をしたい」などと言った際に必ず使用する。単なる agent 実装ではなく、sandbox・tool 層・policy・runtime・observability・安全性ゲートまで一式を設計・実装するケース全般に適用する。フェーズを飛ばさず、前フェーズの成果物が揃うまで次に進まないこと。
---

# Agentic Coding Harness

自律 coding agent を「**安全に・観測可能に・再現可能に**」動かすための実行基盤(harness)を、要件定義から統合テストまで 8 つのフェーズで段階的に構築するスキル。

Anthropic TypeScript SDK + devcontainer を標準構成として前提にしている。

## このスキルが目指すこと

一発で動く agent スクリプトを書くことではなく、agent が暴走・逸脱・権限侵害を起こさないための「harness(馬具)」を組むこと。**コードを書く前に、何を守るか・何を許すかを決める**というのが中心思想。

最終成果物は以下のディレクトリ構造:

```
.devcontainer/
  devcontainer.json         # sandbox 定義、mount、network 制限
  Dockerfile                # 実行環境
  post-create.sh            # 初期化
harness/
  config.ts                 # harness 全体設定(リソース上限、policy)
  tools/                    # agent に渡す tool 定義(bash, edit, read, ...)
  policy/                   # 安全性ゲート、allowlist/denylist
  runtime/                  # sandbox 起動、プロセス管理、timeout
  logging/                  # trace 収集、構造化ログ
  state/                    # タスク間状態管理、checkpoint
  loop.ts                   # Anthropic SDK を使った agent loop 本体
  index.ts                  # エントリポイント
tests/
  harness.spec.ts           # harness 自体のテスト
REQUIREMENTS.md             # Phase 0 の成果物
THREAT_MODEL.md             # Phase 1 の成果物
README.md                   # 使い方
```

## 厳格なフェーズ制御(最重要)

このスキルの核心は「**前フェーズのゲート条件を満たさない限り次に進まない**」という制約。ゲート条件は各 phase ファイルに明記されている。

コードを書きたくなっても、Phase 0〜1 の設計ドキュメントが揃うまでは一行も実装してはならない。これは frontend-dev-workflow と同じ思想で、agent harness は**設計の曖昧さがそのままセキュリティホールになる**ため。

各フェーズの詳細手順・テンプレート・ゲート条件は `phases/` 配下の対応ファイルに記載。このスキルが起動したら、現在地を確認した上で**該当フェーズのファイルを `view` で読んでから作業に入ること**。

## フェーズ一覧

| Phase | 名前 | 出力 | 詳細ファイル |
|---|---|---|---|
| 0 | 要件確定 | `REQUIREMENTS.md` | `phases/phase-0-requirements.md` |
| 1 | 脅威モデル策定 | `THREAT_MODEL.md` | `phases/phase-1-threat-model.md` |
| 2 | devcontainer 骨格 | `.devcontainer/` | `phases/phase-2-devcontainer.md` |
| 3 | ツール層実装 | `harness/tools/` | `phases/phase-3-tools.md` |
| 4 | policy 層実装 | `harness/policy/` | `phases/phase-4-policy.md` |
| 5 | runtime 層実装 | `harness/runtime/` | `phases/phase-5-runtime.md` |
| 6 | observability 層 | `harness/logging/` + `harness/state/` | `phases/phase-6-observability.md` |
| 7 | agent loop 組み立て | `harness/loop.ts` + `harness/index.ts` | `phases/phase-7-agent-loop.md` |
| 8 | 統合テスト | `tests/` + 実走検証 | `phases/phase-8-integration-test.md` |

## ゲート条件の概要

各フェーズを次に進める前に確認すべき条件の要約。詳細は各 phase ファイル参照。

- **Phase 0 → 1**: agent にやらせたいタスク種別・必要権限・OS 依存・想定負荷が `REQUIREMENTS.md` に明文化されている
- **Phase 1 → 2**: 守る対象(ホスト FS/鍵/ネット/課金 API)と人間承認が要る操作が `THREAT_MODEL.md` に列挙されている
- **Phase 2 → 3**: コンテナが起動し、agent が触れる領域と触れない領域が **mount level で物理的に分離**されている(policy 層での論理分離は後工程、ここでは物理分離が必須)
- **Phase 3 → 4**: 全 tool が Anthropic SDK の tool_use スキーマに準拠、各 tool に「必要権限・副作用・失敗時の挙動」が JSDoc で明記、全 tool が unit test 済
- **Phase 4 → 5**: policy が tool 呼び出しを wrap しており、denylist 違反で例外、破壊的操作で人間承認フック、policy 自体が unit test 済
- **Phase 5 → 6**: timeout・CPU/mem 上限・子プロセスのクリーンアップが動作確認済、異常系でも zombie プロセスが残らない
- **Phase 6 → 7**: 全 tool 呼び出しが構造化ログに残り、checkpoint からの再開が動作確認済
- **Phase 7 → 8**: agent loop が Anthropic SDK の `stop_reason` を正しく処理し、tool_use → tool_result の往復が成立、policy と runtime が loop 内で効いている
- **Phase 8 完了**: 悪意ある tool 呼び出しが policy で弾かれる / 正常タスクが完走する / ログが残る、の 3 条件を満たす

## 起動時の手順

このスキルが起動したら、以下の順序で動く:

1. **現在地の特定**: ユーザーの作業ディレクトリに `REQUIREMENTS.md` があるか、`.devcontainer/` があるか、`harness/` があるかを `view` で確認し、**どのフェーズから再開すべきか**を判断する
2. **該当フェーズの phase ファイルを読む**: 例えば Phase 3 から再開なら `phases/phase-3-tools.md` を `view` で開いてから作業に入る
3. **前フェーズのゲート条件を検証**: 該当フェーズの前提が満たされていなければ前のフェーズに差し戻す。ユーザーが「急いでるから飛ばして」と言っても飛ばさない。ここで譲るとこのスキルの意味がなくなる
4. **作業実行**: phase ファイルの手順に従って、templates/ や references/ を必要に応じて参照しながら実装する

## Reference ファイルの使い方

`references/` には深掘り資料を置いてある。該当箇所に差し掛かったら `view` で読む:

- `references/anthropic-sdk-notes.md` — Anthropic TypeScript SDK の tool_use、stop_reason、よくある罠。Phase 3・7 で参照
- `references/devcontainer-security.md` — devcontainer の mount、user、network 分離のパターン。Phase 2 で参照
- `references/threat-patterns.md` — coding agent でよくある攻撃面・失敗モード。Phase 1・4 で参照

`templates/` には雛形ファイルを置いてある。実装フェーズで `view` して自分のコードのベースにする:

- `templates/devcontainer.json.tmpl` — Phase 2
- `templates/Dockerfile.tmpl` — Phase 2
- `templates/tool-schema.ts.tmpl` — Phase 3
- `templates/policy-rules.ts.tmpl` — Phase 4
- `templates/agent-loop.ts.tmpl` — Phase 7

## やらないこと

このスキルのスコープ外。混線を避けるため明示しておく:

- **本番運用の監視基盤**(Grafana 連携、PagerDuty 等)— observability 層は構造化ログと checkpoint まで。その先は別スキル/別ツールで
- **マルチ agent orchestration**(agent 同士の協調)— 単一 agent の harness に集中
- **モデル選定・プロンプトエンジニアリング**— どのモデルを使うか・system prompt をどう書くかは agent 実装側の関心事で、harness の責務ではない
- **特定クラウドへのデプロイ**(AWS Lambda、Cloud Run 等)— ローカル devcontainer で動く harness までが守備範囲

## 失敗パターン(避けるべき)

経験的にこのスキルの利用者が陥りがちな罠。見つけたら指摘して立て直すこと:

- **「設計フェーズが退屈だから先にコードを書く」** — 最も頻出。Phase 0・1 をスキップして Phase 2 から始めると、後から threat model が出てきて tool 層を書き直すことになる。必ず Phase 0 から
- **「allowlist ではなく denylist で始める」** — Phase 4 でやりがち。禁止事項を列挙していく方針だと必ず漏れる。allowlist(許可したものだけ通す)を原則にする
- **「policy 層を tool 層の中に書く」** — Phase 3・4 で境界が曖昧になりがち。tool は純粋な機能提供、policy は独立した wrapper という分離を崩さない
- **「ログは後で足す」** — Phase 6 を最後に回すと、Phase 3〜5 のバグが observability なしでデバッグできない。ログの枠組みだけは Phase 3 の時点で決めておく(詳細は Phase 3 のファイル参照)
- **「統合テストを実走せずに完了と見なす」** — Phase 8 で悪意ある入力を実際に食わせて policy で弾かれることを確認するまでが完了。静的解析だけでは不十分

## スキルの使われ方(ユーザーへの説明用)

このスキルは一気に走り切るより、セッションをまたいで少しずつ進める方が向いている。各フェーズの成果物がファイルとして残るので、次のセッションで「Phase 4 から再開」と言えば続きから作業できる。

一つのフェーズを完了したら、ユーザーに成果物を見せてレビューを受け、OK が出てから次のフェーズに進むこと。harness はセキュリティ資産なので、勝手に先に進めない。
