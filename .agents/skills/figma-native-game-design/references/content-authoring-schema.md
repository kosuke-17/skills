# コンテンツオーサリングスキーマ

エンジンは小さく固定的である。一方でゲームが息づき成長するのは*コンテンツ*の側だ。このリファレンスでは、両者を分離することで、ライターやデザイナーが条件分岐アクションを一切触らずにレベルやケースを追加できるようにし、しかも同じオーサリングデータがFigmaのビルドと最終的なコードエンジンの両方を駆動できるようにする方法を示す。ここで扱うすべては*設計*である。型付きのフィールド仕様と、データの形状を記述する疑似JSONであって、実行可能なコードではない。

## 目次

- [1. なぜコンテンツとロジックを分離するのか](#1-なぜコンテンツとロジックを分離するのか)
- [2. スキーマの全体像](#2-スキーマの全体像)
- [3. Case オブジェクト — 型付きフィールド仕様](#3-case-オブジェクト--型付きフィールド仕様)
- [4. Tasks — 修復可能な損傷](#4-tasks--修復可能な損傷)
- [5. Judgment ポイント — 隠しメーターの選択](#5-judgment-ポイント--隠しメーターの選択)
- [6. Resolution バリアント — フラットな結末分岐](#6-resolution-バリアント--フラットな結末分岐)
- [7. バリデーションルール](#7-バリデーションルール)
- [8. Figma → JSON → Engine パイプライン](#8-figma--json--engine-パイプライン)
- [9. ローカライゼーションフック](#9-ローカライゼーションフック)
- [10. 完全なワークト例 — THE RESTORER チュートリアルケース](#10-完全なワークト例--the-restorer-チュートリアルケース)
- [11. オーサリングチェックリスト](#11-オーサリングチェックリスト)

---

## 1. なぜコンテンツとロジックを分離するのか

Figmaのプロトタイプエンジン — 記憶のための変数、ロジックのためのif/else条件分岐アクションのスタック、ビューのためのコンポーネントバリアント — は*汎用の機械*である。それは「vestige（痕跡）」が何であるかも、純粋主義者が何を信じているかも知らない。その知識こそがコンテンツだ。それを配線に焼き付けるのではなく、独立した型付きデータファイルに保つことで、具体的に3つのものが得られる。

- **オーサリング速度。** ライターが新しく修復すべき形見を追加するには、Case オブジェクトを1つリストに追記するだけでよい。プロトタイプタブを開くことも、フラットな条件分岐スタックを再導出することも、支配的な哲学の計算を壊すリスクを負うこともない。エンジンは一度だけオーサリングされ、コンテンツは永遠にオーサリングされ続ける。これが、4つのケースを出荷するゲームと40のケースを出荷するゲームの違いである。
- **ローカライゼーション。** プレイヤーに見えるすべての文字列が、Figmaのレイヤーに直接打ち込まれたリテラルではなく、コンテンツファイルへの*参照*であるとき、ゲームの翻訳は1つの列を複製する作業であって、何百ものフレームを開き直す作業ではなくなる。第9節では最も難しい部分 — 意図的に曖昧にされた選択肢の翻訳 — を扱う。
- **テスト容易性。** データは、誰かが何かをビルドする前に、ルール（第7節）によって検証できる。不正なケース — 正解値のないタスク、メーターのデルタがない選択肢、一部のメーター状態に結末が割り当てられないResolution分岐 — は、プレイテストの途中で行き止まりを発見することによってではなく、ファイルを読むことによって捕捉される。ロジックはクリックしないとテストできないが、データはlintできる。

これを実らせる規律は次のとおりだ。**変数レジストリが唯一の真実の源であり、一度だけオーサリングされて3方向にミラーリングされる** — Figma variablesとして、このコンテンツスキーマのキーとして、そして後にはコードエンジンの状態の形として。この3つが一致するとき、オーサリングされたケースは構成上ビルド可能であり、構成上ポータブルである。

---

## 2. スキーマの全体像

ゲームはCaseの順序付きリストである。Caseはメタデータに加えて3つのオーサリング済み配列を持つ。

```
Game
└── cases: Case[]                         (ordered; unlock gates control availability)
     ├── (metadata: id, title, tools, content_note, length, unlock)
     ├── tasks: Task[]                    the mechanical repairs (Realign/Reweave/Recolor/Recall)
     ├── judgments: Judgment[]            the meaning-laden choices that feed hidden meters
     └── resolutions: Resolution[]        the flat, exhaustive outcome branch
```

このメンタルモデルはエンジンにきれいに対応する。**tasks** はカウンターをSetし Change-To でバリアントを切り替えるツール操作になる。**judgments** は隠し `phil_*` メーターをSetする多肢選択ボタンになる。**resolutions** は `dominant_philosophy` を読んでエンディングを選ぶ、オンデマンドのフラットなif条件分岐スタックになる。スキーマ内のどこにも、Figmaに欠けている能力を要求するものはない — ランダム性なし、実行時の配列なし、ネストした条件なし。ケースがバリデーションを通れば、それはビルドできる。

---

## 3. Case オブジェクト — 型付きフィールド仕様

型は設計上のアノテーションとして書かれている。`string`、`number`、`bool`、`enum(...)`、`T` のリストを表す `T[]`、参照を表す `ref(...)`、オプショナルを表す `?` サフィックス。**これはスキーマであってコードではない。**

```
Case {
  id            : string            // stable slug, snake_case, globally unique e.g. "case_letter_01"
  title         : string_ref        // reference into strings table (see §9), not a raw literal
  tools_used    : enum(realign | reweave | recolor | recall)[]   // which tools this case exercises
  content_note  : string            // author-facing only; content warning / tone note; never shown in-game
  length        : enum(short | medium | long)      // rough play length, for pacing the level map
  unlock        : UnlockCondition   // when this case becomes playable
  tasks         : Task[]            // §4  — ordered; the mechanical repairs
  judgments     : Judgment[]        // §5  — the hidden-meter choice points
  resolutions   : Resolution[]      // §6  — flat exhaustive outcome branch
}

UnlockCondition {
  // Expressed as an engine-evaluable boolean, using ONLY the registry variables and
  // the operators Figma supports: == != > < >= <= and the keywords and / or.
  // No functions, no arrays. Examples below are illustrative — not final code.
  expr          : string            // e.g. "level_done_01 == true"
                                    // e.g. "current_level >= 2 and level_done_01 == true"
}
```

設計上の注意:

- `id` は下流のすべてに対する結合キーである — Figmaのフレーム名、JSONオブジェクト、そしてコード側のケースレコードはすべてこれをキーにする。一度選んだら二度とリネームしないこと。
- `title` およびプレイヤーに見える他のすべてのフィールドは **`string_ref`** であり、strings テーブルへの間接参照である。作者は実際の文章を strings テーブルに書き、ケースはそのキーを保持する。これが第9節を安価にしている。
- `content_note` は唯一の自由記述の作者向けフィールドである。翻訳者やテスター向けのトーンとコンテンツ警告のガイダンスを載せており、ローカライズも表示もされないため、意図的に `string_ref` ではない。
- `unlock.expr` はレジストリ変数上の単一のブール式である。フラットに保つこと。Figmaの条件分岐はネストできないため、アンロック判定自体はレベルマップのロードトリガー上の1つのスタックされた `IF` で、`level_unlocked_NN = true` をSetする。ゲートをデータとしてオーサリングすれば、エンジンはFigmaでもコードでも同一に評価する。

---

## 4. Tasks — 修復可能な損傷

Taskは、プレイヤーが1つのツールで直す1つの壊れたグラフィックデザインプロパティである。その形状は4つのツールすべてにわたって意図的に統一されており、バリデータもビルダーもあらゆるタスクを同じように扱える。

```
Task {
  task_id           : string            // unique within case, snake_case e.g. "t_realign_seal"
  type              : enum(realign | reweave | recolor | recall)
  target_layer_ref  : ref(layer)        // stable name of the Figma layer this task repairs
  prompt            : string_ref        // short instruction / damage description shown to player
  hint              : string_ref?       // optional escalating hint (no-fail design: always available)

  // Exactly ONE of the following correctness shapes is present, chosen by `type`:
  correct_value     : Correctness       // what counts as "repaired"
}

Correctness = one of:

  // realign: nudge offset toward a target, snap within a threshold
  RealignTarget {
    target_offset_x : number            // desired final offset
    target_offset_y : number
    snap_threshold  : number            // within this distance counts as aligned
  }

  // reweave: cycle a component state_index to the correct variant
  ReweaveTarget {
    state_count     : number            // how many variants exist (cycle wraps at this)
    correct_index   : number            // the "true" state that reads as repaired
  }

  // recall: multiple-choice text restoration
  RecallTarget {
    choices         : { choice_id: number, label: string_ref }[]   // 2–4 options
    correct_choice  : number            // the choice_id that restores the true text
  }

  // recolor: usually expressive, no single right answer
  RecolorTarget {
    no_single_answer : true             // explicit; recolor rarely has one correct value
    palette_ref      : ref(palette)?    // optional constrained swatch set
    // If a case DOES demand an exact hue, use the alternative below instead:
    // correct_color  : color, tolerance : number
  }
```

なぜこれらの形状で、他ではないのか:

- **Realign はドロップゾーンではなく、オフセットと閾値を使う。** FigmaのOn Dragトリガーが与えるのは方向または連続値であって、ターゲット領域に対するヒットテストではない。だから「整列した」は数値的に定義される — オフセットがターゲットの `snap_threshold` 以内に着地すること — であり、エンジンは `offset_x`/`offset_y` を比較するフラットな `IF` でこれをチェックする。スキーマは、ドロップゾーンが存在するふりをする代わりに、制約を尊重して*許容誤差*を符号化する。
- **Reweave はバリアント画像ではなく `state_count` と `correct_index` を保存する。** プレイヤーはクリックして `state_index` を +1 進めてラップさせ（`state_index = (state_index + 1)` の後 `IF state_index >= state_count → set 0`）、バリアントは Change-To で表示される。コンテンツは、状態がいくつあるか、どれが正しいかを知っていればよい。
- **Recall は設計上ドラッグ&ドロップではなく多肢選択である** — まさにFigmaにドロップゾーン検出がないからである。選ばれた `choice_id` がNumberをSetし、Change-Toが対応するテキストバリアントを選ぶ。`correct_choice` は真の読みを指名する。
- **Recolor は規範として `no_single_answer: true` を宣言する。** 退色は表現的に修復される。スウォッチが fill にバインドされたColor variableをSetし、たいてい採点すべきものは何もない。「単一の正解がない」を（省略ではなく）*明示的で必須の*値にすることが、「作者が答えを忘れた」と「作者が答えなしを意図している」をバリデータが区別できるようにする — 第7節を参照。

---

## 5. Judgment ポイント — 隠しメーターの選択

Judgmentはゲームの魂である。正解のない選択で、3つの隠し哲学メーターを静かに動かす。各選択肢はメーターのデルタをデータとして携える。

```
Judgment {
  judgment_id  : string          // unique within case e.g. "j_whose_letter"
  prompt       : string_ref      // the question posed to the player
  choices      : Choice[]        // 2–4; each an expressive stance, none "correct"
}

Choice {
  choice_id    : number          // stable within judgment, used by the engine to record the pick
  label        : string_ref      // the option text the player reads
  deltas       : MeterDeltas     // hidden effect — never surfaced to the player
}

MeterDeltas {
  phil_purist      : number      // toward restore-to-truth
  phil_romantic    : number      // toward beautify-the-seam
  phil_pragmatist  : number      // toward serve-the-living-owner
  // Any axis may be 0. Deltas are typically small (+1 / +2) so meaning accrues gradually.
}
```

3つの軸はTHE RESTORERの固定された隠し状態であり、名前は決して変わらない。`phil_purist`、`phil_romantic`、`phil_pragmatist`。これらは**決してプレイヤーに表示されない** — バーもなく、数値もなく、ラベルもない。選択肢は単に人間的な決断として読まれる。その帰結は不可視で累積的である。

オーサリングのガイダンス:

- 可能なときは、各選択肢に*複数の*軸のデルタを与えること。「+2 purist、0、0」の選択肢はレバーだが、「+1 purist、0、+1 pragmatist」の選択肢はキャラクターである。重なりこそが、最終的な優勢が集計されたものではなく獲得されたものだと感じさせる。
- 単一のケースがメーターを支配しないよう、大きさを小さく、ゲーム全体で一貫させること。フィナーレは1つの大声ではなく、選択の*パターン*を反映すべきである。
- すべての選択肢は**必ず** `deltas` オブジェクトを持たねばならない。一部またはすべての軸が0であってもだ — 全ゼロのデルタは、「この選択肢はフレーバーであって哲学ではない」という妥当で明示的な表明である。バリデータはこのフィールドの存在を要求するので、「デルタなし」が「作者が忘れた」を意味することは決してありえない。

---

## 6. Resolution バリアント — フラットな結末分岐

ケースの終わり（およびフィナーレ）で、ゲームは隠しメーターを読んで結末を表示する。これはスキーマの最も重要な構造的制約である。**resolutions はフラットで、網羅的で、相互排他的なリストである** — エンジンがそれをビルドしなければならない方法、すなわちネストせず、else-ifでもない `IF` 条件分岐のスタックを、正確にミラーリングする。

```
Resolution {
  when     : string        // engine-evaluable boolean over registry vars ONLY
                           // operators allowed: == != > < >= <= and / or
  outcome  : Outcome
}

Outcome {
  text          : string_ref            // the resolution prose shown to the player
  set_state     : { var: string, value: literal }[]?   // optional flags to Set (e.g. level_done_NN = true)
  change_to     : ref(variant)[]?       // optional final variant swaps for the vestige
}
```

エンジンは、フラットなスタックを使って優勢をオンデマンドでString `dominant_philosophy` に導出する — *これは避けるべき最も一般的な間違いなので、スキーマはフラットな形状を強制する*:

> **例示 — 最終コードではない。** 計算してから分岐、すべてフラット、ネストなし:
>
> ```
> On finale-load, stacked in order:
>   Set dominant_philosophy = "undecided"                              (default first)
>   IF phil_purist > phil_romantic and phil_purist > phil_pragmatist   → Set dominant_philosophy = "purist"
>   IF phil_romantic > phil_purist and phil_romantic > phil_pragmatist → Set dominant_philosophy = "romantic"
>   IF phil_pragmatist > phil_purist and phil_pragmatist > phil_romantic → Set dominant_philosophy = "pragmatist"
> ```
>
> そして resolutions は導出された文字列を読む。これもまたフラットに:
>
> ```
>   IF dominant_philosophy == "purist"     → show outcome A
>   IF dominant_philosophy == "romantic"   → show outcome B
>   IF dominant_philosophy == "pragmatist" → show outcome C
>   IF dominant_philosophy == "undecided"  → show outcome D
> ```

「undecided」のデフォルトに注目してほしい。厳密な `>` 比較は同点になりうるため、フラットなスタックには同点を捕捉する分岐を含めなければならない。これが、第7節がresolutionsを*完全*であること — 到達可能なすべてのメーター状態がちょうど1つの結末に着地すること — を要求する理由である。Resolutionリストをデータとしてオーサリングすることで、スタックが配線される前にバリデータが完全性を証明できる。

---

## 7. バリデーションルール

これらのルールは、いかなるビルドの前にも、コンテンツファイルを読むだけでチェックできる。すべてのケースが通らなければならないlintパスとして扱うこと。

| # | ルール | 理由 |
|---|------|-----|
| V1 | **すべてのタスクが `target_layer_ref` を持つ。** | ターゲットのない修復はビルド不可能である。ツールにバインドする対象がない。 |
| V2 | **すべてのタスクがちょうど1つの正誤形状を持ち**、それが `type` と一致する。recolor以外のタスクは具体的な正解値/インデックス/選択肢または明示的な範囲を持つ。`recolor` タスクは `no_single_answer: true` *または*明示的な `correct_color` + `tolerance` を持つ。 | 「意図的なオープンエンド」を「作者が答えを忘れた」から区別する。ここでの曖昧さは最も一般的なオーサリングのバグである。 |
| V3 | **すべてのjudgment選択肢が `deltas` オブジェクトを持ち**、3つの `phil_*` 軸すべてが存在する（ゼロは許容）。 | 隠しメーターが常に決定論的に動くことを保証する。欠けたデルタが暗黙にゼロになることは決してない。 |
| V4 | **resolutions は完全かつ相互排他的である。** すべての `when` 条件の和が、到達可能なすべてのメーター状態（同点 → `undecided` を含む）をカバーし、2つが重ならない。 | 行き止まりと二重発火を防ぐ。フラットなスタックがデフォルト分岐を必要とすることをミラーリングする。 |
| V5 | **参照整合性。** すべての `target_layer_ref`、`ref(variant)`、`ref(palette)`、`string_ref` が、実在する一意名のFigmaレイヤー / バリアント / パレット / strings テーブルキーに解決する。 | 宙ぶらりんの参照はビルドを静かに壊す。データとして捕捉すること。 |
| V6 | **決定論性。** いかなるフィールドも、ランダム性、システム時刻、または経過した実時間に依存してはならない。擬似的な多様性はすべて明示的に（例: カウンター + 剰余分岐）オーサリングされねばならず、存在しない `random()` に要求してはならない。 | Figmaには `random()` も時計もない。それらを前提とするコンテンツはビルドできない。 |
| V7 | **レジストリ適合性。** `unlock.expr`、`Resolution.when`、`set_state` で名指しされるすべての変数が、一致する型で単一の変数レジストリに存在する。 | Figma variables、コンテンツキー、コードの状態を歩調をそろえて保つ。 |
| V8 | **一意なid。** `case.id` はグローバルに一意である。`task_id`、`judgment_id`、`choice_id` は親の内部で一意である。 | idは3つのミラーにまたがる結合キーである。衝突はマッピングを破壊する。 |

V1〜V8を通過するケースは構成上ビルド可能である。その中のどれもFigmaに欠けている能力を要求せず、すべての参照に居場所がある。

---

## 8. Figma → JSON → Engine パイプライン

コンテンツ、Figma、そして将来のコードエンジンは、1つの源の3つの射影である。パイプラインは両方向でそれらを整合させ続ける。

```
        authors here                    single source of truth                     ports 1:1 to
   ┌───────────────────┐          ┌──────────────────────────────┐          ┌────────────────────┐
   │  CONTENT (JSON)   │          │   VARIABLE REGISTRY           │          │  CODE ENGINE       │
   │  cases[] per §3–6 │◄────────►│   (authored once, mirrored)   │◄────────►│  state shape +     │
   │  strings table    │          │   phil_*, current_level,      │          │  reducer / FSM     │
   └─────────┬─────────┘          │   level_done_NN, offset_x, ...│          └─────────┬──────────┘
             │                    └──────────────┬───────────────┘                    │
             │  builder reads case, lays out     │  design tokens / variables         │  same case JSON
             ▼  layers + wires conditionals      ▼  export (Tokens Studio)            ▼  feeds the engine
   ┌───────────────────────────────────────────────────────────────────────────────────────────┐
   │  FIGMA FILE  — the living design source: layers named by target_layer_ref, variants per     │
   │  reweave/recall state, Color variables per recolor, flat conditional stacks per resolution   │
   └───────────────────────────────────────────────────────────────────────────────────────────┘
```

オーサリングされたCaseがフィールドごとにどうマップされるか:

| コンテンツフィールド | Figmaアーティファクト | コードエンジンのアーティファクト |
|---|---|---|
| `case.id` | フレーム名 / プロトタイプセクション | ケースレコードキー |
| `task.target_layer_ref` | ツール操作にバインドされた名前付きレイヤー | ケースのタスクリスト内のフィールド |
| `realign` 正誤 | `offset_x`/`offset_y` Number variables + 閾値でのスナップ `IF` | ドラッグデルタに対するreducerのクランプ/スナップ |
| `reweave` 正誤 | `state_index` Number + コンポーネントバリアント + ラップ `IF` | 剰余による状態遷移 |
| `recall` 正誤 | 選択 Number + Change-To によるテキストバリアント | 選択肢分岐 |
| `recolor` 正誤 | fill にバインドされた Color variable | color フィールド、採点なし |
| `judgment.choices[].deltas` | `phil_purist/_romantic/_pragmatist` へのSetアクション | reducerのインクリメント |
| `resolutions[]` | `dominant_philosophy` を読むフラットな `IF` スタック | 導出された優勢に対するswitch |
| `unlock.expr` | レベルマップロード時のフラットな `IF` → `level_unlocked_NN` をSet | ケース遷移に対するガード |

**デザイントークンは逆方向に流れ、Figmaを生きた源として保つ。** 色、タイポグラフィ、間隔、そしてRecolorが編集するテーマ可能なfillは、**Figma variables** として存在し、collectionsに整理され、適応的なテーミングのために **variable modes** を通じて公開される（例: メーターがromanticに漂うにつれた暖色モード）。それらをTokens Studio（またはFigma variablesのREST export）でエクスポートすることで、コンテンツJSONとコードエンジンが、Figmaがレンダリングするのと*同じ*トークン値を消費する。経験則: **構造と文章はコンテンツファイルでオーサリングし、視覚トークンはFigmaでオーサリングして下流にエクスポートする。** どちらの側も相手を手作業でコピーしない。

先を見据えて: よりリッチな式トークンが2025〜2026年の境界あたりでロールアウトされつつあり、一部の式制限を緩和するかもしれない。それは後でフラットなスタックを簡素化する機会として扱い、決して依存対象としては扱わないこと — それらを前提とするケースをコミットする前に、現在のFigmaの能力を再検証すること。

---

## 9. ローカライゼーションフック

スキーマ内のプレイヤーに見えるすべてのフィールドは `string_ref` であり、決してリテラルではない。実際の文章は、参照でキー付けされた1つの外部化された strings テーブルに存在する。

```
StringsTable {
  locale        : enum(en | ja | ...)      // one table per locale, same keys throughout
  entries       : { key: string, text: string }[]
}

// A string_ref anywhere in a Case is just a key into this table.
// Example entries (illustrative — not final code):
//   "case_letter_01.title"            -> "A Letter, Half-Erased"
//   "case_letter_01.j_whose.prompt"   -> "Whose hand should this letter keep?"
```

これを単なる文字列抽出以上のものにする2点:

- **Figmaは、テキストレイヤーをString variablesにバインドすることで一貫性を保つ。** 値が実行時に選ばれる箇所（例: 復元されたRecallテキスト）ではそうし、静的なものすべてについては*オーサリング済み*の文章をテーブルに保つ。ロケールの切り替えはテーブルの切り替えである。レイアウトは動かない。
- **難しいのは、意図的に曖昧で意味を帯びた選択肢を翻訳することだ。** THE RESTORERのjudgmentは、どの選択肢も「正解」ではなく、それぞれが隠しメーターを微妙に動かすよう設計されている。直訳は、うっかり1つの選択肢を明らかに正しく聞こえさせ、デルタが依存する道徳的緊張を崩壊させてしまうことがある。だから strings テーブルは、各曖昧な `string_ref` を作者向けの `content_note` と、理想的には短い**翻訳者ノート** — *その選択肢がどんなスタンスを保たねばならないか*を記録したもの（例: 「この読みは元のテキストよりも生きている持ち主を優先する — 義務的ではなく、優しく保つこと」） — とペアにする。翻訳者は言葉だけでなく、*スタンスと曖昧さ*をローカライズする。`deltas` が意図の真実の源であり、ノートはそれらの数値がどんな感情から来るべきかを翻訳者に伝える。

---

## 10. 完全なワークト例 — THE RESTORER チュートリアルケース

データとして符号化されたチュートリアルケース。これはコンテンツ（ここではデータが許される）であって、実行可能なコードではない。4つのツールすべて（それぞれ1つの正誤形状）、1つのjudgment、そして隠しメーター上のフラットな4分岐resolutionを行使する — `references/mechanics-and-narrative-patterns.md` §4.1 で設計された4ツールの初回vestigeチュートリアルに一致する。

```jsonc
// case: the apprentice's first vestige — a water-damaged letter
{
  "id": "case_tutorial_letter",
  "title": "case_tutorial_letter.title",              // -> "A Letter, Half-Erased"
  "tools_used": ["realign", "reweave", "recolor", "recall"],
  "content_note": "Gentle onboarding. Grief is implied, never stated. No fail states.",
  "length": "short",
  "unlock": { "expr": "true" },                        // first case, always available

  "tasks": [
    {
      "task_id": "t_realign_stamp",
      "type": "realign",
      "target_layer_ref": "letter/stamp",
      "prompt": "case_tutorial_letter.t_realign_stamp.prompt",   // "The stamp has slid. Ease it home."
      "hint": "case_tutorial_letter.t_realign_stamp.hint",
      "correct_value": {
        "target_offset_x": 0,
        "target_offset_y": 0,
        "snap_threshold": 6
      }
    },
    {
      "task_id": "t_reweave_seal",
      "type": "reweave",
      "target_layer_ref": "letter/wax_seal",
      "prompt": "case_tutorial_letter.t_reweave_seal.prompt",    // "Rebuild the broken seal."
      "hint": "case_tutorial_letter.t_reweave_seal.hint",
      "correct_value": {
        "state_count": 3,                              // cracked -> chipped -> whole
        "correct_index": 2                             // "whole" reads as repaired
      }
    },
    {
      "task_id": "t_recolor_ribbon",
      "type": "recolor",
      "target_layer_ref": "letter/ribbon",
      "prompt": "case_tutorial_letter.t_recolor_ribbon.prompt",   // "The ribbon's colour has faded. Give it a hue again."
      "hint": "case_tutorial_letter.t_recolor_ribbon.hint",
      "correct_value": {
        "no_single_answer": true,                      // recolor is expressive; nothing to grade
        "palette_ref": "palette/ribbon_tones"          // optional constrained swatch set
      }
    },
    {
      "task_id": "t_recall_closing",
      "type": "recall",
      "target_layer_ref": "letter/closing_line",
      "prompt": "case_tutorial_letter.t_recall_closing.prompt",  // "The final line is smudged. What did it say?"
      "hint": "case_tutorial_letter.t_recall_closing.hint",
      "correct_value": {
        "choices": [
          { "choice_id": 1, "label": "case_tutorial_letter.recall.c1" },  // "Yours, always."
          { "choice_id": 2, "label": "case_tutorial_letter.recall.c2" },  // "Yours, for now."
          { "choice_id": 3, "label": "case_tutorial_letter.recall.c3" }   // "Yours."
        ],
        "correct_choice": 1                            // the true, legible reading
      }
    }
  ],

  "judgments": [
    {
      "judgment_id": "j_whose_letter",
      "prompt": "case_tutorial_letter.j_whose_letter.prompt",    // "Whose hand should this letter keep?"
      "choices": [
        {
          "choice_id": 1,
          "label": "case_tutorial_letter.j.c1",        // "Preserve every fault exactly as found."
          "deltas": { "phil_purist": 2, "phil_romantic": 0, "phil_pragmatist": 0 }
        },
        {
          "choice_id": 2,
          "label": "case_tutorial_letter.j.c2",        // "Mend the tear so the words sing again."
          "deltas": { "phil_purist": 0, "phil_romantic": 2, "phil_pragmatist": 0 }
        },
        {
          "choice_id": 3,
          "label": "case_tutorial_letter.j.c3",        // "Make it readable for the one still waiting."
          "deltas": { "phil_purist": 0, "phil_romantic": 1, "phil_pragmatist": 1 }
        }
      ]
    }
  ],

  "resolutions": [
    {
      "when": "dominant_philosophy == \"purist\"",
      "outcome": {
        "text": "case_tutorial_letter.res.purist",     // honors the flaws as testimony
        "set_state": [ { "var": "level_done_01", "value": true } ]
      }
    },
    {
      "when": "dominant_philosophy == \"romantic\"",
      "outcome": {
        "text": "case_tutorial_letter.res.romantic",
        "set_state": [ { "var": "level_done_01", "value": true } ]
      }
    },
    {
      "when": "dominant_philosophy == \"pragmatist\"",
      "outcome": {
        "text": "case_tutorial_letter.res.pragmatist",
        "set_state": [ { "var": "level_done_01", "value": true } ]
      }
    },
    {
      "when": "dominant_philosophy == \"undecided\"",
      "outcome": {
        "text": "case_tutorial_letter.res.undecided",  // catches the early tie; totality (V4)
        "set_state": [ { "var": "level_done_01", "value": true } ]
      }
    }
  ]
}
```

ルールに照らして読むと: すべてのタスクは `target_layer_ref` とちょうど1つの正誤形状を持つ（V1, V2）。唯一のjudgmentのすべての選択肢は3つの `phil_*` デルタすべてを携える（V3）。4つのresolutionは purist / romantic / pragmatist / undecided を重なりなくカバーする — 完全かつ相互排他的（V4）。ランダム性も時計も要求しない（V6）。`level_done_01` と `dominant_philosophy` はレジストリ変数である（V7）。すべてのidは一意である（V8）。それは構成上ビルドでき、まったく同じオブジェクトが変更なしにコードエンジンを駆動できる。

これらのタスクがどうツール操作になり、フラットな条件分岐スタックがどう配線されるかについては `references/emulation-patterns.md` を参照。これらのキーが適合すべき変数レジストリについては `references/state-and-variable-modeling.md` および `assets/variable-registry-template.md` を参照。

---

## 11. オーサリングチェックリスト

ケースをビルダーに引き渡す前に:

- [ ] `id` を一度だけ選び、グローバルに一意で、決してリネームしない。
- [ ] プレイヤーに見えるすべてのフィールドがリテラルではなく `string_ref` である。すべてのキーが strings テーブルに存在する。
- [ ] すべてのタスクが `target_layer_ref` と、その `type` に一致するちょうど1つの正誤形状を持つ。
- [ ] Recolorタスクは `no_single_answer: true` と言う（または明示的な `correct_color` + `tolerance` を与える） — 決して無言ではない。
- [ ] すべてのjudgment選択肢が3つの `phil_*` 軸すべてを備えた `deltas` を持つ。
- [ ] resolutions は完全かつ相互排他的であり、`undecided` の同点キャッチャーを含む。
- [ ] いかなるフィールドもランダム性、システム時刻、アイドル進行に依存しない。
- [ ] `unlock.expr`、`when`、`set_state` で名指しされるすべての変数が、一致する型でレジストリに存在する。
- [ ] 意図的に曖昧なすべての選択肢に、保つべきスタンスを記録した翻訳者ノートが添付されている。
