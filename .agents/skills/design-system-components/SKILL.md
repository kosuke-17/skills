---
name: design-system-components
description: Cursor Design Mode で指定した UI を、Next.js + Storybook + TailwindCSS プロジェクトの /components ディレクトリにデザインシステムコンポーネント（tailwind-variants + CSF3 Story）として実装する。Use when the user asks to create a design system component, add UI to /components, scaffold a component with Story, or convert Design Mode UI into a reusable component.
---

# Design System Components

Cursor Design Mode で指定された UI を、Next.js + Storybook + TailwindCSS 環境の `/components` にデザインシステムコンポーネントとして追加する。

## 前提スタック

- Next.js (App Router) + TypeScript (strict)
- Tailwind CSS v4（CSS `@theme` で theme 定義済み）
- Storybook v10 (CSF3 / `@storybook/nextjs-vite`) — ESM-only、Node 20.19+ 必須
- tailwind-variants (`tv()`)

## 必須フロー: Cursor Design Mode → コンポーネント化

1. **Design Mode の UI を分析する**
   - 色・余白・タイポグラフィ・角丸・シャドウ・状態（hover / disabled 等）を洗い出す
   - バリアント（variant / size 等）と Props を特定する
2. **Tailwind theme にマッピングする**
   - 各スタイル値を theme トークンに対応付ける
   - theme に存在しない値は **先に theme へ追加してから** コンポーネントで使う
3. **scaffold を実行する**
4. **コンポーネントと Story を実装する**
5. **型エラーがないことを確認する**

Design Mode の UI が未指定の場合は、ユーザーに UI 仕様（スクリーンショット・Design Mode 指定・CSS 値）を確認してから進める。

## Tailwind theme 制約

- **theme 定義値のみ使用する** — 任意値 `[...]`、インライン style、ハードコード色は禁止
- 使用するクラスは `bg-primary` / `text-muted-foreground` / `p-4` / `rounded-md` など theme 由来のユーティリティに限定する
- 指定 UI の CSS 値が theme に無い場合:
  1. プロジェクトの CSS ファイル（例: `app/globals.css`）の `@theme` ブロックを確認する
  2. 不足トークンをセマンティック名で `@theme` に追加する（例: `--color-primary`, `--color-destructive`）
  3. 追加したトークン名をコンポーネントで使用する（例: `bg-primary`, `text-destructive`）

## ディレクトリ構成

```
components/
└── component-name/
    ├── index.tsx
    └── index.stories.tsx
```

- ディレクトリ名は kebab-case（例: `button`, `icon-button`）
- コンポーネント関数・型名は PascalCase（例: `Button`, `ButtonProps`）
- import は `@/components/button` のようにディレクトリパスで行う

## コンポーネント実装規約

- Props は `type ComponentNameProps` で定義する
- バリアントは `tailwind-variants` の `tv()` で定義する
- Props 型は `VariantProps<typeof componentStyles>` から導出する
- `variants` / `defaultVariants` を必ず明示する
- Server Component を基本とし、イベントハンドラや state が必要な場合のみ `"use client"` を付ける
- ネイティブ要素の Props は `React.ComponentProps<'button'>` 等で拡張する
- コンポーネント export に JSDoc 説明 + `@summary` を書く（manifest 向け）
- Props の説明は型定義の JSDoc に書く（`argTypes.description` は使わない）

## scaffold スクリプト

実装前に必ず scaffold を実行する:

`<SKILL_DIR>` はこのスキルの配置ディレクトリ（配備先に応じて
`.cursor/skills/design-system-components` や `.agents/skills/design-system-components` 等）。実行時に実パスへ置き換える。

```bash
node <SKILL_DIR>/scripts/scaffold-component.mjs Button
node <SKILL_DIR>/scripts/scaffold-component.mjs Button --dir components
```

- 生成後、雛形の TODO コメントを Design Mode UI に合わせて置き換える
- 既存ディレクトリがある場合は上書きしない（エラーで停止）

## Story 作成規約 (CSF3)

- `Meta` / `StoryObj` は `@storybook/nextjs-vite` から import する
- `satisfies Meta<typeof Component>` を使う（CSF Factories `preview.meta()` は不採用）
- `title: 'Components/ComponentName'`
- `tags: ['autodocs']`
- 必須ストーリー: `Default` + 全 variant + disabled 等の主要状態（基本は1ストーリー1コンセプト。カタログ指示時の例外は [storybook-ai-best-practices.md](references/storybook-ai-best-practices.md) 参照）
- 主要 Props に `argTypes`（control / options）を設定する — 説明は JSDoc に書く
- 主要 Story に「いつ・なぜ使うか」の JSDoc を書く

## ワークフローチェックリスト

```
Task Progress:
- [ ] Design Mode UI のスタイル・バリアントを分析した
- [ ] 必要な theme トークンを確認し、不足分を追加した
- [ ] scaffold スクリプトでファイルを生成した
- [ ] tv() でバリアントを定義し、theme トークンのみでスタイルした
- [ ] JSDoc（component / props / story）を記載した
- [ ] CSF3 Story（Default + 全バリアント + 主要状態）を作成した
- [ ] TypeScript エラーがない
```

## テンプレート・リファレンス

実装前に以下を読むこと:

- Button 参考実装: [references/button-template.md](references/button-template.md)
- Storybook AI ベストプラクティス（JSDoc / manifest / MCP）: [references/storybook-ai-best-practices.md](references/storybook-ai-best-practices.md)

## 禁止事項

- theme 外の任意値・ハードコード色の使用
- scaffold なしでのファイル手書き作成
- Story なしでのコンポーネント追加
