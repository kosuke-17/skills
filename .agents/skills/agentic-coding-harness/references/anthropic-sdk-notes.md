# Anthropic TypeScript SDK: tool_use と agent loop のノート

Phase 3（tool 層）と Phase 7（agent loop）で参照する。

## SDK のインストールと初期化

```typescript
import Anthropic from '@anthropic-ai/sdk';

const client = new Anthropic();
// ANTHROPIC_API_KEY 環境変数から自動で読む
```

## tool_use の基本構造

### tool 定義

```typescript
const tools: Anthropic.Tool[] = [
  {
    name: 'bash',
    description: 'Execute a bash command in the sandbox',
    input_schema: {
      type: 'object' as const,
      properties: {
        command: {
          type: 'string',
          description: 'The bash command to execute',
        },
      },
      required: ['command'],
    },
  },
];
```

### messages.create の呼び出し

```typescript
const response = await client.messages.create({
  model: 'claude-sonnet-4-20250514',
  max_tokens: 4096,
  system: 'You are a coding assistant...',
  tools,
  messages,
});
```

### response の構造

```typescript
// response.stop_reason: 'end_turn' | 'tool_use' | 'max_tokens' | 'stop_sequence'
// response.content: ContentBlock[]

// ContentBlock は text か tool_use
// text: { type: 'text', text: string }
// tool_use: { type: 'tool_use', id: string, name: string, input: object }
```

## stop_reason の処理

### end_turn
agent がタスク完了を判断。通常はここで loop を抜ける。

### tool_use
agent が tool を使いたい。content 内の tool_use ブロックを処理し、tool_result を返す。

### max_tokens
出力トークンが上限に到達。応答が途中で切れている可能性がある。
- テキスト応答中に切れた場合: continuation メッセージを送って続きを取得
- tool_use の途中で切れた場合: 不完全な JSON になるため、エラーとして扱う

### stop_sequence
カスタム stop sequence にヒット。harness では通常使わない。

## tool_use → tool_result の往復

```typescript
// 1. response.content から tool_use を取得
const toolUseBlocks = response.content.filter(
  (block): block is Anthropic.ToolUseBlock => block.type === 'tool_use'
);

// 2. 各 tool_use を実行
const toolResults = await Promise.all(
  toolUseBlocks.map(async (block) => {
    const result = await executeTool(block.name, block.input);
    return {
      type: 'tool_result' as const,
      tool_use_id: block.id,  // 必ず一致させる
      content: result.output,
      is_error: !!result.error,
    };
  })
);

// 3. assistant メッセージと tool_result を messages に追加
messages.push({ role: 'assistant', content: response.content });
messages.push({ role: 'user', content: toolResults });
```

## よくある罠

### tool_use_id の不一致
`tool_result` の `tool_use_id` が `tool_use` の `id` と一致しないと API エラーになる。必ず response から取得した ID をそのまま使う。

### 複数 tool_use の同時返却
1 回の response に複数の tool_use が含まれることがある。全ての tool_use に対して tool_result を返す必要がある。一部だけ返すと API エラー。

### content の型
`response.content` は配列で、text と tool_use が混在する。tool_use だけをフィルタする際に text ブロックを捨てないこと（次の messages に assistant の発言として含める必要がある）。

### is_error フラグ
tool 実行がエラーになった場合、`is_error: true` を設定する。これにより agent はエラーを認識してリカバリを試みる。`is_error` を設定しないと、agent はエラー出力を正常な結果として解釈してしまう。

### メッセージの順序
messages は必ず user → assistant → user → assistant ... の交互でなければならない。tool_result は user ロールのメッセージとして送る。

### max_tokens と tool_use
tool_use の JSON が max_tokens で切れると不完全になる。max_tokens は十分大きく設定する（4096 以上推奨）。それでも切れた場合は `stop_reason === 'max_tokens'` で検知してエラー処理する。

## トークンの節約

- system prompt はキャッシュされるので、変更が少ないほど効率的
- tool の description は簡潔に。長い説明は毎回トークンを消費する
- 巨大な tool_result（ファイル全文等）はトランケートを検討
- 会話が長くなったら古いメッセージをサマリに置き換えることを検討（ただし harness の Phase 7 スコープでは実装しなくてよい）
