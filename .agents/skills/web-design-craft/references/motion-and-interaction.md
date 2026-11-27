# モーションとマイクロインタラクション

Web/SaaS UIにアニメーション、トランジション、マイクロインタラクションを追加する際に、遅く・過剰・アクセシブルでないものにせず、速く・生き生きとし・高い作り込みを感じさせたいときに読む。

## 目次
1. [なぜモーションか（そして使わないべきとき）](#1-なぜモーションかそして使わないべきとき)
2. [タイミングとデュレーション](#2-タイミングとデュレーション)
3. [イージングカーブ（cubic-bezierの値つき）](#3-イージングカーブcubic-bezierの値つき)
4. [パフォーマンス: 何をアニメーションしてよいか](#4-パフォーマンス-何をアニメーションしてよいか)
5. [マイクロインタラクションの解剖](#5-マイクロインタラクションの解剖)
6. [パターンクックブック](#6-パターンクックブック)
7. [SaaSでの適用](#7-saasでの適用)
8. [コレオグラフィとオーケストレーション](#8-コレオグラフィとオーケストレーション)
9. [アクセシビリティ: prefers-reduced-motion](#9-アクセシビリティ-prefers-reduced-motion)
10. [ツール選定: 適切なAPIを選ぶ](#10-ツール選定-適切なapiを選ぶ)
11. [デフォルト早見表](#11-デフォルト早見表)
12. [Sources](#sources)

---

## 1. なぜモーションか（そして使わないべきとき）

モーションは仕事を果たすときにのみ、その存在価値を得る。正当な仕事は5つ。

- **フィードバック** — 操作が受け付けられたことを確認させる（ボタン押下、トグルの反転、行の選択、コピー成功）。最も価値の高い用途。即座の受領確認は完璧な最終状態に勝る。
- **オリエンテーション / 連続性** — ものがどこから来てどこへ行ったかを示し、ユーザーのメンタルモデルを保つ（ドロワーは自分が属する端からスライドし、展開した行はそのヘッダーから伸びる）。
- **空間関係** — 階層と親子関係を表現する（モーダルはトリガーから拡大し、サブメニューは親アイテムからスライドして出る）。
- **知覚パフォーマンス** — 実際のレイテンシを橋渡しする。スケルトン、楽観的更新、進捗表示は600msの待ち時間を、壊れているのではなく意図的だと感じさせる（§2 のDohertyしきい値を参照）。
- **喜び（Delight）** — 控えめに。自ら描かれるチェックマーク、初成功時のconfettiの噴出。まれで意味のある瞬間にのみ用いる（「expressive」なモーション）。

**危険性。** パワーユーザーは同じ操作を何千回も繰り返す。一度は喜ばせる500msのドロワーも、永遠に続く500msの税金になる。過剰なモーションはタスク完了を遅くし、認知負荷を増やし、素人くさく映る。デフォルトは **抑制的・高速・目的志向** に。アニメーションが上記5つの仕事のいずれにも寄与しないなら削除する。迷ったら短くするか取り除く。

経験則（IBM Carbonのフレーミング）: ユーザーがタスクに集中している95%のインタラクションには **productive**（速く、控えめで、邪魔にならない）モーションを使い、たまの重要な瞬間にのみ **expressive**（より遅く、より目立つ）モーションを取っておく。

---

## 2. タイミングとデュレーション

人は **100ms** 未満を瞬間と知覚し、**Dohertyしきい値（約400ms）** を超えたものを待ち時間と感じる。400ms未満では脳は「行動モード」にとどまりフローを保つが、それを超えると注意が逸れ、UIがもたついて感じられる。したがって、ほとんどのUIモーションは **150〜300ms** に収め、**400〜500ms** を超えるものはごくわずかにすべきである。

| ティア | 範囲 | 用途 |
|------|-------|------|
| マイクロ / 瞬間 | **100〜150ms** | ホバー、フォーカスリング、小さな色/不透明度の変化、アイコンの入れ替え、ボタン押下 |
| 標準 | **150〜250ms** | ほとんどのUI: ドロップダウン、ツールチップ、トースト、チェックボックス/トグル、小さなリビール、タブ切り替え |
| 中程度 | **250〜350ms** | モーダル、ドロワー、ポップオーバー、アコーディオン、より大きなコンテンツのリビール |
| 大 / ページ | **300〜500ms** | フルスクリーン / ルートのトランジション、大きな共有要素の移動 |
| Expressive（まれ） | **400〜600ms+** | 祝祭的またはオンボーディングの瞬間のみ |

サイズ設定の中心的なヒューリスティクス:

- **小さい / 移動距離が短い要素ほど速く動く。** 24pxのトグル ≈ 100〜150ms、フルドロワー ≈ 250〜300ms。Carbonは知覚上の一貫性のため、デュレーションを距離/サイズに対して非線形にスケールさせることを明示している。
- **出るときは入るときより速く。** ユーザーはすでに閉じることを決めている。素早く道を空ける。退出 ≈ 進入デュレーションの0.5〜0.8倍（例: 進入250ms / 退出150ms）。Materialの「accelerate」カーブはまさにこのために存在する。
- **進入はやや遅く**、目が到着する要素を追い、その起点を理解できるように。
- **1つのリファレンス、2つの実数。** IBM Carbonのproductiveスケールは実戦で磨かれた出発点セット: `fast-01` 70ms、`fast-02` 110ms、`moderate-01` 150ms、`moderate-02` 240ms、`slow-01` 400ms、`slow-02` 700ms。Material 3のデュレーショントークンは `short` 50〜200ms、`medium` 250〜400ms、`long` 450〜600ms、`extra-long` 700〜1000ms となっている。

> 長いアニメーションをクリティカルパスに結びつけないこと。処理が約400msを超える可能性があるなら、即座に受領確認し（楽観的UI / スケルトン）、実作業は非同期に終わらせる。ユーザーが判断するのは実際のレイテンシではなく知覚レイテンシである。

---

## 3. イージングカーブ（cubic-bezierの値つき）

イージングは物理を伝える。**良いUIでは、ほとんど何も linear ではない**（linear はスピナーやマーキーのような連続/ループするモーションにのみ使う）。メンタルモデルは以下。

- **Decelerate / ease-out** — 速いスタート、穏やかなストップ。**進入する**要素と**ほとんどのUI**に使う（即座に反応してから落ち着くため、レスポンシブに感じられる）。
- **Accelerate / ease-in** — 穏やかなスタート、速いエンド。画面から**去る/退出する**要素に使う。
- **Standard（ease-in-out）** — 画面**内で移動/変化する**要素に使う（両端が見える）。例: 行の並べ替え、新しい位置へスライドするアイテム。
- **Sharp** — キビキビ/一時的に感じさせたいものへの、素早く決然としたin-out（呼び戻せるスナックバーなど）。

### カーブライブラリ — コピー&ペースト

```css
/* ---- Material standard set ---- */
--ease-standard:        cubic-bezier(0.2, 0,    0,    1);    /* general in-out */
--ease-decelerate:      cubic-bezier(0,   0,    0.2,  1);    /* ENTER */
--ease-accelerate:      cubic-bezier(0.4, 0,    1,    1);    /* EXIT */
--ease-sharp:           cubic-bezier(0.4, 0,    0.6,  1);    /* temporary/dismissible */

/* ---- Expressive / extra snap ---- */
--ease-out-expo:        cubic-bezier(0.16, 1,   0.3,  1);    /* big, confident decel — great for drawers/modals */
--ease-out-quart:       cubic-bezier(0.25, 1,   0.5,  1);    /* softer than expo */
--ease-out-back:        cubic-bezier(0.34, 1.56, 0.64, 1);   /* slight overshoot — playful pop (use rarely) */
--ease-in-out-circ:     cubic-bezier(0.85, 0,   0.15, 1);    /* dramatic symmetric move */

/* ---- IBM Carbon (productive = fast/subtle, expressive = visible) ---- */
--ease-carbon-standard-prod:  cubic-bezier(0.2, 0,    0.38, 0.9);
--ease-carbon-entrance-prod:  cubic-bezier(0,   0,    0.38, 0.9);
--ease-carbon-exit-prod:      cubic-bezier(0.2, 0,    1,    0.9);
--ease-carbon-standard-expr:  cubic-bezier(0.4, 0.14, 0.3,  1);
--ease-carbon-entrance-expr:  cubic-bezier(0,   0,    0.3,  1);
--ease-carbon-exit-expr:      cubic-bezier(0.4, 0.14, 1,    1);
```

1つだけ覚えるなら実用的なデフォルトはこれ: **進入とほとんどのインタラクションには `ease-out`、退出には `ease-in`。** CSSネイティブのキーワード `ease` は小さなホバー/色の変化には問題ない。空間内を移動するものには上記のカスタムカーブを使う。

### スプリングがデュレーションベースのイージングに勝るとき

スプリングは固定時間ではなく物理（`stiffness`、`damping`、`mass`）で定義されるため、有機的に感じられ、そして決定的に **中断可能** である。既存の速度を新しいターゲットへ引き継ぐ。次の場合にスプリングを使う。

- 要素が **ドラッグ可能 / ジェスチャー駆動** である（シート、スライダー、並べ替え可能なリスト）。運動量が引き継がれるべきである。
- モーションが **途中で中断されうる**（ユーザーが何度もトグルするパネル）。スプリングは滑らかに方向転換するが、tweenは再スタートしてカクついて見える。
- **触感のある、物理的な**感触が欲しい（トグルのつまみ、持ち上がるカード）。

**予測可能性と正確な協調** が必要なときは **デュレーションベースのtween** を使う。フェード、色の変化、タイムラインに振り付けたもの、既知の時刻に終わらなければならないもの（スケルトン、ずらしたリスト）。Framer/Motion は transform プロパティ（`x`、`scale`）にはスプリング、スタイル的なもの（`opacity`、`color`）には tween をデフォルトとする。理にかなった使い分けである。

スプリングの出発点（Motion `type: "spring"`）:
- キビキビしたUI（トグル、ポップオーバー）: `{ stiffness: 400–500, damping: 30–40 }`
- 穏やか/標準: `{ stiffness: 260, damping: 26 }`（よくあるデフォルト）
- 弾む/遊び心: 低い damping（例: `damping: 12–18`）。まれにのみ使う。バウンスはパワーユーザーには遅く映る。
- スプリングの感触を持ちつつおおよその長さを既知にしたいときは、デュレーションベースの形 `{ type: "spring", visualDuration: 0.25, bounce: 0.2 }` を優先する。

---

## 4. パフォーマンス: 何をアニメーションしてよいか

ブラウザのパイプラインは **layout → paint → composite** である。最後のステージのみをアニメーションすれば滑らかな60fps（1フレーム16.7msの予算）が得られ、毎フレーム前段のステージに触れればジャンク（カクつき）が生じる。

**自由にアニメーションしてよい（コンポジタのみ、GPU）:**
- `transform`（`translate`、`scale`、`rotate`）
- `opacity`

保証された安価なものは本質的にこれだけである。視覚的なものはたいていこの2つで表現できる。

**アニメーションを避ける（毎フレーム layout/paint を発生させる）:**
- `width`、`height`、`top`、`left`、`right`、`bottom`、`margin`、`padding` → 代わりに `transform: translate()` と `scale()` を使う。
- `box-shadow`、`background-color`、`border` を繰り返し → 積み重ねた2つのレイヤーをクロスフェードする方が安価。あるいは少数の要素での色トランジションは問題ないと割り切る（paint であり layout ではない）。
- `filter: blur()` — GPUアクセラレートされるが **非常に高コスト**、特にフルビューポートで。小さく、短時間で使う。

**テクニック:**
- 高さの変化は **scaleY transform + transform-origin** でリビールするか、対応環境ではモダンな `interpolate-size: allow-keywords` / `calc-size()` と `height: auto` のトランジションを使うか、FLIPテクニック / Motionのレイアウトアニメーションを使う。
- `will-change: transform`（または `opacity`）は要素を独自のレイヤーへ昇格させる。ただし **アニメーションの直前にのみ適用し、終了後に取り除くこと。** 多数の要素（例: すべてのテーブル行）に `will-change` を残すと、メモリ圧迫、テクスチャの追い出し、無関係なインタラクションでのジャンクを引き起こす。
- DevTools Performance / 「Layer borders」でプロファイルする。アニメーションフレームで紫（layout）と緑（paint）のバーに注意する。

```css
.row {
  transition: transform 150ms var(--ease-standard), background-color 150ms ease;
}
.row:hover { transform: translateX(2px); background-color: var(--surface-hover); }
```

---

## 5. マイクロインタラクションの解剖

マイクロインタラクションは4つの部分からなる（Dan Saffer）: **トリガー → ルール → フィードバック → ループ/モード。** トリガー = 何が始めるか（ホバー、クリック、値の変化）。ルール = 何が起きるか。フィードバック = 目に見える/アニメーションされた反応。ループ/モード = 時間経過 / 繰り返しにおける振る舞い。

すべてのインタラクティブ要素がモーションで表現すべき状態:

- **ホバー** — 控えめ、100〜150ms: わずかな背景シフト、ボーダー、+1〜2pxの持ち上げ（`translateY(-1px)`）、カーソルのアフォーダンス。決して大きくしない。
- **プレス / アクティブ** — 即座、100ms以下: `scale(0.97)` または小さな下方向の translate。触感のある「押し込まれた」感覚。
- **Focus-visible** — リングを即座に表示する（リングの出現をあまりアニメーションしない。Tabで操作するユーザーは速さを求める）。キーボードユーザーはこれに頼っている。
- **無効 / ローディング** — 不透明度を下げる。レイアウトシフトを起こさずにラベルをインラインのスピナーに入れ替える。

代表的なマイクロインタラクション:

- **ボタン → 非同期アクション:** プレスのscale → ラベルがスピナーへフェード（リフローしないよう幅を確保）→ 成功時、スピナーが約800msかけてチェックマークへモーフ → リセット。エラー時は、2〜3サイクルの水平方向の **シェイク**（`translateX` ±4px、合計約300ms）。
- **トグル / スイッチ:** つまみがスプリングで横断（`stiffness: 500, damping: 35`）、トラックの色がクロスフェード。約150〜200ms。
- **チェックボックス:** ボックスが塗りつぶされ、チェックマークの `stroke-dashoffset` が約150msで描かれる。
- **コピー&クリップボード:** アイコンが copy→check に入れ替わり、ラベル「Copied!」がフェードイン、約1.5〜2s後に自動で戻る。純粋なフィードバックであり、レイアウトシフトなし。
- **フォームバリデーション:** キー入力ごとではなく blur で検証する。エラーメッセージは下方向にスライド+フェード（約150ms）してスペースを確保し、無効なフィールドのボーダーは赤へクロスフェード、任意で一度だけシェイク。成功のチェックがフェードイン。
- **入力フォーカス:** ボーダー/リングが約120msでトランジション、フローティングラベルが上へ translate + 縮小 scale。

個々は小さく保つ。作り込みはアプリ全体での **一貫性** にあり、どれか一つが華やかであることにはない。

---

## 6. パターンクックブック

**モーダル / ダイアログ（進入200〜250ms、退出150ms）:** バックドロップ `opacity 0→1`、パネル `opacity 0→1` + `scale(0.96→1)`（または `translateY(8px→0)`）。進入はdecelerate、退出はaccelerate。控えめなscaleがページから現れたことを示唆する。

```css
.modal { transition: opacity 200ms var(--ease-decelerate),
                     transform 200ms var(--ease-decelerate); }
.modal[data-state="open"]   { opacity: 1; transform: scale(1); }
.modal[data-state="closed"] { opacity: 0; transform: scale(0.96); }
```

**ドロワー / サイドシート（進入250〜300ms、退出約180ms）:** ドッキングする端から `translateX(100%→0)`、自信のあるスライドに `--ease-out-expo`、バックドロップは並行してフェードイン。ドラッグ可能なら、フリックで運動量を伴って閉じられるようスプリングを使う。

**トースト / スナックバー:** 端からスライド+フェードイン（200ms、ease-out）、4〜6s後に自動で消える（アクション可能ならより長く）、退出はより速く（150ms）。小さくずらして積み重ね、1つが削除されたら再配置に `transform` をアニメーション（FLIP/レイアウト）。

**リストの追加/削除と並べ替え:** 新規アイテムはフェード+スライドイン、削除されたアイテムはフェード+折りたたみアウト、**兄弟要素は新しい位置へアニメーション**（レイアウトアニメーション / FLIP）して何もテレポートしないようにする。長いリストでは同時アニメーションの数を制限する。

**スタッガー（グループの進入）:** 子要素間で20〜50msの遅延、ease-out、遅く感じ始める前の可視数は最大約6〜8。初回描画時のカード/メニュー項目に最適。データの再取得時にはスキップする（繰り返されると煩わしい）。

**スケルトン vs スピナー:**
- **スケルトン**（最終レイアウトに合わせて明滅するプレースホルダー）は **コンテンツ/ページの読み込み** に。構造を伝え、知覚上の待ちを減らし、到着時のレイアウトシフトなし。SaaSのダッシュボード/テーブルで推奨。
- **スピナー** は **短く、不確定で、その場での** 待ち（ボタン、小さな領域）で約1s未満に。
- **確定的なプログレスバー** はパーセンテージが分かるとき。待ちが約400msを超えうるなら *何らかの* フィードバックを表示し、約1sを超えたらよりリッチな/進捗のアフォーダンスを表示する。

**楽観的UI:** ユーザーの変更をUIに即座に適用し（トグルが反転、アイテムが出現、カウントが増加）、リクエストはバックグラウンドで発行し、失敗時には穏やかな訂正 + トーストで整合/ロールバックする。CRUD中心のSaaSにおける「このアプリは速い」を生む最大のレバー。

**ページ / ルートのトランジション:** 短く（200〜300ms）方向性を持たせる。無関係なページはクロスフェード、連続性があるときは **共有要素** トランジション（ロゴ/サムネイルが次のビューへモーフ）。View Transitions API か Motion のレイアウトアニメーションを使う。すべてのナビゲーションを大作にしないこと。パワーユーザーは絶えず移動する。

**スクロール駆動（控えめに使う）:** reveal-on-scroll やパララックスは **マーケティング/ランディング** ページではプレミアムに感じられうるが、**アプリ**内ではたいていノイズになる。使う場合、JSのスクロールリスナーよりネイティブCSSの `animation-timeline: view()`/`scroll()` を優先し、距離を小さく保ち、常にモーション低減を尊重する（パララックスは前庭系を刺激する最たるトリガー）。

---

## 7. SaaSでの適用

エンタープライズ/業務ツールのユーザーは同じ操作を何千回も繰り返す。ここでのモーションは **装飾ではなくインフラ** である。抑制的、高速（productiveティア）、目的志向。コンシューマー向けマーケティングサイトで使う値より速く。

- **データテーブル:** 行ホバーは120ms以下（背景のみ）。ソート: 長い飛行で再シャッフルしない — 素早いフェードか控えめなレイアウトアニメーション、200ms以下。行の展開: 行から伸ばす、200ms。選択: 即座のチェックボックス + 背景の色付け。一括アクションバーは下から上へスライド、150ms。セルごとのアニメーションは避ける。数千のセル = ジャンク。
- **ドロワー / サイドパネル（詳細/編集）:** 主力。200〜250msのスライド、約150msの退出。即座で予測可能に感じさせ、決して弾ませない。
- **トースト / 通知:** 素早く、端に固定、自動で消える。決してブロックしない。進入/退出は200ms以下に保つ。
- **コマンドパレット（⌘K）:** オープンは約120〜150ms（フェード + 小さな `scale(0.98→1)` または `translateY(-4px→0)`）。ユーザーがタイプするにつれ結果は **即座に** 更新されなければならない — キー入力ごとのリスト変化は決してアニメーションせず、コンテナの開閉のみをアニメーションする。パワーユーザーはここに住んでいる。1msが重要。
- **ページトランジション:** 最大150〜250msのクロスフェード。シェル/ナビは保持し、コンテンツ領域のみをトランジションする。密度の高いアプリでしばしば最良の選択は **トランジションなし** — スケルトンを伴う即座の入れ替え。
- **タブ / セグメンテッドコントロール:** コンテンツをアニメーションするのではなく、アクティブインジケーターのアンダーラインをスライドさせる（`transform`、約180ms、ease-out）。パネルは、もしするならクロスフェード。
- **インライン編集、ドロップダウン、ポップオーバー、ツールチップ:** 120〜180msのフェード/scale。ツールチップはホバー遅延（約300〜500ms）の後に現れるが、進入は速く（約100ms）アニメーションする。
- **サイドバーの折りたたみ/展開:** 200ms。`width`/`transform` は慎重にアニメーションし（transform/grid-template を優先）、ラベルはフェードさせてテキストが潰れないようにする。

SaaSの黄金律: **繰り返される操作を遅くするなら、それは間違い — 短くするか切る。** expressiveな装飾は本物のマイルストーン（オンボーディング完了、初アイテム作成、プランのアップグレード）にのみ取っておく。

---

## 8. コレオグラフィとオーケストレーション

目が導かれるようにモーションを協調させる。攻め立てるのではなく。

- **一度にすべてをアニメーションしない。** 独立したモーションを同時に行うと混沌が生まれる。明確な焦点を確立する。
- 関連する要素を **スタッガー**（20〜50ms間隔）し、グループが閃光ではなくシーケンスとして読めるようにする。
- **フォロースルー / オーバーラップ:** 二次的要素は主要素にわずかに遅れる。主要素が落ち着いてから詳細がフェードインする。Disneyの12原則を借りる — フォロースルー、アンティシペーション、slow in/out — ただし秒ではなく **ミリ秒** で。
- **モーションの階層:** 最も重要な要素が先導し最も大きく動く。補助的な要素はより控えめで、後に続く。
- **共有要素は連続性を保つ** — サムネイルがヘッダー画像になるなら、フェードアウトしてからフェードインするのではなくモーフすべきである。
- **進入と退出をペアとして振り付ける** — 2つの無関係なアニメーションではなく、互いの逆（退出はより速い）に感じられるべきである。

```jsx
// Motion (Framer) staggered list
const list = { visible: { transition: { staggerChildren: 0.04 } } };
const item = {
  hidden:  { opacity: 0, y: 8 },
  visible: { opacity: 1, y: 0,
             transition: { duration: 0.25, ease: [0.16, 1, 0.3, 1] } },
};
<motion.ul variants={list} initial="hidden" animate="visible">
  {rows.map(r => <motion.li key={r.id} variants={item}>{r.label}</motion.li>)}
</motion.ul>
```

---

## 9. アクセシビリティ: prefers-reduced-motion

**譲れない。** 前庭障害、光過敏、片頭痛、ADHDにとって、大きな/パララックス/回転するモーションは本当に有害である — めまい、吐き気、見当識障害。常にOS設定を尊重する。

しかし **低減 ≠ ゼロ。** すべてのトランジションを剥ぎ取らないこと — 唐突なジャンプは *かえって* 混乱を招きうるし、オリエンテーションを助けるモーション（新しいアイテムのためにスロットを開けるリスト）は理解を助ける。正しい手立ては以下。

- **動く/スケールする/パララックスの部分を取り除き**、素早い **フェード** を残す（opacity のトランジションは前庭系の問題を起こさない）。
- 例: モーダルのデフォルト = フェード + scale、低減時 = フェードのみ（*scale* がトリガーであり、フェードは安全）。
- 切る: パララックス、大きなスライド、自動再生のカルーセル、回転/ズーム、大きな共有要素の飛行、confetti。
- 残す: 即座のフィードバック状態、フォーカスリング、色の変化、短いフェード、進捗インジケーター。
- モーション低減が **情報を隠したり**、必要なプロセス/進捗インジケーターを止めたりすることを決して許さない — 静的またはフェードの代替を提供する。

```css
/* Global safety net: collapse durations but keep functionality */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

```css
/* Better: opt-in motion, fade-only fallback */
.modal { transition: opacity 200ms var(--ease-decelerate); }
@media (prefers-reduced-motion: no-preference) {
  .modal { transition: opacity 200ms var(--ease-decelerate),
                       transform 200ms var(--ease-decelerate); }
}
```

```js
// JS / Motion: gate spring/transform animations
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const transition = reduce ? { duration: 0 } : { type: 'spring', stiffness: 400, damping: 35 };
```

Motion（Framer）は `useReducedMotion()` を公開する。transform ベースのアニメーションでは常にこれを尊重する。おまけ: OS設定を変えられないユーザーのために、アプリ内の「モーション低減」トグルを設ける。

---

## 10. ツール選定: 適切なAPIを選ぶ

| ツール | こんなときに使う | 備考 |
|------|-------------------|------|
| **CSS transitions** | 2つの値の間の状態変化（ホバー、開閉、フォーカス）。UIモーションの80%。 | 最も安価、宣言的、GPUフレンドリー。`data-state`/クラスのトグルで駆動する。 |
| **CSS `@keyframes`** | JSの状態なしのループ/多段階（スピナー、シマー、パルス、不確定バー）。 | `prefers-reduced-motion` と組み合わせる。 |
| **Web Animations API（`element.animate()`）** | 命令的な制御（play/pause/reverse/cancel）、動的な値、シーケンス — ライブラリなしで。 | ネイティブ。`.finished` プロミスを持つ `Animation` を返す。JSトリガーの単発エフェクトに好適。 |
| **Motion / Framer Motion（`motion.dev`）** | スプリング、ジェスチャー（drag）、**レイアウト/共有要素** アニメーション、アンマウント時の進入/退出（`AnimatePresence`）、オーケストレーション/スタッガーを必要とするReactアプリ。 | リッチなReact UIの実用的なデフォルト。ハイブリッドエンジンは可能な限り transform/opacity をメインスレッド外でアニメーションする。 |
| **View Transitions API** | 最小限のコードで、共有要素のモーフを含む滑らかな状態/ルートのトランジション。 | 同一ドキュメント（SPA）の `document.startViewTransition()` は **Baseline（Chrome/Edge/Safari 18+/Firefox 144+、2025年後半）**、クロスドキュメント（MPA）は Chrome/Edge のみ。フィーチャーチェックでプログレッシブエンハンスし、`::view-transition*` 疑似要素 + `view-transition-name` でスタイリングする。 |

```js
// View Transitions: animate a DOM update for free (no-op fallback if unsupported)
function update(domMutation) {
  if (!document.startViewTransition) return domMutation();
  document.startViewTransition(domMutation);
}
```

決定のショートカット: **まずCSS transition** → ループには keyframes → 依存なしの命令的制御には WAAPI → Reactのスプリング/ジェスチャー/レイアウト/退出には Motion → サポートが許すなら、ルート/共有要素には View Transitions。

---

## 11. デフォルト早見表

- ホバー/フォーカス/色: **120ms**、`ease` / `--ease-standard`。
- プレス: **80〜100ms**、`scale(0.97)`。
- ドロップダウン/ツールチップ/トーストの進入: **180〜200ms** ease-out、退出: **120〜150ms** ease-in。
- モーダル/ポップオーバー: 進入 **200ms** decelerate（フェード + `scale 0.96→1`）、退出 **150ms** accelerate。
- ドロワー: 進入 **250〜280ms** `--ease-out-expo`（`translateX`）、退出 **180ms**。
- ページ/ルート: **200〜250ms** クロスフェード、連続的なら共有要素。
- スタッガー: 子要素間 **30〜40ms**、上限約8。
- **transform + opacity のみ** をアニメーションする。決して `width/height/top/left` はしない。
- **退出 ≈ 進入の0.6倍。** ほとんどすべてを **400ms未満** に保つ。`prefers-reduced-motion` を出荷する。
- 迷ったら: より短く、より控えめに、あるいはなしで。

---

## Sources

- Material Design 3 — Easing and duration (tokens & specs): https://m3.material.io/styles/motion/easing-and-duration/tokens-specs
- Material Design 2 — Speed (duration & easing): https://m2.material.io/design/motion/speed.html
- Material Design 1 — Duration & easing (curve values): https://m1.material.io/motion/duration-easing.html
- IBM Carbon Design System — Motion overview (productive vs expressive, durations): https://carbondesignsystem.com/elements/motion/overview/
- IBM Carbon Design System — Motion choreography: https://carbondesignsystem.com/elements/motion/choreography/
- IBM Design Language — Motion basics: https://design-language-website.netlify.app/design/language/motion-ui/basics/
- Laws of UX — Doherty Threshold: https://lawsofux.com/doherty-threshold/
- web.dev — Animations and performance (compositor-only properties): https://web.dev/articles/animations-guide
- MDN — CSS will-change: https://developer.mozilla.org/en-US/docs/Web/CSS/will-change
- Smashing Magazine — CSS GPU Animation: Doing It Right: https://www.smashingmagazine.com/2016/12/gpu-animation-doing-it-right/
- Motion (Framer Motion) — React transitions (tween vs spring): https://www.framer.com/motion/transition/
- Maxime Heckel — The physics behind spring animations: https://blog.maximeheckel.com/posts/the-physics-behind-spring-animations/
- MDN — prefers-reduced-motion: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- web.dev — prefers-reduced-motion: https://web.dev/articles/prefers-reduced-motion
- CSS-Tricks — No Motion Isn't Always prefers-reduced-motion: https://css-tricks.com/nuking-motion-with-prefers-reduced-motion/
- W3C WAI — Technique C39 (using prefers-reduced-motion): https://www.w3.org/WAI/WCAG21/Techniques/css/C39
- MDN — View Transition API: https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API
- MDN — Using the View Transition API: https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
- Chrome for Developers — Smooth transitions with the View Transition API: https://developer.chrome.com/docs/web-platform/view-transitions
- MDN — Web Animations API: https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API
