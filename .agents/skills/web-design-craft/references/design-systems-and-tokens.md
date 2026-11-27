# デザインシステムとデザイントークン

SaaS / 業務ツールのUIを構築、またはスタイルを刷新する際に、それを構造的に一貫性のある、プロフェッショナルで「絶対に称賛される」ものにしたいなら、これを読むこと。まずトークンレイヤーを確立し、その後すべてのコンポーネントをそのトークンに対して構築する。これは、正式なデザイン教育を受けていないエンジニアにとって、最もレバレッジの高い一手である。

## 目次
- [1. トークンシステムが非デザイナーにとって最重要の一手である理由](#1-トークンシステムが非デザイナーにとって最重要の一手である理由)
- [2. トークンアーキテクチャ: 3層モデル](#2-トークンアーキテクチャ-3層モデル)
- [3. 命名規則 (W3C DTCG, Tailwind, Carbon, MD3)](#3-命名規則-w3c-dtcg-tailwind-carbon-md3)
- [4. テーマとモード: ライト/ダーク、密度、ホワイトラベル、ハイコントラスト](#4-テーマとモード-ライトダーク密度ホワイトラベルハイコントラスト)
- [5. 比較調査 — 各システムから良いところを盗む](#5-比較調査-各システムから良いところを盗む)
- [6. ブートストラップの手順: プロフェッショナルなトークンシステムを素早く](#6-ブートストラップの手順-プロフェッショナルなトークンシステムを素早く)
- [7. コンポーネントAPI / バリアント思考と一貫性ルール](#7-コンポーネントapi-バリアント思考と一貫性ルール)
- [8. チェックリスト](#8-チェックリスト)
- [Sources](#sources)

---

## 1. トークンシステムが非デザイナーにとって最重要の一手である理由

良いデザインとは、その大半が**一貫性 + 抑制**であって、才能ではない。アマチュアのUIがアマチュアっぽく見えるのは、微妙に異なる14種類のグレー、恣意的な9種類のパディング(13px, 17px, 22px…)、互いに関連しない5種類のフォントサイズ、そしてコンポーネントごとに発明されたシャドウを使っているからだ。トークンシステムは**こうした選択を行う能力そのものを取り除く**ため、デフォルトで一貫性が保たれるようになる。

中核となる原則: **選択肢を制約する → 一貫性 → プロフェッショナルな質感。**

- **スケールから選ぶ。数値を打ち込まない。** スペーシングは常に `space-2`、`space-4` であり、`13px` ではない。色は常に `color-bg-surface` であり、`#fafbfc` ではない。
- **決定は1箇所に集約する。** トークンを1つ変えれば、プロダクト全体が更新される。これこそが、テーマ設定、ダークモード、リブランディングを、破滅的な作業ではなく些末な作業にする。
- **生の値ではなく、セマンティックな意図。** コードは「これはサーフェスだ」「これはプライマリテキストだ」と語るのであって、「これは gray-50 だ」とは語らない。テーマ切り替えを生き延びるのは、その意図である。
- **トークンはAPIの契約**であり、デザインとコードの間、そしてプロダクト同士の間の契約でもある。同じトークンを使う2つのチームは、調整なしに視覚的に同一のUIを生み出す。

経験則: コンポーネント内に生の16進数、px、rem、ms、box-shadow の値を書こうとしたら、**止まれ** — それはトークンに属するものだ。

---

## 2. トークンアーキテクチャ: 3層モデル

成熟したあらゆるシステム(Material 3, Carbon, Polaris, Ant, Salesforce, Atlassian)は、同じ3つの層に収束する。3つすべてを使うこと。セマンティック層を飛ばすのが最もよくある致命的なミスだ。

```
Tier 1: PRIMITIVE / GLOBAL   →   Tier 2: SEMANTIC / ALIAS   →   Tier 3: COMPONENT
(raw values, context-free)        (intent + role, themeable)     (per-component overrides)

blue-600  = #2563eb               color-bg-brand   → blue-600    button-primary-bg → color-bg-brand
gray-50   = #f9fafb               color-bg-surface → white/gray  button-primary-fg → color-text-on-brand
space-4   = 1rem                  color-text-body  → gray-900     card-padding      → space-6
                                  space-inset-md   → space-4      table-row-height  → size-9
```

Material 3 の語彙も同じ考え方だ: **reference tokens**(生の16進数/px)→ **system tokens**(役割、テーマ設定が起きる場所)→ **component tokens**。Ant Design のそれは **Seed → Map → Alias**。名前は異なるが、この層構造は普遍的である。

### Tier 1 — プリミティブ / グローバルトークン
生の、文脈に依存しない値。「クレヨンの箱」だ。コンポーネントのコードからこれらを直接参照してはならない(それ自体が十分にセマンティックであるスペーシング/角丸のスケールは例外かもしれない)。

- **カラーランプ:** 各色相を番号付きのスケールとして持つ。支配的な2つの規約がある: 50→950(Tailwind/Material、明→暗)または 1→12(Radix、明→暗で各ステップの役割が定義されている)。1つを選び、決して逸脱しないこと。
- **スペーシングスケール:** 幾何学的 / 4px ベースのランプ。`space-0=0, space-1=4px, space-2=8px, space-3=12px, space-4=16px, space-5=20px, space-6=24px, space-8=32px, space-10=40px, space-12=48px, space-16=64px`。
- **タイプスケール、フォントウェイト、行の高さ、角丸、ボーダー幅、z-index、デュレーション、イージング、ブラー。**

```css
:root {
  /* プリミティブなカラーランプ(1色相のみ表示) */
  --blue-50:  #eff6ff;  --blue-100: #dbeafe;  --blue-200: #bfdbfe;
  --blue-300: #93c5fd;  --blue-400: #60a5fa;  --blue-500: #3b82f6;
  --blue-600: #2563eb;  --blue-700: #1d4ed8;  --blue-800: #1e40af;
  --blue-900: #1e3a8a;  --blue-950: #172554;
  /* プリミティブなスペーシング */
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem; --space-4: 1rem;
  --space-6: 1.5rem;  --space-8: 2rem;   --space-12: 3rem;
  /* プリミティブな角丸 / シャドウ / モーション */
  --radius-sm: 0.25rem; --radius-md: 0.5rem; --radius-lg: 0.75rem; --radius-full: 9999px;
  --duration-fast: 120ms; --duration-base: 200ms; --ease-standard: cubic-bezier(.2,0,0,1);
}
```

### Tier 2 — セマンティック / エイリアストークン(システムの心臓部)
見た目ではなく、**役割と意図**によって命名される。色に関して、コンポーネントのコードが消費してよいのはこの層のみである。テーマ設定とは、これらのエイリアスを異なるプリミティブに向け直すことだ。

標準的なセマンティックカラーの役割(このセットをそっくり盗むこと — SaaS UIの約95%をカバーする):

```css
:root {
  /* surfaces (stacking backgrounds, low → high elevation) */
  --color-bg-canvas:        var(--gray-50);   /* app background */
  --color-bg-surface:       #ffffff;          /* cards, panels, default surface */
  --color-bg-surface-raised:#ffffff;          /* popovers, menus (+ shadow) */
  --color-bg-subtle:        var(--gray-100);  /* zebra rows, wells, hover fills */
  --color-bg-muted:         var(--gray-200);

  /* text (on surfaces) */
  --color-text-primary:     var(--gray-900);  /* body + headings */
  --color-text-secondary:   var(--gray-600);  /* supporting copy */
  --color-text-tertiary:    var(--gray-500);  /* hints, placeholders, captions */
  --color-text-disabled:    var(--gray-400);
  --color-text-on-brand:    #ffffff;          /* text on the brand fill */

  /* borders */
  --color-border-subtle:    var(--gray-200);  /* dividers, table grid */
  --color-border-default:   var(--gray-300);  /* inputs, cards */
  --color-border-strong:    var(--gray-400);  /* emphasized / hover */

  /* brand / interactive (one accent does most of the work) */
  --color-bg-brand:         var(--blue-600);
  --color-bg-brand-hover:   var(--blue-700);
  --color-bg-brand-active:  var(--blue-800);
  --color-bg-brand-subtle:  var(--blue-50);   /* tinted backgrounds, selected rows */
  --color-text-brand:       var(--blue-600);
  --color-border-brand:     var(--blue-600);
  --color-ring-focus:       var(--blue-500);  /* focus outline */

  /* status / feedback (each needs: fg, bg-subtle, border, solid) */
  --color-fg-success: var(--green-700);  --color-bg-success-subtle: var(--green-50);
  --color-fg-warning: var(--amber-700);  --color-bg-warning-subtle: var(--amber-50);
  --color-fg-danger:  var(--red-700);    --color-bg-danger-subtle:  var(--red-50);
  --color-fg-info:    var(--blue-700);   --color-bg-info-subtle:    var(--blue-50);

  /* semantic spacing (intent-based aliases of the scale) */
  --space-inset-sm: var(--space-2);  /* tight padding */
  --space-inset-md: var(--space-4);  /* default component padding */
  --space-inset-lg: var(--space-6);  /* card / section padding */
  --space-stack-md: var(--space-4);  /* vertical rhythm between blocks */
}
```

セマンティックトークンがテーマ設定を可能にする理由: `var(--color-bg-surface)` と `var(--color-text-primary)` を使うコンポーネントは**テーマに依存しない**。ダークモードを作るには、`[data-theme="dark"]` の下でそれら約30個のエイリアスを再定義する。コンポーネントは1つも変わらない。この同じ間接参照が、ホワイトラベル、ハイコントラスト、密度を支えている。

### Tier 3 — コンポーネントトークン
セマンティックトークンを指し示す、コンポーネントごとのツマミ。これらは、コンポーネントが独自のオーバーライド面を必要とするとき(ボタンファミリーのテーマ設定、データテーブルの行のサイズ調整)のみ追加する。あらゆるものに事前生成してはならない — 早すぎる抽象化だ。

```css
:root {
  --button-primary-bg:      var(--color-bg-brand);
  --button-primary-bg-hover:var(--color-bg-brand-hover);
  --button-primary-fg:      var(--color-text-on-brand);
  --button-radius:          var(--radius-md);
  --button-height-md:       2.25rem;   /* 36px */
  --input-border:           var(--color-border-default);
  --input-border-focus:     var(--color-border-brand);
  --table-row-height:       var(--size-row, 2.75rem);
  --table-cell-padding-x:   var(--space-3);
}
```

**依存ルール(決して破らない):** コンポーネント → セマンティック → プリミティブ。コンポーネントトークンはセマンティックトークンを参照してよい。セマンティックトークンはプリミティブを参照してよい。逆は決して許されず、コンポーネントが色のためにセマンティックを飛び越えてプリミティブに手を伸ばすこともない。

---

## 3. 命名規則 (W3C DTCG, Tailwind, Carbon, MD3)

### W3C Design Tokens (DTCG) JSON フォーマット — 相互運用の標準
Design Tokens Community Group のフォーマットは、2025年10月に**最初の安定版 (2025.10)** に到達し、Figma, Sketch, Penpot, Style Dictionary, Tokens Studio, Supernova ほかでサポートされている。これを信頼できる唯一の情報源(source-of-truth)となるファイルフォーマットとして使い、その後 **Style Dictionary** で CSS 変数 / Tailwind / iOS / Android にコンパイルする。

主要なルール: プロパティは `$` プレフィックスを持つ。トークンは `$value`(必須)と、通常は `$type` を持つオブジェクトである。`$description` は任意。グループはネストする。参照には `{group.token}`(波括弧のエイリアス構文)を使う。`$type` は省略された場合、最も近い祖先グループから継承される。

```jsonc
{
  "color": {
    "blue": {
      "600": { "$type": "color", "$value": "#2563eb" }
    },
    "bg": {
      "brand":   { "$type": "color", "$value": "{color.blue.600}" },
      "surface": { "$type": "color", "$value": "#ffffff" }
    }
  },
  "space": {
    "$type": "dimension",
    "4": { "$value": "16px" },
    "inset-md": { "$value": "{space.4}", "$description": "default component padding" }
  }
}
```

### CSS カスタムプロパティの命名(ランタイム層)
予測可能なパターンを1つ採用する: `--{category}-{role}-{variant}-{state}`。
- `--color-bg-brand-hover`, `--color-text-secondary`, `--color-border-subtle`
- `--space-inset-md`, `--radius-md`, `--shadow-overlay`, `--z-modal`
- 順序が重要であり、一貫していなければならない: プロパティ → 役割 → 修飾子 → 状態。これにより、トークンが grep でき、オートコンプリートできるようになる。

### 規約チートシート
| システム | カラースケール | セマンティック命名スタイル |
|---|---|---|
| **Tailwind / shadcn** | `blue-50…950` | `--background`, `--foreground`, `--primary`, `--muted`, `--destructive`。それぞれ `-foreground` のペアを持つ |
| **Radix** | `accent-1…12`, `gray-1…12`(+ `-a` アルファ) | ステップの役割: 1–2 アプリ/微妙な背景、3–5 コンポーネント背景(通常/ホバー/アクティブ)、6–8 ボーダー、9–10 ソリッド、11–12 テキスト |
| **Material 3** | reference パレット + トーナル | 役割: `primary`, `on-primary`, `surface`, `surface-container`, `outline` |
| **Carbon** | 露出されない。トークンのみ | `background`, `layer-01/02/03`, `text-primary`, `field-01`, `border-subtle-00`, `support-error` |
| **Ant** | seed → map | `colorPrimary`, `colorBgContainer`, `colorText`, `colorBorder`, `colorError` |

**shadcn の `-foreground` ペアリングは、普遍的に盗む価値がある:** すべての背景トークンには、その上で確実に判読できることが保証された、対応する前景トークンが付属する(`--primary` / `--primary-foreground`、`--card` / `--card-foreground`)。これにより「ここにはどのテキスト色が入るのか?」が、決定を要しない問いになる。

---

## 4. テーマとモード: ライト/ダーク、密度、ホワイトラベル、ハイコントラスト

これら4つのモードはすべて、**同じセマンティック層**の上に乗る。コンポーネントをフォークすることは決してなく、セレクタの下でエイリアスを再定義するだけである。

### ライト / ダーク
セマンティクスを `:root`(ライト)に一度定義し、その後 `.dark` / `[data-theme="dark"]` スコープの下で同じ名前をオーバーライドする。属性/クラスをトグルすることで切り替える(デフォルトには `prefers-color-scheme` を尊重する)。

```css
:root {                       /* light */
  --color-bg-canvas:  #f9fafb;
  --color-bg-surface: #ffffff;
  --color-text-primary: #111827;
  --color-border-default: #d1d5db;
  --color-bg-brand: var(--blue-600);
}
.dark {                       /* dark — same names, repointed */
  --color-bg-canvas:  #0b0f17;
  --color-bg-surface: #151b24;   /* surfaces get LIGHTER with elevation in dark, not darker */
  --color-text-primary: #f3f4f6;
  --color-border-default: #2c3340;
  --color-bg-brand: var(--blue-500);  /* lift brand a step so it pops on dark */
}
```
ダークモードのルール: (1) キャンバスに純粋な `#000` を使わない — 非常に暗いブルーグレーを使う。(2) エレベーションは*より明るい*サーフェスであって、より大きなシャドウではない。(3) アクセントは1ステップ彩度を下げる/明るくし、ちらつかないようにする。(4) シャドウの不透明度を下げ、ボーダー/サーフェスのコントラストに頼る。

### 密度 / コンパクトモード(データ量の多い SaaS では極めて重要)
データテーブル、管理グリッド、ダッシュボードは、コンパクトな密度を提供しなければならない。これを完全に**スペーシング + コントロールの高さ + フォントサイズのトークン**から駆動し、1つの属性でアプリ全体がリフローするようにする。これはまさに Carbon と Material の「dense/contextual」アプローチである。

```css
[data-density="comfortable"] {
  --control-height-md: 2.5rem;   /* 40 */
  --table-row-height:  3rem;     /* 48 */
  --space-inset-md:    var(--space-4);
  --font-size-body:    0.875rem; /* 14 */
}
[data-density="compact"] {
  --control-height-md: 2rem;     /* 32 */
  --table-row-height:  2.25rem;  /* 36 */
  --space-inset-md:    var(--space-2);
  --font-size-body:    0.8125rem;/* 13 */
}
```
2レベル以上(comfortable/compact)を提供し、ユーザーごとに永続化し、タッチターゲットが24px以上を維持するようにする(WCAG 2.2 の最小値。プライマリなタッチには44pxを目指す)。テーブルコンポーネントに行の高さやパディングをハードコードしてはならない — トークンを読むこと。

### ブランドテーマ / ホワイトラベル / マルチテナント
ホワイトラベルでは、**アクセント + いくつかのブランドエイリアス**のみをオーバーライド面として露出し、判読性のためにニュートラル/構造は固定したままにする。テナントのテーマは、ブランドトークンを向け直す小さな CSS ファイル(または注入された `<style>`)である:

```css
[data-tenant="acme"] {
  --color-bg-brand: #7c3aed;  --color-bg-brand-hover: #6d28d9;
  --color-text-brand: #7c3aed; --color-ring-focus: #8b5cf6;
  --radius-md: 0.375rem;       /* even radius can be a brand lever */
}
```
これは Ant の「`colorPrimary` を変えればシステムが残りを再導出する」を反映している。ステータス色(success/warning/danger)はブランドの面の**外**に置くこと — テナントが「エラー」を緑にできてはならない。

### ハイコントラスト / アクセシビリティ
テキストを最大コントラストに押し上げ、ボーダーを太く/暗くし、フォーカスリングを強化する `[data-contrast="high"]` テーマを提供する。目標: 本文テキスト 4.5:1 以上、大きなテキスト & UI/アイコン & ボーダー 3:1 以上(WCAG AA)。`prefers-contrast: more` と `forced-colors`(Windows ハイコントラスト)を尊重する。コントラストは単なるもう1つのセマンティックオーバーライドにすぎないため、コンポーネントの変更はゼロで済む。

### テーマ設定の仕組みのまとめ
- 信頼できる唯一の情報源: スコープ付きセレクタ上の CSS 変数としてのセマンティックトークン。
- 直交する軸が合成される: `theme`(ライト/ダーク) × `density` × `tenant` × `contrast` は `<html>` 上の独立した属性である。どの組み合わせも機能するのは、それぞれがエイリアスを向け直すだけだからだ。
- SSR で安全な切り替え: 誤ったテーマのフラッシュ(flash-of-wrong-theme)を避けるため、最初の描画の前に(インラインスクリプトで)`<html>` に属性を設定する。

---

## 5. 比較調査 — 各システムから良いところを盗む

何を借りるべきかのコンパクトなマップ。これらは「X がこれをどう解決したか見に行き、その考え方をコピーせよ」と読むこと。

| システム | 得意分野 | 借りるべきもの |
|---|---|---|
| **Shopify Polaris** | マーチャント管理画面、データ密度の高い業務ツール | 役割/顕著さ/状態のトークン命名(`text`, `bg-surface`, `bg-fill-brand`)、実用的でコンテンツ優先の管理画面パターン、データを読みやすくする抑制されたニュートラルパレット |
| **IBM Carbon** | エンタープライズ、密なデータテーブル、マルチテーマ | 2つのスペーシングスケール(コンポーネント用 vs レイアウト用)、ネストされたサーフェス用の番号付き**layer トークン**(`layer-01/02/03`)、同じトークン名から生成される第一級の**テーマ**群(White/Gray-10/Gray-90/Gray-100)、世界最高水準のデータテーブル密度 |
| **Material 3** | トークン + テーマ設定の理論、ダイナミックカラー | reference→system→component の3層モデル、コントラストのペアリングが組み込まれた**カラー*役割***(`on-primary`, `surface-container`)、dense/RTL/dark 向けの文脈依存の値 |
| **Atlassian** | 大規模でのマルチプロダクトの一貫性 | トークン優先の移行規律、エレベーション + インタラクション状態のトークン、ビルド時に有効なトークンを強制する `tokens()` 型付きアクセサ |
| **Salesforce Lightning (SLDS)** | エンタープライズ CRM、深いカスタマイズ | 構造とスキンを分離する**スタイリングフック**(CSS カスタムプロパティ)により、コンポーネントをフォークせずに組織ごとのテーマ設定を可能にする — ホワイトラベルの規範的モデル |
| **Radix UI + Radix Colors** | アクセシブルな非スタイルのプリミティブ + カラーサイエンス | ヘッドレスなプリミティブ(スタイリングは自分で所有し、アクセシビリティは処理される)、固定されたステップ役割を持つ**12ステップスケール**(bg/component/border/solid/text)+ 自動的なアクセシブルペアリング + オーバーレイ用のアルファバリアント |
| **Tailwind + shadcn/ui** | 実際のトークン層を持ちつつ素早く出荷 | `@theme` 経由の CSS 変数テーマ設定、自分で所有し編集できるコピーインのコンポーネント、`-foreground` の背景/テキストペアリング、知覚的な均一性のための v4 の OKLCH 色 |
| **Ant Design** | エンタープライズ/管理画面のコンポーネントの幅広さ | **Seed→Map→Alias** の導出(1つの seed を設定すればシステムが残りを計算する)、実戦で鍛えられた巨大なコンポーネントセット、アルゴリズムによるダーク/コンパクトテーマ |

**総合 — 実際に構築すべき合成物:**
- トークンの*アーキテクチャと役割* → Material 3 + Carbon。
- 色の*スケール設計* → Radix(ステップ役割)または Tailwind(50–950)。
- テーマ設定/ホワイトラベルの*仕組み* → Salesforce のスタイリングフック + Ant の seed 導出。
- *密度とデータテーブル* → Carbon + Polaris。
- *実装スタック* → Tailwind + shadcn + Radix プリミティブ。
- *前景のペアリング* → shadcn。

---

## 6. ブートストラップの手順: プロフェッショナルなトークンシステムを素早く

**新しい SaaS に推奨する実用的なデフォルト:** **Tailwind CSS + shadcn/ui(コードを自分で所有するコンポーネント)+ Radix UI プリミティブ**。トークン層は、Tailwind ユーティリティと生の CSS の両方が消費する **CSS 変数**として表現する。これにより、アクセシビリティ(Radix)、速度(shadcn)、実際のセマンティックトークン層、そして容易なテーマ設定が、重厚なデザインシステムの構築なしに手に入る。

### ステップ1 — プリミティブを選ぶ(ゼロから設計しない)
- **ニュートラル + アクセント:** Radix または Tailwind のスケールを採る。純粋なグレーではなく*色味を帯びた*グレー(slate/zinc)を使うと、より洗練されて見える。1つのアクセント色相が大半の仕事をこなす。success/warning/danger/info を追加する。
- **スペーシング:** Tailwind の 4px ベースのスケール(すでに完璧)。発明しないこと。
- **タイポグラフィ:** 1つの UI サンセリフ(Inter, Geist, またはシステムスタック)。スケール: 12/13/14/16/18/20/24/30/36。密な SaaS では本文14px、マーケティングでは16px。
- **角丸:** 1つのベース(`md = 6–8px`)、他はそこから導出する。**シャドウ:** 3–4レベルのみ、柔らかく低不透明度で。

### ステップ2 — セマンティック層を定義する(勝負はすべてここにある)
下記のスターターセットをそのまま使う。完全でテーマ設定可能な SaaS UI を生み出す最小限のものだ。

```css
@layer base {
  :root {
    /* surfaces */
    --color-bg-canvas:#f8fafc; --color-bg-surface:#ffffff;
    --color-bg-subtle:#f1f5f9; --color-bg-muted:#e2e8f0;
    /* text */
    --color-text-primary:#0f172a; --color-text-secondary:#475569;
    --color-text-tertiary:#64748b; --color-text-disabled:#94a3b8;
    --color-text-on-brand:#ffffff;
    /* border */
    --color-border-subtle:#e2e8f0; --color-border-default:#cbd5e1; --color-border-strong:#94a3b8;
    /* brand + interactive */
    --color-bg-brand:#4f46e5; --color-bg-brand-hover:#4338ca; --color-bg-brand-active:#3730a3;
    --color-bg-brand-subtle:#eef2ff; --color-text-brand:#4f46e5;
    --color-border-brand:#4f46e5; --color-ring-focus:#6366f1;
    /* status */
    --color-fg-success:#15803d; --color-bg-success-subtle:#f0fdf4;
    --color-fg-warning:#b45309; --color-bg-warning-subtle:#fffbeb;
    --color-fg-danger:#b91c1c;  --color-bg-danger-subtle:#fef2f2;
    --color-fg-info:#1d4ed8;    --color-bg-info-subtle:#eff6ff;
    /* radius / shadow / motion / spacing aliases */
    --radius-md:0.5rem; --radius-lg:0.75rem;
    --shadow-card:0 1px 2px rgba(16,24,40,.06),0 1px 3px rgba(16,24,40,.1);
    --shadow-overlay:0 12px 24px rgba(16,24,40,.12),0 4px 8px rgba(16,24,40,.08);
    --duration-base:160ms; --ease-standard:cubic-bezier(.2,0,0,1);
    --space-inset-md:1rem; --space-inset-lg:1.5rem;
    /* control sizing (density-aware) */
    --control-height-sm:2rem; --control-height-md:2.25rem; --control-height-lg:2.75rem;
  }
  .dark {
    --color-bg-canvas:#0b1120; --color-bg-surface:#111827;
    --color-bg-subtle:#1f2937; --color-bg-muted:#374151;
    --color-text-primary:#f9fafb; --color-text-secondary:#cbd5e1;
    --color-text-tertiary:#94a3b8; --color-text-disabled:#64748b;
    --color-border-subtle:#1f2937; --color-border-default:#374151; --color-border-strong:#4b5563;
    --color-bg-brand:#6366f1; --color-bg-brand-hover:#818cf8; --color-bg-brand-subtle:#1e1b4b;
    --color-text-brand:#a5b4fc; --color-ring-focus:#818cf8;
    --shadow-card:0 1px 2px rgba(0,0,0,.4); --shadow-overlay:0 12px 24px rgba(0,0,0,.5);
  }
}
```

### ステップ3 — トークンを Tailwind に配線する (v4 `@theme`)
セマンティック変数を Tailwind のテーマ値として露出し、`bg-surface text-secondary border-default` のようなユーティリティが存在するようにする:

```css
@import "tailwindcss";
@theme inline {
  --color-canvas:        var(--color-bg-canvas);
  --color-surface:       var(--color-bg-surface);
  --color-brand:         var(--color-bg-brand);
  --color-text-primary:  var(--color-text-primary);
  --color-border-default:var(--color-border-default);
  --radius-md:           var(--radius-md);
}
/* now: <div class="bg-surface text-primary border border-default rounded-md"> */
```
(shadcn/ui はまさにこのパターンを出荷している: `:root`/`.dark` 上の変数を、`@theme inline` 経由で表出し、`-foreground` ペアを備える。Tailwind v4 では OKLCH を使う — 新しいパレットには OKLCH を推奨する: 知覚的に均一で、より広いガマット、ランプ生成のための予測可能な明度を持つ。)

### ステップ4 — 密度 + テナントの軸を追加する
§4 の `[data-density="compact"]` と `[data-tenant="…"]` のオーバーライドを差し込む。`<html>` に `data-theme`, `data-density`, `data-contrast` を設定する。

### ステップ5 — トークンのみに対してコンポーネントを構築する
すべてのコンポーネントはセマンティック/コンポーネントトークンを読む。コードベースを生の `#`, `px`, `rgba(`, `box-shadow:` で grep する — ヒット1件ごとに欠けているトークンがある。コンポーネントファイル内の生の値がゼロであることが基準だ。

### 任意の工業化
トークンを **DTCG JSON** で記述し、**Style Dictionary** で CSS 変数(web)に、マルチプラットフォームなら iOS/Android にもコンパイルする。Tokens Studio 経由で Figma の変数と同期させ、デザインとコードが1つの情報源を共有するようにする。

---

## 7. コンポーネントAPI / バリアント思考と一貫性ルール

トークンシステムが報われるのは、コンポーネントがそれを一貫して消費する場合のみだ。すべてのコンポーネントを**1つのベース + 直交する軸**としてモデル化する: `variant` × `size` × `state` × `tone`。

### 標準的な軸(すべてのコンポーネントで同じ語彙を使う)
- **variant**(強調/階層): `primary | secondary | outline | ghost | link | destructive`。1つのビューにプライマリアクションはちょうど1つ。
- **size**: `sm | md | lg`(時に `xs`/`icon`)。それぞれが `--control-height-*`、パディング、フォントサイズのトークンにマッピングされる — サイズはトークンの束であって、その場しのぎでは決してない。
- **tone / status**(バッジ、アラート、バナー向け): `neutral | brand | success | warning | danger | info` → ステータストークンの4点セット(`fg`, `bg-subtle`, `border`, `solid`)にマッピングされる。
- **state**: `default | hover | active | focus-visible | disabled | loading | selected`。すべてのインタラクティブなコンポーネントは、これらすべてを定義しなければならない。フォーカス/無効状態の欠落は「未完成に見える」最大の兆候だ。

### 一貫性ルール(コードレビューのゲートとして強制する)
1. **あらゆる視覚的決定に1つの情報源** — 色/スペーシング/角丸/シャドウ/モーション/タイポグラフィはトークンから、以上。
2. **どこでも同一のプロップ名。** `variant`/`size`/`disabled`/`loading` は、Button, Select, Input, Badge のいずれでも同じ意味を持つ。予測可能な API = 予測可能な UI。
3. **フォーカスは譲れない。** すべてのインタラクティブ要素は、`--color-ring-focus` を使った可視の `:focus-visible` リングを描画する(3:1 以上のコントラスト、2px 以上)。代替なしに `outline:none` にしてはならない。
4. **状態はトークン化されるものであって、即興ではない。** ホバー/アクティブは `--color-bg-brand-hover/active` であって、ランダムな不透明度ではない。無効 = `--color-text-disabled` + アフォーダンスの低減であって、あらゆるものに `opacity:.5` をかけるだけではない。
5. **スペーシングはスケールから来る。** コンポーネント内部では `--space-inset-*` を使い、コンポーネント間では stack/gap トークンを使う。マジックナンバーは禁止。
6. **エレベーションはシステムであり**、コンポーネントごとのシャドウではない。3–4個のシャドウトークンが役割にマッピングされる: `card`, `dropdown`, `overlay/modal`。`z-index` トークンをエレベーションに合わせる。
7. **合成せよ、フォークするな。** 新たなニーズ = 新たなバリアント/トークンであって、ハードコードされたスタイルを持つコピペされたコンポーネントではない。
8. **`prefers-reduced-motion` を尊重する** — 本質的でないアニメーションはゲートし、デュレーションはモーショントークンに保つ。
9. **構造的に密度対応** — コントロール/テーブルは高さとパディングのトークンを読むため、コンパクトモードがそのまま機能する。

### バリアント実装パターン (CVA + トークン)
```ts
const button = cva(
  "inline-flex items-center justify-center rounded-md font-medium transition-colors " +
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--color-ring-focus)] " +
  "disabled:opacity-50 disabled:pointer-events-none",
  {
    variants: {
      variant: {
        primary:    "bg-[var(--color-bg-brand)] text-[var(--color-text-on-brand)] hover:bg-[var(--color-bg-brand-hover)]",
        secondary:  "bg-[var(--color-bg-subtle)] text-[var(--color-text-primary)] hover:bg-[var(--color-bg-muted)]",
        outline:    "border border-[var(--color-border-default)] text-[var(--color-text-primary)] hover:bg-[var(--color-bg-subtle)]",
        ghost:      "text-[var(--color-text-primary)] hover:bg-[var(--color-bg-subtle)]",
        destructive:"bg-[var(--color-fg-danger)] text-white hover:brightness-95",
      },
      size: {
        sm: "h-[var(--control-height-sm)] px-3 text-sm",
        md: "h-[var(--control-height-md)] px-4 text-sm",
        lg: "h-[var(--control-height-lg)] px-5 text-base",
      },
    },
    defaultVariants: { variant: "primary", size: "md" },
  }
);
```
他のすべてのコンポーネント(Input, Select, Badge, Alert, Card)も同じ形に従う: トークン化されたベース + 同じ軸の語彙。その均一さ*こそが*磨き上げ(polish)である。

---

## 8. チェックリスト

- [ ] 3層が存在する: プリミティブ → セマンティック → コンポーネント。コンポーネントのコードは、色に関して**セマンティック/コンポーネントトークンのみ**を消費する。
- [ ] 1つのカラースケール規約、1つの 4px スペーシングスケール、1つのタイプスケール、1つの角丸ベース、3–4個のシャドウ。
- [ ] 完全なセマンティック役割セット: surface/canvas/subtle、text primary/secondary/tertiary/disabled、border subtle/default/strong、brand + hover/active/subtle、フォーカスリング、ステータスの4点セット。
- [ ] 背景トークンには、対応する判読可能な前景トークンがある(shadcn の `-foreground` ペアリング)。
- [ ] ダークモード = エイリアスのオーバーライドのみ。コンポーネントはフォークされない。純黒は避ける。エレベーション = より明るいサーフェス。
- [ ] 密度の軸(`comfortable`/`compact`)がトークン経由で高さ/パディング/フォントを駆動する。テーブルは行の高さのトークンを読む。
- [ ] ホワイトラベルはブランドのみのオーバーライド面を露出する。ニュートラルとステータスはロックされる。
- [ ] ハイコントラストテーマ + フォーカスリングが WCAG を満たす(テキスト 4.5:1、UI/ボーダー 3:1)。
- [ ] テーマ/密度/テナント/コントラストは独立した `<html>` 属性であり、最初の描画の前に設定される(FOUC なし)。
- [ ] コンポーネントは `variant`/`size`/`tone`/`state` の語彙を共有する。すべての状態(focus-visible, disabled, loading を含む)が定義されている。
- [ ] コンポーネントファイル内に生の hex/px/rgba/box-shadow がゼロ(grep で検証)。
- [ ] (スケール)トークンは DTCG JSON で記述され、Style Dictionary でコンパイルされ、Figma の変数と同期される。

---

## Sources

- W3C Design Tokens Community Group — https://www.w3.org/community/design-tokens/
- Design Tokens Community Group site — https://www.designtokens.org/
- Design Tokens Format Module (draft 2025.10) — https://www.designtokens.org/tr/drafts/format/
- "Design Tokens specification reaches first stable version" — https://www.w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/
- Style Dictionary — DTCG support — https://styledictionary.com/info/dtcg/
- Material Design 3 — Design tokens overview — https://m3.material.io/foundations/design-tokens/overview
- Material Web — Theming — https://material-web.dev/theming/material-theming/
- shadcn/ui — Theming — https://ui.shadcn.com/docs/theming
- shadcn/ui — Tailwind v4 — https://ui.shadcn.com/docs/tailwind-v4
- Radix Themes — Color — https://www.radix-ui.com/themes/docs/theme/color
- Radix Colors — Understanding the scale — https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale
- Radix Colors — Composing a palette — https://www.radix-ui.com/colors/docs/palette-composition/composing-a-palette
- Shopify Polaris — Color tokens — https://polaris-react.shopify.com/design/colors/color-tokens
- Shopify Polaris — Palettes and roles — https://polaris-react.shopify.com/design/colors/palettes-and-roles
- Shopify polaris-tokens (repo) — https://github.com/Shopify/polaris-tokens
- IBM Carbon — Color — https://carbondesignsystem.com/elements/color/overview/
- IBM Carbon — Spacing — https://carbondesignsystem.com/elements/spacing/overview/
- IBM Carbon — Themes — https://carbondesignsystem.com/elements/themes/overview/
- Atlassian Design — Tokens overview — https://atlassian.design/foundations/tokens
- Atlassian Design — Design tokens — https://atlassian.design/foundations/tokens/design-tokens
- Salesforce — Styling with Design Tokens and Styling Hooks — https://developer.salesforce.com/docs/atlas.en-us.lightning.meta/lightning/tokens_intro.htm
- Salesforce Lightning Design System — https://www.lightningdesignsystem.com/
- Ant Design — Customize Theme (Seed/Map/Alias) — https://ant.design/docs/react/customize-theme/
