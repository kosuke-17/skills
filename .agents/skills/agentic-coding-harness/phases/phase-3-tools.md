# Phase 3: ツール層実装

## 目的

agent に渡す tool を Anthropic SDK の tool_use スキーマに準拠した形で実装する。各 tool は「何ができるか」だけを提供し、「何を許すか」は Phase 4 の policy 層に委ねる。

## 前提

- Phase 2 の devcontainer が動作すること
- `references/anthropic-sdk-notes.md` を読んでから作業に入ること
- `templates/tool-schema.ts.tmpl` を読んでベースにすること

## 作業手順

1. `REQUIREMENTS.md` の Required Tools を確認し、実装する tool を決定する

2. `harness/tools/` ディレクトリに各 tool を実装する。典型的な tool:
   - `bash.ts` — コマンド実行
   - `read-file.ts` — ファイル読み取り
   - `write-file.ts` — ファイル書き込み
   - `list-files.ts` — ディレクトリ一覧
   - `index.ts` — tool のエクスポートまとめ

3. 各 tool の実装ルール:
   - Anthropic SDK の `Tool` 型に準拠した `input_schema` を定義する
   - tool 関数は `async (input: T) => Promise<ToolResult>` の形にする
   - JSDoc で以下を明記する:
     - 必要権限（filesystem read、filesystem write、process exec、etc.）
     - 副作用の有無と内容
     - 失敗時の挙動（例外を投げるのか、エラー結果を返すのか）
   - tool 内で policy 判断をしない（policy 層の責務）
   - tool 内でログ出力の枠組みだけ用意する（詳細実装は Phase 6 だが、logger の注入ポイントは今決める）

4. `harness/tools/types.ts` に共通型を定義する:
   ```typescript
   export interface ToolResult {
     output: string;
     error?: string;
     metadata?: Record<string, unknown>;
   }

   export interface ToolDefinition {
     name: string;
     description: string;
     input_schema: Record<string, unknown>;
     execute: (input: unknown) => Promise<ToolResult>;
   }
   ```

5. 各 tool の unit test を `tests/tools/` に書く:
   - 正常系: 期待通りの結果が返る
   - 異常系: 不正な入力でエラーが返る
   - 副作用の確認: ファイルが実際に書き込まれる等

6. `harness/config.ts` の雛形を作成する（後フェーズで拡張する）:
   ```typescript
   export interface HarnessConfig {
     workDir: string;
     tools: string[];
     resourceLimits: {
       maxExecutionTimeMs: number;
       maxOutputSizeBytes: number;
     };
   }
   ```

## ゲート条件（Phase 3 → Phase 4 に進むための必須条件）

- [ ] `harness/tools/` に 1 つ以上の tool が実装されている
- [ ] 全 tool が Anthropic SDK の tool_use スキーマに準拠している
- [ ] 各 tool に JSDoc で権限・副作用・失敗時挙動が明記されている
- [ ] tool 内に policy 判断のロジックがない
- [ ] 全 tool の unit test が pass する
- [ ] `harness/tools/types.ts` に共通型が定義されている
- [ ] `harness/config.ts` の雛形が存在する
- [ ] ユーザーがレビュー済み

## 注意事項

- bash tool は最も危険な tool。実装はシンプルに保ち、制限は policy 層に任せる
- tool の input_schema は厳密に定義する。`any` 型や自由テキストのフィールドは極力避ける
- ログの枠組み: 各 tool に `logger` を DI できるようにしておく。Phase 6 で実装を差し込む
