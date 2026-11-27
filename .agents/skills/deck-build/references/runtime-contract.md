# デッキランタイム契約 — deck-stage.js

このランタイム（`scripts/deck-stage.js`。デッキ HTML と同じ階層にコピーして使う）は、
自己登録型の Web コンポーネント `<deck-stage>` を 1 つ定義します。スクリプトを読み込むこと以外に
セットアップは一切必要ありません。

```html
<deck-stage width="1920" height="1080">
  <section data-label="01 Cover">…</section>
  <section data-label="02 Agenda">…</section>
</deck-stage>
<script src="deck-stage.js"></script>
```

## 固定ステージモデル（最も重要な唯一のルール）

内側のキャンバスは **1920×1080 px の固定ボックス** で、ランタイムが `transform: scale()` によって
ビューポートに合わせて拡大縮小し、レターボックス表示します。各スライドは必ず **このキャンバスに対する
px** で作成してください。スライド内で `vw`/`vh`/`clamp()` を使ってはいけません。ピクセル単位の
ジオメトリはきれいにスケールしますが、ビューポート単位は transform と衝突し、印刷／エクスポートを
壊します。

- スライドは `<deck-stage>` の直下の子要素です（`<section>` を使用）。
- すべてのスライドは `inset:0` で絶対配置され重ね合わされます。アクティブなものだけが表示され、
  残りは非表示（`visibility:hidden`）になりますが、**アンマウントはされません** —— iframe／動画の
  状態が保持されます。
- `html, body { margin:0; overflow:hidden }` を設定し、`body`／`deck-stage` に暗い背景色を
  与えてください。その色がレターボックスの帯の色になります。

## ランタイムが提供するもの（これらを自作しないこと）

- **キーボードナビゲーション**: ←/→、PgUp/PgDn、Space、Home/End、数字キー 1〜9（0 = スライド 10）、
  R = リセット。
- モバイルでの **タップゾーン**（左 3 分の 1 で前へ、右 3 分の 1 で次へ）。
- **画面下中央のオーバーレイ・ピル**（前へ／次へ／カウンター付き）で、自動的に消えます。独自の
  ナビゲーションドット、矢印、カウンターを自作してはいけません —— 作ってよいのはスライドごとの
  ページ番号 *クローム*（下記参照）のみです。
- **印刷 → PDF**: `@media print` が各スライドをデザインサイズのまま 1 ページに配置します。ユーザーの
  ブラウザの「印刷 → PDF として保存」がそのまま動作します。
- **ディープリンク**: URL 内の `#N`（1 始まり）が開始スライドを選択し、`history.replaceState` で
  常に更新されます。

## スライドの属性

- すべての section に `data-label="NN Human Label"` を付与 —— 例: `data-label="04 Findings · Detail"`。
- `data-om-validate="false"` は、そのスライドを自動のオーバーフロー／重なり検証の対象外にします
  （ライブラリ自身のテンプレートは全スライドにこれを設定しています）。

## スピーカーノート

任意です。JSON の **配列**（スライドごとに 1 文字列、同じ順序）を、デッキの後ろに埋め込みます。

```html
<script type="application/json" id="speaker-notes">
["Notes for slide 1…", "Notes for slide 2…"]
</script>
```

## 公開 API／イベント

`el.index`、`el.length`、`el.goTo(i)`、`el.next()`、`el.prev()`、`el.reset()`。
変更のたび（マウント時も含む）にバブリングかつ composed な `slidechange` CustomEvent が発火し、
`detail = {index, previousIndex, total, slide, previousSlide, reason}` を持ちます。

## 作者が描くクロームの規約

ページ番号や上部ラベルは、ランタイムが提供するものではなく **スライドごとに作者が描きます**。

- 下隅: デッキの等幅フォントで小さめのサイズ、低コントラストの色で `NN / TT`。
- 上隅: セクション名を示す、小さく大文字トラッキングを効かせた「キッカー」ラベル。
- クロームの位置・サイズ・色はすべてのスライドで同一に保つこと —— クロームの一貫性こそが、デッキを
  「デザインされている」と感じさせる大きな要因です。

## コンテンツスライドの座標スケルトン(必須・レイアウト非依存)

**実際に起きた失敗**: 各コンテンツスライドの見出しを個別に `position:absolute` で置いた結果、
見出しの `top` が 88px / 96px / 140px、フォントサイズが 44px / 56px / 60px / 68px とスライドごとに
バラつき、本文の開始位置も 160px / 200px とズレた。デッキ自体は各スライド単体では破綻していなかったが、
矢印キーで送るたびに見出しの位置とサイズが揺れ、視線がページ内を毎回探し直す羽目になった —— これは
「デザインされていない」ことが露呈する典型的な失敗パターンであり、クロームの一貫性ルールの延長として
見出しと本文にも同じ厳格さを適用しなければならない。

**ルール**: レイアウトの種類(二分割、リスト、比較、統計タイル等)が変わっても、次の4つの座標は
**すべてのコンテンツスライドで1ピクセルも動かさない**。値そのものは自由に決めてよいが、決めたら
デッキ全体で固定する。

1. **キッカー** — 常に同じ `top`/`left`。
2. **見出し** — 常に同じ `top`/`left`、常に同じ `font-size`/`line-height`(1行に収まる文言を選ぶ)。
3. **本文エリア** — 常に同じ `top` と `bottom`(`height` ではなく両端固定)で1つの箱を定義し、
   個々のレイアウト(グリッド、リスト、比較、タイル行など)はその箱の**内側を埋めるだけ**にする。
   レイアウトごとに箱の外に飛び出す独自の `top` オフセットを書かない。
4. **ページ番号 / フッターのステータス行** — 常に同じ `bottom`。

実装は、共通の `.content-slide` 骨格クラスを1つ作り、見出しと本文エリアの座標をそこに集約する:

```css
.content-slide .heading {
  position: absolute;
  top: 140px; left: var(--pad); right: var(--pad);
  font-family: var(--f-display); font-weight: 700;
  font-size: 56px; line-height: 1.15;
}
.content-slide .body-area {
  position: absolute;
  top: 272px; left: var(--pad); right: var(--pad); bottom: 132px;
}
```

各レイアウト固有の CSS(`.s-compare .grid` など)は `.body-area` の**内部**で `height: 100%` を
基準に組み立て、独自の `top`/`position: absolute` でスライド全体に対して再配置しないこと。見出しの
文言は、この固定サイズで1行に収まるよう短く選ぶ(2行になりそうなら文言を削るか、句読点で区切る)。

# CJK フォントの読み込み（日本語／中国語デッキ）

実際に起きた本番障害の例: あるエージェントが npm パッケージ `cn-fontsource-zcool-xiaowei`（存在しない）
をでっち上げ、CDN が 404 を返し、ブラウザは黙ってシステムの serif にフォールバックしました —— デッキは
一見それらしく *見えた* ものの、ディスプレイフォントは実際には読み込まれていませんでした。そのため、
以下を厳格なルールとします。

1. **`cn-fontsource-<name>-regular` のパスをでっち上げないこと。** cn-fontsource 上にあるのは、下に
   明示的に列挙したフォントだけです。
2. **1 デッキ = 1 つの Google Fonts URL。** Google がホストするすべてのファミリー（Latin ＋ CJK）を
   単一の `css2?family=…&display=swap` リンクにまとめてください。複数の CDN に分割しないこと。
3. **プロキシ CDN を使わないこと**（例: `chinese-fonts-cdn.deno.dev`）。

| Font | Correct CDN |
|---|---|
| Noto Sans JP / Noto Serif JP / Noto Sans SC / Noto Serif SC | Google Fonts |
| ZCOOL XiaoWei, ZCOOL KuaiLe | Google Fonts |
| Ma Shan Zheng, Liu Jian Mao Cao, Long Cang, Zhi Mang Xing | Google Fonts |
| LXGW WenKai TC | Google Fonts |
| M PLUS 1p / M PLUS Rounded 1c / Zen Kaku Gothic New / Zen Old Mincho / Shippori Mincho / Kaisei Tokumin / BIZ UDPGothic / Klee One / Yomogi / Zen Maru Gothic | Google Fonts |
| Smiley Sans Oblique (得意黑) | `https://cdn.jsdelivr.net/npm/cn-fontsource-smiley-sans-oblique-regular/font.css` |
| Yozai (悠哉字体) | `https://cdn.jsdelivr.net/npm/cn-fontsource-yozai-regular/font.css` |

例（Latin ディスプレイ ＋ 本文 ＋ 等幅 ＋ 日本語 serif／sans を 1 つのリンクに）:

```html
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&family=Noto+Serif+JP:wght@400;500;700;900&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
```

## Latin ＋ CJK 混在時のフォントスタック

- **戦略 A（デフォルト）:** 1 つの CJK ファミリーがすべてを担う —— `font-family:'Noto Sans JP',
  sans-serif`。その Latin グリフが、埋め込まれた英語を問題なく処理します。
- **戦略 B（エディトリアル）:** アイデンティティとなる Latin フェイスを先に、CJK をフォールバックとして
  後に置く —— `font-family:'Cormorant Garamond','Noto Serif JP',Georgia,serif`。Latin フェイスそのものが
  デッキの個性である場合にのみ使用してください。混在行でのベースラインのぶれに注意。

## CJK 全般の調整

- 行の高さ: Latin の指定より +15〜25%。本文 1.75〜1.85、ディスプレイ 1.15〜1.25。
- 字間: CJK テキストでは **0**（負のトラッキングは無効化する。大文字トラッキングのラベルは Latin
  のみに留めるか、トラッキングを外す）。
- CJK に `text-transform: uppercase` を使わないこと。全角の約物を用い、ディスプレイ見出しの末尾に
  句点を打たないこと。
- Pangu スペーシング: CJK と Latin／数字の間に半角スペースを入れる —— `使用Claude` ではなく
  `使用 Claude`。
- 1 つの文の中でフォントを混在させないこと。

## CJK ディスプレイ見出しの改行（確認済みの失敗パターン）

ブラウザは CJK の行を任意の文字位置で改行するため、「活用パターン」のような巨大な見出しは平然と
「活用パタ / ーン」のように折り返し —— 孤立した断片となって、たちまち「デザインされていない」印象を
与えます。ディスプレイサイズのすべての CJK 見出し（カバータイトル、セクション見出し、ステートメント
スライド）については、次のようにします。

1. 改行位置は自分で決め、明示的な `<br>` を使って文節境界で区切ります —— 例:
   「AI コーディングエージェントの<br>活用パターン」。ポスターのように、各行を 1 つの構成単位として
   扱ってください。
2. 安全網として、ディスプレイ／見出しのスタイルに `word-break: auto-phrase` を追加します（Chrome 119+
   は BudouX による文節ベースの折り返しを行い、それ以外では無害に無視されます）—— ただし、最大級の
   文字については、これだけに頼らないこと。
3. 約 80px を超えるサイズでは、改行位置を運任せにしないこと。作成後、すべての見出しを読み返し、行末や
   行頭に孤立した 1〜2 文字、先頭の長音「ー」、小さいかなが来ていないか確認してください。
