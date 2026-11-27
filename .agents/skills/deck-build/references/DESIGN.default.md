---
version: alpha
name: deck-default — okamu-agent 機能一覧 はじめてガイド
description: 温かみのある近黒背景と琥珀（アンバー）の単一アクセントで、「エディトリアル・静か・開発者向けドキュメント」のトーンを伝えるスライドデッキの基調
colors:
  primary: "#17140F"
  secondary: "#1F1811"
  tertiary: "#CC7A3C"
  neutral: "#ECE4D6"
  surface: "#1F1811"
  on-surface: "rgba(236, 228, 214, 0.6)"
typography:
  headline-lg:
    fontFamily: "Noto Serif JP, serif"
    fontSize: 56px
    fontWeight: 900
    lineHeight: 1.35
    letterSpacing: 0em
  headline-md:
    fontFamily: "Noto Serif JP, serif"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: 0em
  body-lg:
    fontFamily: "Noto Sans JP, sans-serif"
    fontSize: 22px
    fontWeight: 300
    lineHeight: 1.7
    letterSpacing: 0.02em
  body-md:
    fontFamily: "Noto Sans JP, sans-serif"
    fontSize: 18px
    fontWeight: 300
    lineHeight: 1.7
    letterSpacing: 0.02em
  label-md:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: 15px
    fontWeight: 500
    lineHeight: 1.25
    letterSpacing: 0.02em
spacing:
  pad: 96px
components:
  kicker:
    top: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.on-surface}"
  rule:
    top: 96px
    left: "{spacing.pad}"
    width: 36px
    height: 2px
    backgroundColor: "{colors.tertiary}"
  heading:
    top: 140px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    fontFamily: "{typography.headline-lg.fontFamily}"
    fontSize: "{typography.headline-lg.fontSize}"
    lineHeight: "{typography.headline-lg.lineHeight}"
    textColor: "{colors.neutral}"
  body-area:
    top: 272px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    bottom: 132px
  pagenum:
    bottom: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.on-surface}"
  ghost-number:
    backgroundColor: "rgba(236, 228, 214, 0.05)"
    fontSize: 600px
---

## Overview

読者は開発者向けドキュメントを読みに来ており、装飾ではなく情報そのものに集中したい。だからこのデッキは「エディトリアル・静か」という一つのトーンだけを世界観の軸に置き、色数を最小限に絞る。背景は温かみのある近黒(`primary` #17140F)、文字は温かいオフホワイト(`neutral` #ECE4D6)とし、純黒・純白を避けることで冷たい印象を避けつつ落ち着きを保つ。唯一のアクセントである琥珀色(`tertiary` #CC7A3C)は、キッカーとヘッディングの間のアクセントルールなど「ここに区切りがある」ことを示す用途にのみ使い、装飾のために増やさない。これは「開発者向けドキュメントは静かであるべきだ」という編集方針の視覚的な翻訳である。

## Colors

- **Primary (#17140F)**: 全スライド共通の基調背景。温かみのある近黒とし、無機質な純黒を避ける
- **Secondary (#1F1811, セクション区切り用の変奏)**: セクション区切りスライドで使う、primaryよりわずかに明るい背景バリエーション。同系色の階調だけで場面転換を示し、新しい色を持ち込まない
- **Tertiary (#CC7A3C, 唯一のアクセント/琥珀)**: サイト全体で唯一の暖色。アクセントルール・強調要素にのみ使う。色を絞ることで「ここが区切り・強調点である」ことを一目で示す
- **Neutral (#ECE4D6, 温かいオフホワイト)**: 見出し・本文の基本文字色。純白(#FFF)を避けることで背景の温かみと調和させる
- **On-surface (rgba(236, 228, 214, 0.6), 二次テキスト)**: キッカー・ページ番号・キャプションなど、本文より優先度の低い情報の文字色。neutralの60%不透明度で視線の優先順位を作る
- **Surface (#1F1811)**: セクション区切り背景と同一値を、パネル的な要素があれば表面色として流用する

三次/クローム用途にはさらに薄い `rgba(236, 228, 214, 0.34)` と、ヘアライン用の `rgba(236, 228, 214, 0.14)` を追加のニュートラル階調として使う（トークン化はせず、neutralからのアルファ派生として都度計算する）。

## Typography

日本語コンテンツが主体のデッキでは、Latin/CJKのベースラインずれを避けるため「戦略A: 1つのCJKファミリーがすべてを担う」を採用する。

- **Headline (見出し)**: Noto Serif JP, weight 700〜900。`headline-lg`(56px)はコンテンツスライドの見出し、`headline-md`(40px)は表紙・セクション区切りなどchrome-freeレイアウトの大見出しに使う想定
- **Body (本文)**: Noto Sans JP, weight 300。軽やかな本文と太い見出しのコントラストで階層をつくる。`body-lg`/`body-md`のサイズは今回の提案値であり、実デッキでの検証値は見出し(56px)とラベル(15px)のみ — 本文サイズはスライドごとの文字量に応じて調整する余地を残す（**要確認**）
- **Label (キッカー/ページ番号)**: JetBrains Mono, weight 500, 15px。コード/メタ情報の質感を持たせ、本文の和文フォントと区別することで「これは装飾的クロームである」ことを示す

Google Fonts（1リンクに結合、Latin+CJKを分割しない）:

```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;500;700;900&family=Noto+Sans+JP:wght@300;400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
```

見出しは1行に収まる文言を選ぶ（目安: 56pxで全角29字程度まで）。2行必要なメッセージは、表紙/セクション区切り/ステートメント/引用/結びの専用レイアウト（chrome-free）側に持っていく。

### CJK拡張（和文組版）

| 項目 | 値 |
| --- | --- |
| フォントフォールバックチェーン | `Noto Serif JP, Noto Sans JP, JetBrains Mono` を役割ごとに固定し、混在させない |
| 行間 | 本文 1.7、見出し 1.35（和文は欧文より広めに取り、圧迫感を避ける） |
| 字間 | 本文 0.02em（詰まりすぎを緩和） |
| 禁則処理 | ブラウザ標準の禁則処理に委ね、句読点・閉じ括弧が行頭に来ないようにする |

## Layout

固定パディング `pad: 96px` をスライド全体で使い回す（`runtime-contract.md` の座標スケルトンルールに従う）。

コンテンツスライドの座標スケルトン（レイアウトが変わってもこの4点は動かさない）:

```css
.kicker   { top: 48px;  left: var(--pad); font-size: 15px; }
.rule     { top: 96px;  left: var(--pad); width: 36px; height: 2px; background: var(--accent); }
.heading  { top: 140px; left: var(--pad); right: var(--pad); font-size: 56px; line-height: 1.35; }
.body-area{ top: 272px; left: var(--pad); right: var(--pad); bottom: 132px; }
.pagenum  { bottom: 48px; left: var(--pad); font-size: 15px; }
```

`style-editorial.md` 通り、表紙・セクション区切り・ステートメント級の大見出し・引用・結びは通常のコンテンツスケルトンから外れてよい（chrome-freeレイアウト）。ただしステートメントスライドも「キッカー/ページ番号の座標」だけは他のコンテンツスライドと揃える（座標スケルトンの4点のうち、見出し/本文エリアの境界だけをそのスライド専用に広げる）。

## Elevation & Depth

このトーンでは影や深度による演出を使わない。フラットな背景と、ヘアライン(`rgba(236, 228, 214, 0.14)`)による最小限の区切りだけで階層を作る — エディトリアルな静けさを保つため、持ち上げ効果や光源表現は加えない。

## Shapes

角丸は使わない（矩形のまま）。唯一の形状的モチーフはアクセントルール（36×2pxの直線）とヘアライン区切りで、いずれも直線的・簡素なものに限定する。

## Components

- **kicker**: 各コンテンツスライド左上のラベル。`label-md`書体、`on-surface`色
- **rule（アクセントルール）**: キッカーと見出しの間に置く 36×2px の `tertiary` 色の線。すべてのコンテンツ/表紙/セクション区切りスライドで共通の、唯一の装飾モチーフ
- **heading**: `headline-lg`書体、`neutral`色
- **body-area**: 本文コンテンツを配置する領域（フォント指定はスライド種別ごとに調整）
- **pagenum**: 右下ではなく左下、`label-md`書体、`on-surface`色（`NN / TT`表記）
- **ghost-number（ゴースト数字）**: セクション区切りスライドのみ、背景に `rgba(236, 228, 214, 0.05)` 程度の巨大な数字（600px前後）を右下に配置する

## Do's and Don'ts

- Do: アクセント色(`tertiary` #CC7A3C)はアクセントルールなど、区切り・強調の合図としてのみ使う
- Don't: `tertiary`を装飾目的で複数箇所に増やさない — 色を絞る規律が崩れると「静かなトーン」が壊れる
- Do: 座標スケルトンの4点（kicker/rule/heading/body-area/pagenumの位置）は、レイアウトが変わってもデッキ全体で固定する
- Don't: 個々のスライドで見出しの位置やサイズを微調整しない — 矢印キーで送るたびに視線が迷子になる
- Do: 見出しは1行に収まる文言を選ぶ（56pxで全角29字程度まで）。収まらない場合はchrome-freeレイアウトに切り替える
- Don't: 純黒・純白を使わない — 温かみのある近黒(`primary`)と温かいオフホワイト(`neutral`)を必ず使う

## この値の出どころ

`okamu-agent-guide.html`（`features-deck/03-build/`）で実装・検証済み。25枚構成、CJKのみのデッキで、フォント読み込み・はみ出し・座標一貫性をブラウザ実機で確認している。ただし本文(`body-lg`/`body-md`)のフォントサイズは今回の形式変換にあたっての提案値であり、実デッキでは座標(位置)のみが固定されフォントサイズはスライドごとに調整されていた点に注意する（**要確認**）。同様のトーン（開発者向けドキュメント、静か、装飾を切り詰める）のデッキであれば、このファイルの値をコピーしてそのまま使ってよい。
