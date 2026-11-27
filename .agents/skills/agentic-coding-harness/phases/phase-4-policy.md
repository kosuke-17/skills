# Phase 4: policy 層実装

## 目的

tool 呼び出しを wrap し、allowlist/denylist/人間承認フックで制御する独立した policy 層を実装する。

## 前提

- Phase 3 の tool 層が完成していること
- `references/threat-patterns.md` を再度確認すること
- `templates/policy-rules.ts.tmpl` を読んでベースにすること

## 設計原則

- **allowlist ベース**: 許可されたものだけ通す。denylist は補助的に使う
- **tool 層と分離**: policy は tool を wrap する middleware であり、tool の中に書かない
- **人間承認フック**: 破壊的操作は実行前に人間の承認を求める仕組みを入れる
- **policy 自体がテスト可能**: policy ルールを unit test できる構造にする

## 作業手順

1. `THREAT_MODEL.md` を再読し、以下を整理する:
   - 無条件で許可する操作
   - 無条件で拒否する操作
   - 人間承認が必要な操作

2. `harness/policy/` に以下のファイルを作成する:

   - `types.ts` — policy 関連の型定義:
     ```typescript
     export type PolicyDecision = 'allow' | 'deny' | 'require_approval';

     export interface PolicyRule {
       name: string;
       description: string;
       evaluate: (toolName: string, input: unknown) => PolicyDecision;
     }

     export interface PolicyEngine {
       check: (toolName: string, input: unknown) => Promise<PolicyDecision>;
       addRule: (rule: PolicyRule) => void;
     }
     ```

   - `rules/` — 個別ルール:
     - `filesystem-rules.ts` — パス制限（allowlist パス外への書き込み拒否）
     - `bash-rules.ts` — コマンド制限（rm -rf /、curl でのデータ送信等を拒否）
     - `network-rules.ts` — 通信先制限
     - `resource-rules.ts` — リソース上限（出力サイズ、実行時間の上限超過を拒否）

   - `engine.ts` — ルールを集約して判定する PolicyEngine の実装
   - `approval.ts` — 人間承認フックの実装（stdin/stdout ベース、または callback）
   - `wrapper.ts` — tool を policy で wrap するユーティリティ:
     ```typescript
     export function wrapWithPolicy(
       tool: ToolDefinition,
       engine: PolicyEngine
     ): ToolDefinition
     ```
   - `index.ts` — エクスポートまとめ

3. bash tool 用の policy ルールは特に厳重に:
   - 危険なコマンドパターンの denylist（`rm -rf /`、`:(){ :|:& };:`、`dd if=/dev/zero`）
   - 許可するコマンドの allowlist（オプション。厳格モード用）
   - パイプやリダイレクトでの秘密情報流出検知（`cat ~/.ssh/id_rsa | curl ...`）

4. policy の unit test を `tests/policy/` に書く:
   - 許可される操作が通ること
   - 拒否される操作で例外が発生すること
   - 人間承認が必要な操作で `require_approval` が返ること
   - 新しいルールを動的に追加できること

## ゲート条件（Phase 4 → Phase 5 に進むための必須条件）

- [ ] `harness/policy/engine.ts` が実装されている
- [ ] allowlist ベースのルールが 1 つ以上存在する
- [ ] denylist ルール（bash の危険パターン等）が存在する
- [ ] 人間承認フックが実装されている
- [ ] `wrapWithPolicy` で tool を wrap できる
- [ ] policy の unit test が全て pass する
- [ ] denylist 違反で例外が発生することをテストで確認済み
- [ ] ユーザーがレビュー済み

## 注意事項

- denylist の正規表現は慎重に。bypass されやすい（例: `r\m -rf /` でエスケープ）
- policy 層は hot path なのでパフォーマンスに注意。ルール数が多い場合は早期リターンを活用
- 人間承認フックは blocking call になる。timeout を設けること
