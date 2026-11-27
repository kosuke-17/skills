# Phase 6: observability 層

## 目的

全 tool 呼び出しの構造化ログ収集と、タスク間の状態管理・checkpoint 機構を実装する。

## 前提

- Phase 5 の runtime 層が完成していること
- Phase 3 で tool に logger の注入ポイントが用意されていること

## 作業手順

### logging

1. `harness/logging/` に以下のファイルを作成する:

   - `types.ts`:
     ```typescript
     export interface LogEntry {
       timestamp: string;
       level: 'debug' | 'info' | 'warn' | 'error';
       event: string;
       toolName?: string;
       input?: unknown;
       output?: unknown;
       durationMs?: number;
       metadata?: Record<string, unknown>;
     }

     export interface Logger {
       log: (entry: Omit<LogEntry, 'timestamp'>) => void;
       getEntries: () => LogEntry[];
       flush: () => Promise<void>;
     }
     ```

   - `logger.ts` — Logger の実装:
     - JSON Lines 形式でファイルに書き出す
     - 秘密情報のマスキング（API キー、トークン等をログに残さない）
     - バッファリングと flush

   - `tool-logger.ts` — tool 呼び出しをログに記録する middleware:
     ```typescript
     export function withLogging(
       tool: ToolDefinition,
       logger: Logger
     ): ToolDefinition
     ```
     - 呼び出し前: tool 名、input を記録
     - 呼び出し後: output、duration を記録
     - エラー時: エラー内容を記録

   - `index.ts` — エクスポートまとめ

### state

2. `harness/state/` に以下のファイルを作成する:

   - `types.ts`:
     ```typescript
     export interface TaskState {
       taskId: string;
       status: 'running' | 'completed' | 'failed' | 'paused';
       messages: Message[];
       toolCalls: ToolCallRecord[];
       checkpoint?: Checkpoint;
       startedAt: string;
       updatedAt: string;
     }

     export interface Checkpoint {
       messageIndex: number;
       savedAt: string;
     }

     export interface StateManager {
       save: (state: TaskState) => Promise<void>;
       load: (taskId: string) => Promise<TaskState | null>;
       checkpoint: (taskId: string) => Promise<void>;
       resume: (taskId: string) => Promise<TaskState>;
     }
     ```

   - `manager.ts` — StateManager の実装:
     - ファイルベース（JSON ファイルとして保存）
     - checkpoint: 現在の会話状態を保存し、後で再開可能にする
     - resume: checkpoint から状態を復元する

   - `index.ts` — エクスポートまとめ

3. unit test を `tests/logging/` と `tests/state/` に書く:
   - ログが正しい形式で出力されること
   - 秘密情報がマスクされること
   - checkpoint の保存と復元が正しく動作すること

## ゲート条件（Phase 6 → Phase 7 に進むための必須条件）

- [ ] `harness/logging/logger.ts` が実装されている
- [ ] `harness/logging/tool-logger.ts` が実装されている
- [ ] `harness/state/manager.ts` が実装されている
- [ ] 全 tool 呼び出しが構造化ログに記録される
- [ ] 秘密情報のマスキングが動作する
- [ ] checkpoint からの再開が動作する（テストで確認済み）
- [ ] ユーザーがレビュー済み

## 注意事項

- ログファイルのサイズに上限を設ける（ローテーションまたは最大行数）
- tool の input/output をログに残す際、巨大な出力はトランケートする
- checkpoint ファイルには Anthropic API のメッセージ履歴も含まれるため、秘密情報のマスキングが必要
