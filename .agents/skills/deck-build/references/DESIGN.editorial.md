---
version: alpha
name: deck-editorial — エディトリアル / セリフ / 静謐
description: 温かみのある深緑の背景と、燃えるような朱の単一アクセントで「エレガント・文学的・格調高い」トーンを伝えるスライドデッキの基調
colors:
  primary: "#192B1B"
  secondary: "#20361F"
  tertiary: "#C8524A"
  neutral: "#D4CFBF"
  surface: "#20361F"
  on-surface: "rgba(212, 207, 191, 0.6)"
typography:
  headline-display:
    fontFamily: "Cormorant Garamond, serif"
    fontSize: 208px
    fontWeight: 600
    lineHeight: 0.92
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: "Cormorant Garamond, serif"
    fontSize: 64px
    fontWeight: 600
    lineHeight: 0.98
    letterSpacing: -0.01em
  headline-md:
    fontFamily: "Cormorant Garamond, serif"
    fontSize: 40px
    fontWeight: 500
    lineHeight: 1.05
    letterSpacing: -0.01em
  body-lg:
    fontFamily: "Work Sans, sans-serif"
    fontSize: 26px
    fontWeight: 300
    lineHeight: 1.6
    letterSpacing: 0em
  body-md:
    fontFamily: "Work Sans, sans-serif"
    fontSize: 22px
    fontWeight: 300
    lineHeight: 1.6
    letterSpacing: 0em
  label-md:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 1.25
    letterSpacing: 0.14em
spacing:
  pad: 96px
components:
  kicker:
    top: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.on-surface}"
    textTransform: uppercase
  rule:
    top: 96px
    left: "{spacing.pad}"
    width: 36px
    height: 1px
    backgroundColor: "{colors.tertiary}"
  heading:
    top: 148px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    fontFamily: "{typography.headline-lg.fontFamily}"
    fontSize: "{typography.headline-lg.fontSize}"
    lineHeight: "{typography.headline-lg.lineHeight}"
    textColor: "{colors.neutral}"
    maxWidth: 68%
  body-area:
    top: 280px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    bottom: 132px
  pagenum:
    bottom: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.on-surface}"
  ghost-numeral:
    fontFamily: "{typography.headline-display.fontFamily}"
    fontSize: 340px
    color: "rgba(212, 207, 191, 0.06)"
---

## Overview

このトーンは「静かで格調高く、文学的」なデッキ向けの既定値である。純黒・純白を避けた温かい深緑の背景(`primary` #192B1B)に、温かいオフホワイト(`neutral` #D4CFBF)の文字を置き、唯一のアクセントである朱(`tertiary` #C8524A)はキッカーと見出しの間の短いアクセントルールなど「区切り」の合図にのみ使う。ディスプレイセリフ(Cormorant Garamond)と軽い本文サンセリフ(Work Sans)、大文字トラッキングのモノスペース(JetBrains Mono)という3声の役割分担が、装飾を増やさずに階層を作る。

## Colors

- **Primary (#192B1B)**: 全スライド共通の基調背景。温度を持った深緑で、無機質な純黒を避ける
- **Secondary (#20361F, セクション区切り用の変奏)**: primaryよりわずかに明るい同系色。場面転換を色相ではなく階調だけで示す
- **Tertiary (#C8524A, 唯一のアクセント/朱)**: デッキ全体で唯一の暖色。アクセントルール・イタリックの強調語にのみ使う
- **Neutral (#D4CFBF, 温かいオフホワイト)**: 見出し・本文の基本文字色。純白は使わない
- **On-surface (rgba(212,207,191,0.6), 二次テキスト)**: キッカー・ページ番号・出典表記。neutralの60%不透明度
- **Surface (#20361F)**: secondaryと同一値をパネル的要素の表面色として流用する

三次/ヘアライン用途には `rgba(212,207,191,0.32)`(三次テキスト)と `rgba(212,207,191,0.12)`(ヘアライン)を、neutralからのアルファ派生として都度計算する(トークン化はしない)。

## Typography

**普遍の三位一体** — 正確に三つの声、それぞれに一つの役割:

- **ディスプレイセリフ(Cormorant Garamond)**: 見出しと大きな数字専用。`headline-display`(208px)は表紙・セクション区切りなどchrome-freeレイアウト、`headline-lg`(64px)はコンテンツスライドの見出し、`headline-md`(40px)は引用・結びの中見出し
- **本文サンセリフ(Work Sans, weight 300)**: 本文専用、背景へ退く軽やかな声。太字にしない
- **モノスペース(JetBrains Mono)**: ラベル・クローム・メタデータ専用。`uppercase` + `letter-spacing: 0.14em`

ウェイトの哲学は「羽のように軽く」に統一する(セリフ600以下・本文300、ボールド化しない)。イタリックの`<em>`は強調でなく装飾として`color: var(--tertiary)`に切り替える。

Google Fonts(1リンクに結合、Latin+CJKを分割しない):

```html
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Work+Sans:wght@300;400&family=JetBrains+Mono:wght@400;500&family=Noto+Serif+JP:wght@500;600;700&family=Noto+Sans+JP:wght@300;400&display=swap" rel="stylesheet">
```

### CJK拡張（和文組版）

| 項目 | 値 |
| --- | --- |
| フォントフォールバックチェーン | 見出し: `Cormorant Garamond, Noto Serif JP, serif` / 本文: `Work Sans, Noto Sans JP, sans-serif` / ラベル: `JetBrains Mono, monospace`(和文はラテン部分のみに適用し、CJKはNoto Serif/Sans JPに委ねる) |
| 行間 | 本文 1.6〜1.75、見出し 0.98〜1.1(和文は欧文より広めに) |
| 字間 | 和文見出しはトラッキング0、大文字化なし。ラベルの英字のみ0.14em |
| 改行 | CJKディスプレイ見出しは`<br>`で文節境界を手動指定する(runtime-contract.md参照) |

## Layout

固定パディング `pad: 96px`。コンテンツスライドの座標スケルトン(レイアウトが変わっても4点は固定):

```css
.kicker    { top: 48px;  left: var(--pad); font-size: 14px; }
.rule      { top: 96px;  left: var(--pad); width: 36px; height: 1px; background: var(--accent); }
.heading   { top: 148px; left: var(--pad); right: var(--pad); font-size: 64px; line-height: 0.98; max-width: 68%; }
.body-area { top: 280px; left: var(--pad); right: var(--pad); bottom: 132px; }
.pagenum   { bottom: 48px; left: var(--pad); font-size: 14px; }
```

表紙・セクション区切り・ステートメント・大引用・結びはchrome-free(キッカー/ページ番号を含む座標スケルトンから外れてよい)。レイアウト分類(表紙/TOC/セクション区切り/ステートメント/統計行/大引用/二段組/リスト/比較/チャート/タイムライン/結び)の組み立て方は元の `style-editorial.md` のレイアウト分類節と同一。

## Elevation & Depth

影や光源による立体表現は使わない。フラットな背景と、ヘアライン(`rgba(212,207,191,0.12)`)による最小限の区切りだけで階層を作る。

## Shapes

角丸は使わない(矩形のまま)。形状モチーフは3つに限定する: (1) 36×1pxのアクセントルール、(2) `rgba(212,207,191,0.06)`のゴースト数字(340px)、(3) ヘアライン区切り。

## Components

- **kicker**: 左上のラベル。`label-md`書体、`on-surface`色、uppercase
- **rule(アクセントルール)**: キッカーと見出しの間の36×1pxの`tertiary`線。全レイアウト共通の唯一の装飾モチーフ
- **heading**: `headline-lg`書体、`neutral`色、幅55〜68%で折り返す
- **body-area**: 本文領域。行長は`max-width: 56ch`
- **pagenum**: 左下、`label-md`書体、`on-surface`色(`NN / TT`表記)
- **ghost-numeral**: セクション区切りのみ、背景に巨大な数字を配置(`headline-display`書体、340px、6%不透明度)

## Do's and Don'ts

- Do: アクセント色(`tertiary` #C8524A)は区切り・強調の合図としてのみ使う。スライドごとに一度が目安
- Don't: `tertiary`を装飾目的で複数箇所に増やさない
- Do: 座標スケルトンの5点(kicker/rule/heading/body-area/pagenum)はデッキ全体で固定する
- Don't: 個々のスライドで見出しの位置・サイズを微調整しない
- Do: 純黒・純白を使わない。必ず`primary`(温かい深緑)と`neutral`(温かいオフホワイト)を使う
- Don't: セリフ書体をボールド化しない(ウェイトの哲学「羽のように軽く」が崩れる)

## この値の出どころ

エディトリアル/セリフ/静謐のビジュアルシステム・レシピ(温かみのある背景+一つのアクセント、ディスプレイセリフ/本文サンセリフ/モノスペースの三位一体、ウェイトの哲学を一つに絞る、という組み立て方)を、具体的な既定パレット(`--bg: #192b1b` / `--fg: #d4cfbf` / `--accent: #c8524a`)とフォントペアリング(Cormorant Garamond + Work Sans + JetBrains Mono)として確定させたもの。同じ「静か・文学的・格調高い」トーンのデッキであれば、このファイルの値をコピーしてそのまま使ってよい。より異なる配色が必要な場合は、上記Colors/Typographyの構造(2〜3色相・bg/fg/単一アクセント、三声のフォント役割分担、ウェイトの哲学を一つに絞る)だけを踏襲し、値をこのファイル内で選び直す。
