# Storybook AI ベストプラクティス

Storybook v10 の manifest / MCP server がエージェントに提供する情報の品質を高めるための規約。
公式: [Best practices for using Storybook with AI](https://storybook.js.org/docs/ai/best-practices)

## なぜ JSDoc か

Storybook v10 は CSF / MDX から **manifest** を自動生成し、MCP server 経由でエージェントに渡す。
manifest に含まれる情報は主に以下のソースから抽出される:

| ソース                           | 抽出される情報            |
| -------------------------------- | ------------------------- |
| コンポーネント export 上の JSDoc | 説明、`@summary`          |
| Props 型の JSDoc                 | 各 prop の説明            |
| Story export 上の JSDoc          | 使用例の説明、`@summary`  |
| `argTypes.description`           | **manifest に含まれない** |

そのため、Props / Story の説明は JSDoc に書き、`argTypes` は control / options の補完専用とする。

## コンポーネント JSDoc

export したコンポーネント関数の直上に JSDoc を書く。`@summary` は manifest 向けの短い要約。

```tsx
/**
 * Button はルート遷移を伴わない操作に使う。遷移には Link を使う。
 *
 * @summary ルート遷移しない操作のためのボタン
 */
export function Button(...) { ... }
```

- 説明には Markdown や他コンポーネントへのリンクを書ける
- `@summary` があれば manifest には summary が使われる（なければ description の先頭が使われる）

## Props JSDoc

Props 型の各プロパティに JSDoc を書く。

```tsx
export type ButtonProps = {
  /** ボタンの見た目バリアント */
  variant?: NonNullable<VariantProps<typeof button>["variant"]>;
  /** ボタンのサイズ */
  size?: NonNullable<VariantProps<typeof button>["size"]>;
} & Omit<React.ComponentProps<"button">, "children"> & {
    children: React.ReactNode;
  };
```

### VariantProps との役割分担

`VariantProps<typeof tv()>` で導出した型は react-docgen-typescript が union 値を正確に抽出できないことが多い。
そのため:

- **説明** → Props 型の JSDoc に書く
- **control の options** → `argTypes.options` に明示する（union 補完用）

```tsx
// Story 側 — control / options のみ。description は書かない
argTypes: {
  variant: {
    control: 'select',
    options: ['primary', 'secondary', 'destructive', 'ghost'],
  },
},
```

### react-docgen 設定

`.storybook/main.ts` で `react-docgen-typescript` を推奨:

```ts
typescript: {
  reactDocgen: 'react-docgen-typescript',
},
```

## Story JSDoc

各 Story export に「**いつ・なぜ**使うか」を書く。what（何を見せるか）の繰り返しは避ける。

```tsx
/**
 * Destructive は削除など取り消せない操作に使う。1画面に1つまで。
 *
 * @summary 破壊的操作に使うバリアント
 */
export const Destructive: Story = {
  args: { variant: "destructive", children: "Delete" },
};
```

## 1ストーリー1コンセプト

基本は 1 Story = 1 コンセプト。エージェントが参照しやすい最小単位の使用例にする。
1つの Story で**異なる**概念（サイズ × バリアントの混在など）を混在させない。

```tsx
// Good — 1コンセプト（disabled 状態）
export const Disabled: Story = {
  args: { disabled: true },
};

// Bad — 複数コンセプトを1 Story に詰め込む
export const SizesAndVariants: Story = {
  render: () => (
    <>
      <Button size="sm">Small</Button>
      <Button size="lg">Large</Button>
      <Button variant="ghost">Ghost</Button>
    </>
  ),
};
```

同一コンセプト内で複数インスタンスを並べるのは OK（例: disabled な primary と secondary を並べる）。

### ストーリーカタログの例外

ユーザーから「ストーリーカタログを作りたい」「バリアント一覧を Story にまとめたい」等の指示がある場合は、**1 Story 内に複数インスタンスを並べることを許容**する。
ただし Story 全体が **1 つのカタログコンセプト**（例: 「全 variant の一覧」「全 size の一覧」）に収まること。異なる軸（size と variant など）を 1 Story に混在させるのは引き続き NG。

カタログ Story には JSDoc でカタログ目的を明記する。

```tsx
/**
 * 全 variant を一覧で確認するためのカタログ Story。
 * 個別の使用例は Primary / Secondary 等の個別 Story を参照する。
 *
 * @summary 全 variant のカタログ
 */
export const AllVariants: Story = {
  render: () => (
    <>
      <Button variant="primary">Primary</Button>
      <Button variant="secondary">Secondary</Button>
      <Button variant="destructive">Destructive</Button>
      <Button variant="ghost">Ghost</Button>
    </>
  ),
};
```

カタログを個別 Story の集合で作る場合（`Primary` / `Secondary` / `Ghost` など）は通常の 1ストーリー1コンセプトのまま。上記の例外は、**1 Story に一覧をまとめる**指示を受けたときに適用する。

## manifest curation

### 除外

エージェントに見せたくない Story / Docs は `!manifest` タグで除外:

```tsx
export const ForInstructionOnly: Story = {
  tags: ["!manifest"],
  // ...
};
```

ファイル全体を除外する場合は meta から `manifest` タグを外す。

### デバッグ

Storybook dev server 起動中:

- Components manifest: `http://localhost:6006/manifests/components.json`
- Docs manifest: `http://localhost:6006/manifests/docs.json`
- Manifest debugger: `http://localhost:6006/manifests/components.html`

参考:

- [MCP server overview](https://storybook.js.org/docs/ai/mcp/overview)
- [Manifests](https://storybook.js.org/docs/ai/manifests)
- [Agentic setup](https://storybook.js.org/docs/ai/setup)
