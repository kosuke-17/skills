# 変数レジストリテンプレート

このファイルをプロジェクトにコピーして埋める。レジストリは、あなたの Figma ネイティブなゲームが保持するすべての状態の**唯一の信頼できる情報源**である。Figma variables はプレイセッション中の唯一の永続的なメモリであり（ファイルを閉じると何も残らない）、すべての変数を列挙し、誰が書き込み、誰が読み取り、いつリセットされるかを記す1つの場所が欲しくなる — **一度だけ**オーサリングし、決して食い違ってはならない3つのターゲット（Figma の variable collections、コンテンツ JSON スキーマ、そして（ずっと後で）コードの状態形状）へミラーする。変数がこの表にないなら、ファイルに存在すべきではない。ファイルにあるなら、この表になければならない。例の行を自分のゲーム向けに埋めるか削除し、プロトタイプが必要とするすべてのメモリを表が記述するまで行を追加する。

## 命名規約の注意

- すべての名前は **snake_case**。
- collection がインデックスのように読めるよう、プレフィックスでグループ化する: グローバルなシステム的メーター `meter_*`（または `phil_*` のようなドメイン語）、進行 `current_level`, `level_unlocked_NN`, `level_done_NN`、レベルごとの状態 `levelNN_*`（例: `level01_stage`, `level01_step_done`）、UI 状態 `ui_*`、設定 `setting_*`、計算値／導出値 `calc_*` または `dominant_*`。
- **型は役割に対応する:** Boolean はフラグ／ゲートとして読む。Number はカウンター、メーター、オフセット用。String は選ばれた分岐の識別子と計算されたカテゴリ用。Color はテーマ化可能な fill 用。
- **計算値はオンデマンドで再計算される** — Figma にはリアクティブな数式がないので、各 `calc_*`／`dominant_*` 値が*どこで*更新されるかを記す（セクション C を参照）。古い計算値は最も一般的なサイレントバグである。
- String カテゴリを書き込む多分岐の意思決定はすべて、Set-default の後に続く**互いに排他的な `if` 条件分岐のフラットなスタック**として構築し、決してネストや else-if にしない（`references/emulation-patterns.md` を参照）。

---

## (a) 変数レジストリ

**scope** の凡例: `global` = システム的／ゲーム全体 · `level` = レベルごとの状態 · `ui` = 一時的なインターフェース状態 · `settings` = プレイヤーオプション · `computed` = 導出値、オンデマンドで再計算（コンテンツによって決してオーサリングされない）。

| name | type | scope | default | domain or range | writers（何が Set するか） | readers（何が分岐するか） | reset rule | notes |
|---|---|---|---|---|---|---|---|---|
| `phil_purist` | Number | global | `0` | `0..∞`（int, 整合した選択ごとに +2） | 「restore-to-truth」とタグ付けされた Recolor/Recall/Reweave の選択 | `dominant_philosophy` の再計算のみ | never（ゲーム全体で累積） | 隠しメーター — プレイヤーには決して表示しない。三軸のうちの1つ。選択ごとの差分を選択肢間で同一に保つ（この例では +2 に固定）。 |
| `phil_romantic` | Number | global | `0` | `0..∞`（int） | 「beautify-the-seam」とタグ付けされた選択 | `dominant_philosophy` の再計算のみ | never | 隠しメーター。同点は再計算スタックで処理する。 |
| `phil_pragmatist` | Number | global | `0` | `0..∞`（int） | 「serve-the-living-owner」とタグ付けされた選択 | `dominant_philosophy` の再計算のみ | never | 隠しメーター。3つの書き込みタグを選択ごとに互いに排他的に保つ。 |
| `dominant_philosophy` | String | computed | `"undecided"` | `"purist"` \| `"romantic"` \| `"pragmatist"` \| `"undecided"` | level-exit と finale entry で再計算スタック（フラットな `if` 群） | 微妙なテーマの切り替え、finale のエンディング分岐 | 再計算される、手動で設定しない | 3つの `phil_*` メーターから導出。どこで再計算するかはセクション C を参照。 |
| `current_level` | Number | global | `1` | `1..N` | 「Continue」／level-complete のトランジション | レベルルーター、セッション内のセーブレスな再開 | never（単調増加） | 進行のポインタ。`level_done_NN` フラグと対にする。 |
| `level01_step_done` | Boolean | level | `false` | `true` \| `false` | level 01 のステップを完了させるツールインタラクション | level 01 の「全ステップ完了?」ゲート → 出口をアンロック | level 01 入場時に `false` に設定 | 個別の修復ステップごとに1つのフラグ。`level01_step2_done` などを追加する。 |
| `offset_x` | Number | level | `0` | `-40..40`（ターゲットへの px のずれ） | Realign の方向ナッジ（On Drag / 矢印キー）`± step` | スナップチェック: `offset_x >= -threshold and offset_x <= threshold` | レベル入場時にオーサリングされた開始ずれにリセット | `offset_y` と対。両方が閾値内のとき整合とみなす。 |
| `offset_y` | Number | level | `0` | `-40..40`（px） | Realign の方向ナッジ `± step` | `offset_x` と並んでスナップチェック | レベル入場時にオーサリングされた開始ずれにリセット | ステップサイズと閾値は、プロトタイプのメモにハードコードせずコンテンツ JSON に保つ。 |
| `ui_panel_open` | Boolean | ui | `false` | `true` \| `false` | ツールトレイの開閉タップ | ツールパネルのどのバリアントに Change To するか | レベル入場時と finale で `false` に設定 | 一時的。自由にリセットして安全。 |
| `setting_reduced_motion` | Boolean | settings | `false` | `true` \| `false` | オプションのトグル | Smart Animate と即時 Change To を切り替えるゲート | never（セッション内でレベルをまたいで永続） | 人間的なデフォルト。すべてのアニメーション付きトランジションで尊重する。 |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |

> ヒント: **writers** と **readers** を正直に保つ。変数に reader がないなら、それは死んだ状態 — 削る。writer が多いなら、二重カウントしないよう互いに排他的であることを再確認する（古典的な `phil_*` バグ）。

---

## (b) Figma collections と modes の計画

ファイルパネルが上記のプレフィックスをミラーするよう変数を collection にグループ化し、丸ごと入れ替えたい値のセット（テーマ、難易度、アクセシビリティ）のために **modes** を予約する — ゲームプレイの状態のためではない。

**Collections（埋める）:**

| collection | holds（prefixes） | why it's grouped | uses modes? |
|---|---|---|---|
| `system` | `phil_*`, `current_level`, `dominant_philosophy` | ゲーム全体のメモリ + 進行 | no |
| `level_state` | `levelNN_*`, `offset_x`, `offset_y` | レベルごと、入場時にリセット | no |
| `ui` | `ui_*` | 一時的なインターフェース | no |
| `settings` | `setting_*` | プレイヤーオプション | maybe（下記参照） |
| `theme` | Color fills, accent tokens | `dominant_philosophy` が駆動する適応的テーマ | **yes** |
|  |  |  |  |
|  |  |  |  |

**Modes（埋める） — modes を使う collection の mode ごとに1行:**

| collection | mode name | what changes in this mode | selected by |
|---|---|---|---|
| `theme` | `purist` | よりクールで、より忠実な修復パレット | `dominant_philosophy == "purist"` |
| `theme` | `romantic` | より温かく、継ぎ目を和らげたパレット | `dominant_philosophy == "romantic"` |
| `theme` | `pragmatist` | より素朴で、所有者に奉仕するパレット | `dominant_philosophy == "pragmatist"` |
| `theme` | `neutral` | undecided / デフォルトパレット | それ以外 |
|  |  |  |  |
|  |  |  |  |

> Modes は変数を増やさずに1つの collection が異なる値のセットを公開できるようにし、テーマごとのパレットを*オーサリング*する自然な場所である。実行時に文法的に安全な再着色の方法は、fill をセマンティックな Color 変数にバインドし、計算された String（`dominant_philosophy`）が駆動するフラットスタックからそれらの Color 変数を Set することである。あなたの Figma ビルドがプロトタイプアクションで collection の mode 切り替えもサポートするなら、代わりにそれを使ってもよい — まずスパイクで検証すること（`references/emulation-patterns.md` の Pattern 9 を参照）。

---

## (c) 計算値／導出値 — どこで再計算するか?

Figma にはリアクティブな数式がないので、すべての `calc_*` / `dominant_*` 値は、その入力が変わりえた各瞬間、*かつ*それが読まれる直前に、**明示的に再計算**しなければならない。各導出値、その入力、フラットな再計算パターン、そして再計算アクションが走るすべてのトリガーポイントを列挙する。

| derived value | inputs | recompute pattern（フラットにスタックした `if` 群） | recompute at（triggers） |
|---|---|---|---|
| `dominant_philosophy` | `phil_purist`, `phil_romantic`, `phil_pragmatist` | デフォルト `"undecided"` を Set、続けて3つのメーターを比較する互いに排他的なスタックした `if` 群（最大が勝つ、同点の扱いを明示的に定義する） | 各 level-exit タップ時、finale entry 時 |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

**Illustrative — not final code**（`dominant_philosophy` の再計算スタック、1つのトリガーで上から下へ実行）:

```
Set dominant_philosophy = "undecided"
IF phil_purist > phil_romantic and phil_purist > phil_pragmatist  → Set dominant_philosophy = "purist"
IF phil_romantic > phil_purist and phil_romantic > phil_pragmatist → Set dominant_philosophy = "romantic"
IF phil_pragmatist > phil_purist and phil_pragmatist > phil_romantic → Set dominant_philosophy = "pragmatist"
```

> 各 `IF` は同じトリガーにスタックされた、独立した互いに排他的な条件分岐である — ネストなし、else-if なし。三つ巴の同点はデフォルト `"undecided"` を残し、これが意図した人間的な結果である。一般的なフラットな多分岐のレシピは `references/emulation-patterns.md` を参照。

---

## (d) コード状態形状のミラー

このゲームが後で本物の状態機械（例: XState）へ移植されるとき、変数レジストリは機械の context になる。3つの表現 — Figma variables、コンテンツ JSON、コード状態 — が 1:1 のままになるよう、型付きフィールドのリストをここにミラーする。3つすべてで名前を同一に保つ。構文だけが異なる。

**Illustrative — not final code**（型付きフィールドリスト。上記の表に合わせて埋める／拡張する）:

```
GameState {
  // global / system
  phil_purist:          number   // default 0
  phil_romantic:        number   // default 0
  phil_pragmatist:      number   // default 0
  dominant_philosophy:  "purist" | "romantic" | "pragmatist" | "undecided"  // computed
  current_level:        number   // default 1

  // per-level (namespaced by level id in code; flat levelNN_ in Figma)
  level01_step_done:    boolean  // default false
  offset_x:             number   // default 0
  offset_y:             number   // default 0

  // ui
  ui_panel_open:        boolean  // default false

  // settings
  setting_reduced_motion: boolean  // default false

  // add one typed field per registry row …
}
```

**同期チェックリスト（変数を追加またはリネームしたらチェック）:**

- [ ] レジストリ表 (a) に、writers、readers、reset rule を埋めた行が存在する。
- [ ] 正しい Figma collection (b) に変数を作成し、テーマ化可能なら modes を配線済み。
- [ ] コンテンツ JSON スキーマに、名前と型が一致するフィールドが存在する。
- [ ] このコード状態形状ミラー (d) に、名前と型が一致するフィールドが存在する。
- [ ] 計算値なら、すべての再計算トリガーを列挙した状態でセクション (c) に現れる。

> 1つの名前、3つの住処。変数をリネームするときは、同じコミットで4つすべての場所（Figma, JSON, コードミラー, このレジストリ）でリネームする — 食い違った名前は、こっそりデフォルトを読むまで見えない。
