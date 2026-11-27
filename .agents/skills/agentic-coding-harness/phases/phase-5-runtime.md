# Phase 5: runtime 層実装

## 目的

sandbox の起動・停止、プロセス管理、timeout、リソース上限の強制を行う runtime 層を実装する。

## 前提

- Phase 4 の policy 層が完成していること
- devcontainer（Phase 2）が動作すること

## 作業手順

1. `harness/runtime/` に以下のファイルを作成する:

   - `types.ts` — runtime 関連の型定義:
     ```typescript
     export interface RuntimeConfig {
       timeoutMs: number;
       maxCpus: number;
       maxMemoryMb: number;
       maxPids: number;
       workDir: string;
     }

     export interface ProcessHandle {
       pid: number;
       kill: () => Promise<void>;
       wait: () => Promise<{ exitCode: number; stdout: string; stderr: string }>;
     }

     export interface Runtime {
       start: () => Promise<void>;
       stop: () => Promise<void>;
       exec: (command: string, timeoutMs?: number) => Promise<ProcessHandle>;
       isRunning: () => boolean;
     }
     ```

   - `sandbox.ts` — devcontainer / Docker コンテナの起動・停止:
     - `docker run` でコンテナを起動
     - リソース制限を `--memory`、`--cpus`、`--pids-limit` で適用
     - 停止時にコンテナを確実に削除（`--rm` or `docker rm -f`）

   - `process.ts` — コンテナ内でのコマンド実行:
     - `docker exec` でコマンドを実行
     - timeout を `AbortController` または `setTimeout` + `kill` で実装
     - stdout/stderr をキャプチャ
     - 出力サイズの上限を設ける（巨大出力による OOM 防止）

   - `cleanup.ts` — 異常終了時のクリーンアップ:
     - プロセスの SIGTERM → SIGKILL エスカレーション
     - 子プロセスの再帰的な kill
     - コンテナの強制停止
     - `/tmp` のクリーンアップ

   - `index.ts` — エクスポートまとめ

2. timeout の実装:
   - タスク全体の timeout（harness レベル）
   - 個別コマンドの timeout（tool レベル）
   - timeout 後のクリーンアップが確実に行われること

3. 異常系の処理:
   - OOM kill されたプロセスの検知
   - コンテナ自体のクラッシュの検知
   - ネットワークタイムアウトの処理

4. unit test を `tests/runtime/` に書く:
   - コンテナの起動・停止が正常に行われること
   - timeout が正しく効くこと
   - 異常終了後に zombie プロセスが残らないこと
   - リソース上限を超えた場合の挙動

## ゲート条件（Phase 5 → Phase 6 に進むための必須条件）

- [ ] `harness/runtime/sandbox.ts` が実装されている
- [ ] `harness/runtime/process.ts` が実装されている
- [ ] `harness/runtime/cleanup.ts` が実装されている
- [ ] timeout が正しく動作する（テストで確認済み）
- [ ] リソース上限（CPU, memory）が設定されている
- [ ] 異常終了後に zombie プロセスが残らない（テストで確認済み）
- [ ] ユーザーがレビュー済み

## 注意事項

- `docker exec` の timeout は Docker 側の `--timeout` ではなくアプリ側で制御する（Docker の timeout は信頼性が低い）
- cleanup は `process.on('exit')` と `process.on('SIGTERM')` の両方でフックする
- コンテナ内のプロセスを kill する際、PID 1 問題に注意（tini や dumb-init の利用を検討）
