---
version: alpha
name: deck-bold — ネオブルータリスト / 高コントラスト
description: 暖色系ニュートラルの紙にほぼ黒のインクと1色のファイアレッドを配し、太い罫線とハードシャドウで「自信・大胆・高コントラスト」を伝えるスライドデッキの基調
colors:
  primary: "#F1E6CB"
  secondary: "#ECECE8"
  tertiary: "#D8000F"
  neutral: "#1C1410"
  surface: "#F1E6CB"
  on-surface: "rgba(28, 20, 16, 0.58)"
typography:
  headline-display:
    fontFamily: "Space Grotesk, sans-serif"
    fontSize: 260px
    fontWeight: 700
    lineHeight: 0.85
    letterSpacing: -0.03em
    textTransform: uppercase
  headline-lg:
    fontFamily: "Space Grotesk, sans-serif"
    fontSize: 130px
    fontWeight: 700
    lineHeight: 0.9
    letterSpacing: -0.02em
    textTransform: uppercase
  headline-md:
    fontFamily: "Space Grotesk, sans-serif"
    fontSize: 56px
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: -0.015em
    textTransform: uppercase
  body-lg:
    fontFamily: "Inter, sans-serif"
    fontSize: 28px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0em
  body-md:
    fontFamily: "Inter, sans-serif"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0em
  label-md:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0.1em
spacing:
  pad: 96px
components:
  kicker:
    top: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.neutral}"
    textTransform: uppercase
  heading:
    top: 140px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    fontFamily: "{typography.headline-md.fontFamily}"
    fontSize: "{typography.headline-md.fontSize}"
    lineHeight: "{typography.headline-md.lineHeight}"
    textColor: "{colors.neutral}"
  body-area:
    top: 260px
    left: "{spacing.pad}"
    right: "{spacing.pad}"
    bottom: 132px
  pagenum:
    bottom: 48px
    left: "{spacing.pad}"
    fontFamily: "{typography.label-md.fontFamily}"
    fontSize: "{typography.label-md.fontSize}"
    textColor: "{colors.neutral}"
  nb-card:
    border: "4px solid {colors.neutral}"
    backgroundColor: "#FFFFFF"
    boxShadow: "8px 8px 0 {colors.neutral}"
    borderRadius: 0
---

## Overview

このトーンは「自信に満ち、大胆で、高コントラスト」なデッキ向けの既定値である。暖色系ニュートラルの紙(`primary` #F1E6CB)にほぼ黒のインク(`neutral` #1C1410)、そしてちょうど1色のファイアレッド(`tertiary` #D8000F)を配給制で使う。厳格なグリッドの上に、太い罫線とゼロブラーのハードシャドウ(`box-shadow: 8px 8px 0 #1C1410`)というネオブルータリストの文法を敷き、ディスプレイ書体は本文の3〜20倍サイズ・行間1未満・負のトラッキングで「見出し自体がグラフィック」として読ませる。

## Colors

- **Primary (#F1E6CB)**: 全スライド共通の基調背景(紙)。暖色系ニュートラルで、純白は使わない
- **Secondary (#ECECE8)**: primaryよりわずかに冷たい紙のバリエーション。セクション区切りや反転スライドの地に使う
- **Tertiary (#D8000F, 唯一のアクセント/ファイアレッド)**: デッキ全体で唯一の彩度の高い色。CTA相当の要素・ヒーロー統計・カードの上端ストリップにのみ使う
- **Neutral (#1C1410, ほぼ黒のインク)**: 見出し・本文・罫線・シャドウすべてに使う唯一のインク色。純黒(#000)ではなく温度を持たせる
- **On-surface (rgba(28,20,16,0.58), 二次テキスト)**: キャプション・出典行。neutralの58%不透明度
- **Surface (#F1E6CB)**: primaryと同一。カードは白(#FFFFFF)を専用色として別途使う(下記nb-card参照)

紙/インク/アクセントの3役割はセルごとに入れ替えてよい — 同じ3値で4色目を足さずに多様性を作るのがこのトーンの規律。

## Typography

- **ディスプレイ(Space Grotesk 700)**: 見出しそのものがレイアウト。`headline-display`(260px)は表紙・セクション区切りの巨大タイポ、`headline-lg`(130px)はステートメント・ヒーロー統計、`headline-md`(56px)はコンテンツスライドの見出し。すべて`uppercase`+負のトラッキング
- **本文(Inter 400)**: 補足情報。装飾せず読みやすさに徹する
- **モノスペース(JetBrains Mono 700)**: ラベル・ページ番号・凡例・出典行。`uppercase`+`letter-spacing: 0.1em`。「計器パネル」の声

段階間の跳躍(260px→56px→18px)が大胆さの正体であり、各段階は一貫して1つの役割(ディスプレイ=唯一のアイデア/本文=補足/モノ=メタデータ)に対応させる。

Google Fonts(1リンクに結合、Latin+CJKを分割しない):

```html
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500&family=JetBrains+Mono:wght@500;700&family=Noto+Sans+JP:wght@700;900&display=swap" rel="stylesheet">
```

### CJK拡張（和文組版）

| 項目 | 値 |
| --- | --- |
| フォントフォールバックチェーン | 見出し: `Space Grotesk, Noto Sans JP, sans-serif` / 本文: `Inter, Noto Sans JP, sans-serif` / ラベル: `JetBrains Mono, monospace` |
| 大文字化・負のトラッキング | CJKでは完全に外す(uppercase/letter-spacing負を適用しない) |
| 行間 | 本文 1.5〜1.6、見出し 1.0〜1.15(和文は欧文の0.85〜0.95より広めに) |
| 改行 | CJKディスプレイ見出しは`<br>`で文節境界を手動指定する(runtime-contract.md参照) |

## Layout

固定パディング `pad: 96px`。コンテンツスライドの座標スケルトン:

```css
.kicker    { top: 48px;  left: var(--pad); font-size: 14px; }
.heading   { top: 140px; left: var(--pad); right: var(--pad); font-size: 56px; line-height: 0.95; text-transform: uppercase; }
.body-area { top: 260px; left: var(--pad); right: var(--pad); bottom: 132px; }
.pagenum   { bottom: 48px; left: var(--pad); font-size: 14px; }
```

表紙・セクション区切り・ステートメント・クロージングはchrome-freeで、巨大なディスプレイタイポやアクセントパネルがキャンバスの60%以上を占めてよい。レイアウト分類(カバー/TOC/セクション区切り/ステートメント/統計グリッド/カードグリッド/タイムライン/比較/チャート/クロージング)の組み立て方は上記Typography/Colorsの規律の範囲で自由に選ぶ。

## Elevation & Depth

シャドウは装飾ではなく構造。`box-shadow: 8px 8px 0 var(--neutral)`(ゼロブラー、1:1オフセット、色はボーダー・テキストと同一インク)のみを使う。回転(±1〜12deg)を使う場合はアラインメント後の小さな制御されたオフセットとして適用し、傾きの方向は`nth-child(odd) -2deg / even 2deg`で交互にする。

## Shapes

角は常に直角(`border-radius: 0`)。ボーダーは`4px solid var(--neutral)`を基本とし、太さを変える場合も同一インク色を保つ。円形を使う場合はドットグリッド背景や単一のバッジ的要素に限定する。

## Components

- **kicker**: 左上のラベル。`label-md`書体、`neutral`色、uppercase
- **heading**: `headline-md`書体、`neutral`色、uppercase、negative tracking
- **body-area**: 本文領域。`body-lg`/`body-md`で文字量に応じて調整
- **pagenum**: 左下、`label-md`書体、`neutral`色(`NN / TT`表記)
- **nb-card(ネオブルータリストカード)**: `border: 4px solid var(--neutral)`、`background: #fff`、`box-shadow: 8px 8px 0 var(--neutral)`、`border-radius: 0`。hover相当は`translate(-2px,-2px)`+シャドウを`6px 6px 0`に縮める

## Do's and Don'ts

- Do: アクセント色(`tertiary` #D8000F)は1画面につき最重要な1要素にのみ使う(配給制)
- Don't: `tertiary`を装飾目的で複数箇所に増やさない — 希少性が失われると「シグナル」として読まれなくなる
- Do: シャドウの色・ボーダーの色・テキストの色は必ず同一インク(`neutral`)に統一する
- Don't: シャドウにブラーをかけない(ゼロブラー・1:1オフセットが崩れるとフィルターの事故に見える)
- Do: 回転を使う場合は厳格なグリッドの上に小さなオフセットとして乗せる
- Don't: 装飾モチーフを複数種類同時に使わない(1つ選び、デッキ全体で反復する)

## この値の出どころ

ボールド/ブルータリスト/プレイフル/レトロのビジュアルシステム・レシピが挙げる4イディオム(ネオブルータリストのカードシステム/エディトリアルなブロックグリッド/ポスター・プリント/スキュアモーフィック・レトロ)のうち、最も文法が明確な**ネオブルータリストのカードシステム**を具体的な既定パレット(紙 #F1E6CB / インク #1C1410 / アクセント #D8000F)とフォントペアリング(Space Grotesk + JetBrains Mono)として確定させたもの。同じ「自信・大胆・高コントラスト」トーンのデッキであれば、このファイルの値をコピーしてそのまま使ってよい。ポスター調やレトロ調など別のイディオムが必要な場合は、上記の3役割配色(紙/インク/1色のアクセント)とハードシャドウの文法だけを踏襲し、値をこのファイル内で選び直す。
