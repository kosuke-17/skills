# Phase 5: 共通コンポーネント / UI部品 — 詳細手順

feature コンポーネント実装の前に、再利用可能なUI部品を先に整備する。

---

## Step 5-1: 既存の共通コンポーネントライブラリの確認

### やること

- **このプロジェクトは外部UIライブラリを使用しない**。独自コンポーネントを `components/` 配下に持つ。
- `components/` ディレクトリを棚卸しし、再利用可能な既存コンポーネントを特定する。

### このプロジェクトのUI設計原則

```
- 外部UIライブラリ: なし（shadcn/ui, MUI, Chakra UI 等は使用しない）
- バリアント管理: CVA (class-variance-authority) を使用
- クラス合成: cn() ユーティリティ（@/utils/cn = clsx + tailwind-merge）
- デザインシステム: グラスモーフィズム（globals.css の CSS カスタムプロパティ）
  例: glass-liquid-panel, glass-card-light/medium/strong
- アニメーション: globals.css の @keyframes（prefers-reduced-motion を尊重）
```

### 確認項目

```
1. components/ 配下の既存コンポーネント一覧を確認する:
   - card/: ある → CVA バリアントあり
   - modal/: ある
   - tab/, tab-switch/: ある
   - typography/: ある
   - link/: ある
   - animation/: ある（fade-in-right 等）
   - Tooltip/: ある
   - markdown/: ある（MarkdownPreview）
   - code-highlighter/: ある
   - header/: ある
   - layout/: ある

2. 今回のfeatureで必要なコンポーネントが既存にあるか確認する
3. 既存コンポーネントで不足するバリアント・機能を特定する
```

### 出力フォーマット

```
## 既存UI資産
- UIライブラリ: なし（独自コンポーネント）
- 既存コンポーネント（再利用可能）: modal/, card/, tab/, typography/, ...
- 新規作成が必要: [フィーチャー固有のUI部品を列挙]
- 既存コンポーネントの拡張が必要: [既存を拡張するもの]
```

### 完了条件

- 既存のコンポーネント資産が把握されている
- 新規作成 / 拡張 / そのまま使用 の分類が完了している

---

## Step 5-2: 新規共通コンポーネントの洗い出し

### やること

- Phase 2 の「共通コンポーネント」リストと Step 5-1 の「不足リスト」を突合する
- 今回新規に作成が必要な共通コンポーネントを確定する

### 判断フロー

```
components/ に既存がある → そのまま使う → 新規作成不要
既存があるが拡張が必要 → CVA バリアントを追加、または拡張 Props を渡す
既存がない → 新規作成（CVA + cn() で実装）
```

### 出力フォーマット

```
## 新規作成が必要な共通コンポーネント
| # | コンポーネント | 方針 | 理由 |
|---|--------------|------|------|
| 1 | EmptyState | 新規作成 | 空状態の共通表示がない |
| 2 | SearchInput | 新規作成 | 検索UI専用の入力欄がない |
| 3 | ConfirmDialog | modal/ を拡張 | modal/ はあるが確認パターンがない |
```

### 完了条件

- 作成が必要な共通コンポーネントの一覧が確定している

---

## Step 5-3: 各コンポーネントのインターフェース設計（Props）

### やること

- 新規作成する各共通コンポーネントの Props を設計する
- Phase 3 の型定義と整合させる

### 設計原則

```
1. className?: string を必ず含め、cn() で合成できるようにする
2. HTML標準属性を extends する（React.ComponentPropsWithoutRef<'div'> 等）
3. バリアントは CVA の VariantProps を使って Props に組み込む
4. コンポジションパターンを優先する（モノリシックな props より子コンポーネント分割）
5. アクセシビリティに必要な props を含める（aria-label 等）
6. Boolean props は is/has/can プレフィックスを付ける（ESLint 強制）
```

### 出力フォーマット（例: CVA を使ったコンポーネント）

```typescript
import { type VariantProps, cva } from 'class-variance-authority'
import { cn } from '@/utils/cn'

// CVA でバリアントを定義
const badgeVariants = cva(
  'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold',
  {
    variants: {
      variant: {
        default: 'glass-card-light text-foreground',
        success: 'bg-green-500/20 text-green-400',
        error: 'bg-red-500/20 text-red-400',
      },
      size: {
        sm: 'px-2 py-0.5 text-xs',
        md: 'px-2.5 py-1 text-sm',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'md',
    },
  }
)

interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {
  className?: string
}

export function Badge({ className, variant, size, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant, size }), className)} {...props} />
  )
}
```

### 完了条件

- 全新規コンポーネントの Props インターフェースが設計されている
- CVA バリアント・`cn()` の使用方針が決定している
- Boolean props に `is`/`has`/`can` プレフィックスが付いている

---

## Step 5-4: コンポーネント実装（見た目 + 基本動作）

### やること

- 各共通コンポーネントを実装する
- まず基本的な見た目と動作を実装する

### 実装順序

```
1. 依存関係がないコンポーネントから実装する
2. 他のコンポーネントに依存するものは後から実装する
   例: DataTable → ColumnHeader → Pagination の順で依存している場合、
   Pagination → ColumnHeader → DataTable の順に実装する
```

### 実装チェックリスト（各コンポーネントごと）

```
□ 'use client' ディレクティブ（必要な場合）
□ Props の型定義（CVA VariantProps を含む）
□ デフォルト props の設定（CVA defaultVariants で管理）
□ JSX 構造の実装
□ CVA + cn() でスタイリングの適用
□ CSS カスタムプロパティ（globals.css のデザイントークン）を活用
□ 基本的なイベントハンドラ
□ ref の転送（forwardRef、必要な場合）
□ displayName の設定
□ export の確認（named export を使う、default export 不可）
□ Boolean props に is/has/can プレフィックス
```

### 完了条件

- 各コンポーネントの基本実装が完了している
- 単体で動作確認可能な状態

---

## Step 5-5: バリアント・サイズ・状態の網羅

### やること

- 各コンポーネントのバリエーションを実装する

### 確認項目（各コンポーネントごと）

```
バリアント:
□ primary / secondary / outline / ghost 等のスタイルバリアント
□ サイズバリアント（sm / md / lg）

状態:
□ デフォルト状態
□ ホバー状態
□ フォーカス状態
□ アクティブ / 押下状態
□ 無効状態（disabled）
□ ローディング状態
□ エラー状態

レスポンシブ:
□ モバイル表示
□ タブレット表示
□ デスクトップ表示
```

### 完了条件

- 必要なバリアントが全て実装されている
- 全状態が視覚的に確認可能

---

## Step 5-6: Storybook / プレビュー用の確認

### やること

- 実装したコンポーネントを視覚的に確認する
- Storybook がある場合は Story を作成する
- ない場合は簡易プレビューで確認する

### 確認項目

```
□ 全バリアントが正しく表示される
□ インタラクション（クリック、入力等）が動作する
□ レスポンシブが正しく機能する
□ アクセシビリティ（キーボード操作、スクリーンリーダー）が機能する
□ Props の型が正しく推論される
```

### 完了条件

- 視覚的に動作確認が完了している

---

## Phase 5 完了チェック

```
✅ Phase 6 で必要な共通コンポーネントがすべて実装済み
✅ Props が Phase 3 の型定義と整合している
✅ 全バリアント・状態が実装されている
✅ アクセシビリティが考慮されている
```

すべてOKなら → **Phase 6 へ進む**
