# Phase 7: agent loop 組み立て

## 目的

Anthropic TypeScript SDK を使った agent loop を実装し、Phase 3〜6 で作った tool・policy・runtime・logging・state を統合する。

## 前提

- Phase 6 までの全層が完成していること
- `references/anthropic-sdk-notes.md` を再度読むこと
- `templates/agent-loop.ts.tmpl` を読んでベースにすること

## 作業手順

1. `harness/loop.ts` を実装する。基本構造:

   ```typescript
   import Anthropic from '@anthropic-ai/sdk';

   async function agentLoop(config: HarnessConfig): Promise<TaskState> {
     const client = new Anthropic();
     const messages: Message[] = [];

     while (true) {
       const response = await client.messages.create({
         model: config.model,
         max_tokens: config.maxTokens,
         system: config.systemPrompt,
         tools: config.toolDefinitions,
         messages,
       });

       // stop_reason の処理
       if (response.stop_reason === 'end_turn') {
         break;
       }

       if (response.stop_reason === 'tool_use') {
         for (const block of response.content) {
           if (block.type === 'tool_use') {
             // 1. policy チェック
             // 2. tool 実行（runtime 経由）
             // 3. ログ記録
             // 4. tool_result をメッセージに追加
           }
         }
       }

       // checkpoint
       await stateManager.checkpoint(taskId);

       // safety: 最大ターン数の制限
       if (messages.length > config.maxTurns * 2) {
         break;
       }
     }

     return finalState;
   }
   ```

2. `stop_reason` の処理を正確に実装する:
   - `end_turn`: agent がタスク完了を宣言。loop 終了
   - `tool_use`: tool 呼び出しが必要。tool を実行して結果を返す
   - `max_tokens`: トークン上限に到達。continuation を実装するか、エラーとするか判断
   - `stop_sequence`: カスタム stop sequence にヒット（使う場合）

3. tool_use → tool_result の往復を正しく実装する:
   - `response.content` 内の `tool_use` ブロックを順に処理
   - 各 tool_use に対して `tool_result` メッセージを返す
   - `tool_use_id` の一致を確実にする
   - 複数の tool_use が同時に返ってくるケースに対応する

4. policy と runtime の統合:
   - tool 実行前に `policyEngine.check()` を呼ぶ
   - `deny` なら tool_result にエラーを返す（例外は投げない。agent に拒否理由を伝える）
   - `require_approval` なら人間承認フックを呼ぶ
   - tool 実行は runtime 経由で行い、timeout と リソース制限を適用する

5. `harness/index.ts` を実装する:
   - CLI エントリポイント
   - 設定ファイルの読み込み
   - 各層の初期化と注入
   - agent loop の起動

6. エラーハンドリング:
   - API エラー（rate limit、server error）: リトライ with exponential backoff
   - tool 実行エラー: エラーを tool_result として agent に返す
   - 致命的エラー（コンテナクラッシュ等）: state を保存して終了

## ゲート条件（Phase 7 → Phase 8 に進むための必須条件）

- [ ] `harness/loop.ts` が実装されている
- [ ] `harness/index.ts` が実装されている
- [ ] `stop_reason` の全パターンが処理されている
- [ ] tool_use → tool_result の往復が正しく動作する
- [ ] policy が loop 内で効いている（deny された tool が実行されない）
- [ ] runtime が loop 内で効いている（timeout、リソース制限）
- [ ] logging が loop 内で効いている（全呼び出しがログに残る）
- [ ] 最大ターン数の制限がある
- [ ] ユーザーがレビュー済み

## 注意事項

- `tool_use_id` の取り違えは致命的。必ず response から取得した ID をそのまま使う
- 複数 tool_use の並列実行は Phase 8 以降のオプション。まずは逐次実行で安全に
- API のリトライは最大回数と backoff 上限を設ける。無限リトライは課金爆発の原因
- system prompt は harness の責務外だが、agent loop 内で tool の使い方を指示する最小限の system prompt は harness 側で用意してもよい
