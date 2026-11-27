---
version: alpha
name: tamusite — Meniscus
description: 冷たい深海を降りていく静けさと、水滴の張力に宿る唯一の暖色光で「集中と信頼」を伝える技術ブログ&ポートフォリオの基調
colors:
  primary: "#0B1122"
  secondary: "#BEDCFF"
  tertiary: "#FBBF24"
  neutral: "rgba(255, 255, 255, 0.92)"
  surface: "#1B2A52"
  on-surface: "rgba(255, 255, 255, 0.64)"
typography:
  headline-display:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 64px
    fontWeight: 700
    lineHeight: 1.0
    letterSpacing: 0em
  headline-lg:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: 0em
  headline-md:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: 0em
  body-lg:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 20px
    fontWeight: 400
    lineHeight: 1.7
    letterSpacing: 0.04em
  body-md:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.7
    letterSpacing: 0.04em
  body-sm:
    fontFamily: "Noto Sans JP, Inter, system-ui, sans-serif"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: 0.04em
  label-md:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.25
    letterSpacing: 0em
rounded:
  sm: 8px
  md: 12px
  lg: 16px
  full: 9999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 32px
  xl: 64px
components:
  water-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.neutral}"
    rounded: "{rounded.lg}"
    padding: 24px
  water-card-medium:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.lg}"
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: 12px
  button-primary-hover:
    backgroundColor: "#F59E0B"
  bubble-hover:
    rounded: "{rounded.full}"
---

## Overview

読者は技術記事を読みに来て、そこで思考を止めずに集中し、書き手の技術力を静かに信頼して帰っていく必要がある。派手な演出でその集中を奪ってはいけない——だからこのサイトは「深海に潜っていく」という一つのメタファーだけを世界観の軸に置く。画面の背景は上から下へ深度を増しながら暗く冷たくなり(`depth-0` → `abyss`)、唯一の暖色である `tertiary`(#FBBF24) だけが「ここに光源がある」という信号として機能する。色数を絞ることで、読者の注意は自然と本文とインタラクティブ要素に集中する。UIの縁取りは水滴の表面張力(meniscus)として描かれ、静止していても「触れられる」ことを予感させる控えめなアフォーダンスになる——これは技術者としての「派手さより精度」という人格の視覚的な翻訳である。

## Colors

- **Primary (#0B1122)**: ページ全体の基調背景（深度ランプの中間層 `depth-2`）。ほぼ黒だが純黒ではないことで、無機質な圧迫感を避けつつ「深く静かな場所にいる」という感覚を保つ
- **Secondary (#BEDCFF, 水面の縁)**: パネル・カードの境界線と `meniscus` ホバー時の輪郭。冷たい青みの光で「水面の下にいる」ことを常に示す、主張しないが消えない縁
- **Tertiary (#FBBF24, 唯一の光源)**: サイト全体で唯一の暖色。CTA・アクティブなリンク・重要なアクションにのみ使う。色を絞ることで「押すべき場所」「今どこにいるか」を一目で示す、いわば深海の中の灯り
- **Neutral (rgba(255,255,255,0.92))**: 本文・見出しの文字色。純白(#FFF)ではなく92%の不透明度にすることで、暗い水面越しに見ているような柔らかさを残しつつ、AAコントラストを担保する
- **Surface (#1B2A52, depth-0)**: パネル・カードの表面色。背景(primary)より一段浅い深度を割り当てることで、コンテンツが「水面に近い、より見える層」にあることを示す
- **On-surface (rgba(255,255,255,0.64))**: キャプション・メタ情報・日付など二次情報の文字色。主文と同じ白だが不透明度を落とし、視線の優先順位を作る

## Typography

日本語の技術記事を長時間読ませることが最優先の要件のため、和文フォントを主役に据える。

- **Headlines**: Noto Sans JP(フォールバック: Inter → system-ui), weight 700。定石通りの太さを選ぶが、サイズは64/40/32pxの3段に絞り、装飾ではなく情報の階層だけを担わせる
- **Body**: Noto Sans JP, weight 400, line-height 1.6〜1.7。和文は欧文(1.4〜1.5)より広い行間を必要とするため、長文記事でも読み疲れない値を優先する。字間は0.04emとし、和文特有の文字の詰まりを緩める
- **Labels**: Inter, weight 400, 12px。タイムスタンプ・カテゴリラベルなど機能的情報にのみ使い、本文の和文フォントと区別することで「これはメタデータである」ことを示す

**要確認**: 現状コードベースには `next/font` によるフォント読み込みが存在せず、システムフォント(system-ui)にフォールバックしている。上記のNoto Sans JP/Interは今回の提案値であり、実装時にフォント読み込みを追加する必要がある。

### CJK拡張（和文組版）

| 項目 | 値 |
| --- | --- |
| フォントフォールバックチェーン | `Noto Sans JP, Inter, system-ui, sans-serif`（和文優先、欧文・数字はInterで補完） |
| 行間 | 本文 1.6〜1.7、見出し 1.0〜1.25（和文は欧文より広めに取り、圧迫感を避ける） |
| 字間 | 本文 0.04em（詰まりすぎを緩和。ラベルの英字は0emのまま） |
| 禁則処理 | 句読点(、。)・閉じ括弧が行頭に来ないよう `word-break: normal` + ブラウザ標準の禁則処理に委ねる。行末の開き括弧・記号の追い出しはCSS `line-break: strict` を基本とする |
| OpenType機能 | 本文に `font-feature-settings: "palt", "kern"` を適用し、和文のプロポーショナルメトリクスとカーニングで字送りの間延びを抑える |
| 和欧混植 | 和文中の半角英数字・記号の前後に微小な余白(和欧間スペーシング)を入れ、詰まりを回避する |
| 縦書き | 非対応（技術ブログのため横書きのみを前提とする） |

## Layout

8pxスケールのスペーシング(xs:4/sm:8/md:16/lg:32/xl:64)。記事本文は可読性を優先し、テキストコンテナの最大幅を絞る(目安: 720px程度)一方、トップページの世界観演出(`world-layer`等)はビューポート全幅を使う。情報を詰め込むより「読むべき場所」だけを見せることを優先する。

## Elevation & Depth

シャドウによる一般的な「持ち上げ」ではなく、**深度(depth)**という一つの物理法則で階層を表現する。要素が手前にあるほど明るく浅い色(`depth-0`)、奥にあるほど暗く冷たい色(`depth-4`〜`abyss`)を持つ。加えて `water-shadow`(`0 8px 32px rgba(8,16,38,0.32)`)を水中の淀みとして併用し、パネルが「水面下に沈んでいる」ことを示す。フラットな影ではなく、常に青みを帯びた沈み込みの影にすることで世界観の一貫性を保つ。

## Shapes

角丸は sm:8px / md:12px / lg:16px / full:9999px。直角ほど硬質ではなく、大きな丸みほど親しみやすさに寄りすぎない中間値を選び、「精密だが冷たくない」印象を作る。`bubble-hover` のようなインタラクティブ要素は `full`(完全な円)にし、水滴という比喩を形として明示する。

## Components

- **water-panel / water-card-***: `meniscus` クラスにより、静止時も薄い水縁(`secondary`)をアフォーダンスとして表示する。hoverや `--water-amount` の値に応じて縁の発光強度を上げ、「触れると反応する水面」を演出する。light/medium/strongの3段は情報の重要度に対応させ、強調したいコンテンツほど`strong`(縁が明るく、影が深い)を使う
- **Buttons**: primaryは唯一の暖色(`tertiary`)で塗り、hoverで明度を1段階落とす(`#F59E0B`)。それ以外のアクションは枠線のみとし、「押すべき場所」を色数で示す規律を守る
- **bubble-hover (アイコン/ナビゲーション)**: 静止時は非表示、hover/active時のみ水滴の張力(`inset box-shadow` + 鏡面ハイライト)が浮かび上がる。常時表示しないことで、UIそのものを「発見される驚き」の演出に使う
- **Inputs**: `water-input`。1pxの`secondary`系ボーダー、focus時は縁の不透明度を上げるのみでtertiaryカラーは使わない(唯一の光源を装飾に消費しない)

## Do's and Don'ts

- Do: 暖色(`tertiary` #FBBF24)は画面につき最重要な1アクション・1光源にのみ使う
- Don't: `tertiary`を装飾目的で複数箇所に増やさない — 唯一性が失われた瞬間、「灯り」の意味がなくなる
- Do: 本文の行間は1.6以上を維持し、和文の可読性を優先する
- Don't: `water-*` 系のbackdrop-filterを多重に重ねてパフォーマンスを犠牲にしない（層は`world-far/mid/near`の3層までに抑える）
- Do: `prefers-reduced-motion` 時は視差(`world-layer`)とmeniscusの動的発光を無効化し、静的な状態でも成立するデザインを保つ
- Don't: 深度の暗さとコントラストを引き換えにしない — 本文文字色(`neutral`)は常にAA基準(4.5:1)を満たす
