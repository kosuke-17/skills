# 状態と変数のモデリング

Figmaネイティブなゲームは決定論的な状態機械（有限状態機械）であり、その記憶のすべてはFigma variablesに存在する。したがって状態モデルは設計後に埋める事務書類ではなく、それ自体が設計そのものだ。変数モデルを正しく作れば、プロトタイプは構成上（by construction）ビルド可能になる。誤れば、3階層も潜ったところで、宣言し忘れていたカウンターが必要だったと気づき、しかもきれいに後付けできないという事態に陥る。

このリファレンスでは、そのモデルを単一の信頼できる情報源（single source of truth）として一度だけ構築し、それを3つの面にわたって鏡合わせに保つ方法を示す。3つの面とは、配線するFigma variables、レベルをオーサリングするコンテンツJSON、そして後で移植するコードの状態形状（state shape）だ。全体を通して、穏やかでノーフェイルの修復パズルであるTHE RESTORERを一貫した例として用いる。

## 目次

1. [なぜ変数モデルが最初に来るのか](#1-なぜ変数モデルが最初に来るのか)
2. [単一の信頼できる情報源としての変数レジストリ](#2-単一の信頼できる情報源としての変数レジストリ)
3. [スコープとライフサイクル](#3-スコープとライフサイクル)
4. [命名規則](#4-命名規則)
5. [Figmaのコレクションとmodes](#5-figmaのコレクションとmodes)
6. [計算／派生状態](#6-計算派生状態)
7. [ミラー：1つのレジストリ、3つの面](#7-ミラー1つのレジストリ3つの面)
8. [モデリングチェックリスト](#8-モデリングチェックリスト)

---

## 1. なぜ変数モデルが最初に来るのか

Figmaが提供する変数型はちょうど4つ——Number、String、Boolean、Color——であり、これらの変数は実行中のプロトタイプが持つ*唯一の*記憶だ。スクラッチ領域も、隠れたオブジェクトグラフも、後で読み戻せるコンポーネントローカルなフィールドも存在しない。プレイセッションに関する事実が、あるクリックから次のクリックまで生き延びる必要があるなら、それは変数であるか、さもなくば存在しないかのどちらかだ。

その希少さは贈り物だ。ゲームが「知っている」すべてが1つのリストに列挙されているため、システム全体を1ページで推論できる。このリファレンスが教える規律はこうだ。**ビューを構築する前に記憶を列挙せよ。** すべての変数を、その型、誰が書き込むか、誰が読むか、いつリセットされるかとともに宣言する。そのリストが安定してしまえば、プロトタイプの配線は機械的な作業になり、後のコードへの移植は考古学的発掘ではなく翻訳になる。

---

## 2. 単一の信頼できる情報源としての変数レジストリ

レジストリは、ゲーム内のすべての変数を列挙する1つのテーブルだ。一度オーサリングされ、その後あらゆる場所へ鏡合わせに反映される（§7参照）。これを契約として扱うこと。レジストリに存在しない変数はFigmaファイル内に存在せず、レジストリが予期しなかったコード状態フィールドも登場しない。

以下の列を記録する。

| 列 | 保持する内容 | なぜ重要か |
|---|---|---|
| **name** | snake_caseの識別子、例：`phil_purist` | Figma、JSON、コードを横断する結合キー。名前が面をまたいでずれると、ミラーは静かに壊れる。 |
| **type** | `Number` \| `String` \| `Boolean` \| `Color` | Figmaの4つの型はコードの型に1:1で対応する。型を早期に確定させることで「カテゴリを数値として保存してしまった」という後悔を防ぐ。 |
| **scope** | `global` \| `level` \| `ui` \| `setting` \| `computed` | リセットルールと、それが所属するコレクションを決める（§3、§5）。 |
| **default** | セッション開始時の値、例：`0`、`""`、`false` | コレクションが出荷時に持つ値。レベルごとの状態については、レベル開始時に再適用される値でもある。 |
| **domain / range** | 許容される値、例：`0..N`、`"purist"\|"romantic"\|"pragmatist"\|"undecided"` | 有限の状態空間を記述する。閉じた値集合を持つStringは実質的に列挙型（enum）であり、その列挙を書き出すこと。 |
| **writers** | どのトリガー／アクションがこの変数をSetするか | 「エンジン」を明らかにする。書き込み手のない変数は死んでいる。多数ある場合は、テストすべき協調ポイントがあるということだ。 |
| **readers** | どの条件分岐／Change-To／バインディングがそれを読むか | リネームや型変更で何が壊れるかを教えてくれる。また、書き込まれるが決して読まれない変数（削除対象）も浮かび上がらせる。 |
| **reset rule** | `never` \| `on_level_start` \| `on_session_start` \| `on_action` | ライフサイクル契約。ここが曖昧だと「なぜメーターが持ち越されたのか？」というバグの最大の発生源になる。 |
| **notes** | それ以外のすべて：プレイヤーには非表示、閾値、適応的テーマの意図など | 設計意図が宿る場所。例：「隠しメーター——決して表示されない。フィナーレのエンディングを駆動する。」 |

THE RESTORERのレジストリのワークト例（一部抜粋）：

| name | type | scope | default | domain/range | writers | readers | reset rule | notes |
|---|---|---|---|---|---|---|---|---|
| `phil_purist` | Number | global | `0` | `0..99` | 「真実へ修復する」方向に寄るツール選択 | `dominant_philosophy`の再計算 | never（レベルをまたいで持続） | 隠しメーター |
| `phil_romantic` | Number | global | `0` | `0..99` | 「継ぎ目を美化する」方向に寄る選択 | 再計算 | never | 隠しメーター |
| `phil_pragmatist` | Number | global | `0` | `0..99` | 「持ち主に尽くす」方向に寄る選択 | 再計算 | never | 隠しメーター |
| `dominant_philosophy` | String | computed | `"undecided"` | `"purist"\|"romantic"\|"pragmatist"\|"undecided"` | 再計算スタック（オンデマンド） | 微妙なテーマ、フィナーレ分岐 | オンデマンドで再計算 | 派生値。決して正本として保存しない |
| `current_level` | Number | global | `1` | `1..12` | 「次の遺物」クリック | ルーティング、HUD | never | 進行ポインタ |
| `level03_step_done` | Boolean | level | `false` | フラグ | Realignのスナップが閾値内 | レベル完了ゲート | on_level_start | 修復ステップごとに1つ |
| `offset_x` | Number | level | `0` | `-40..40` | Realignの方向ナッジ | 位置バインディング、スナップチェック | on_level_start | X軸方向のドリフト |
| `offset_y` | Number | level | `0` | `-40..40` | Realignの方向ナッジ | 位置バインディング、スナップチェック | on_level_start | Y軸方向のドリフト |
| `ui_panel` | String | ui | `"tools"` | `"tools"\|"detail"\|"menu"` | パネルボタン | Change-Toパネルバリアント | on_session_start | 一時的なビュー状態 |
| `setting_reduced_motion` | Boolean | setting | `false` | フラグ | 設定トグル | Smart-Animateのゲーティング | never（レベルをまたいで持続） | アクセシビリティ |

完全な列テンプレートとより多くの行は **assets/variable-registry-template.md** にある。すべてのプロジェクトはそれをコピーすることから始めること。

---

## 3. スコープとライフサイクル

スコープは2つの問いに一度に答える。*この変数はどこに存在するか*（どのコレクションか、§5）と、*いつリセットされるか*（そのライフサイクル）だ。5つのスコープでゲーム全体をカバーできる。

| Scope | 目的 | 生存期間 | リセットされるタイミング | RESTORERの例 |
|---|---|---|---|---|
| **global / systemic** | プレイスルー全体を定義するメーターと進行 | セッション全体 | never（セッション開始時のみ） | `phil_purist`、`phil_romantic`、`phil_pragmatist`、`current_level`、`level_unlocked_04` |
| **per-level** | 現在のパズルの作業状態 | 1レベル | レベル開始時 | `level03_stage`、`level03_step_done`、`offset_x`、`offset_y`、`state_index` |
| **ui** | 今どのパネル／オーバーレイが表示されているか | 瞬間ごと | セッション開始時（またはビューが閉じたとき） | `ui_panel`、`ui_hint_open` |
| **setting** | プレイヤーの設定 | セッション全体 | never | `setting_reduced_motion`、`setting_text_size` |
| **computed / derived** | 他の変数からオンデマンドで計算される値 | 瞬間的。必要になるたびに再計算 | リセットではなく再計算される（§6） | `dominant_philosophy`、`calc_snapped` |

**レベル開始時に何がリセットされるか。** プレイヤーが新しい遺物へ進むと、小さな「レベルに入る」アクションスタックを実行し、すべてのper-level変数をそのレベルのオーサリング済みデフォルトへSetし直す。`offset_x`と`offset_y`をそのレベルの開始ドリフトへ、各`levelNN_step_done`フラグを`false`へ、`state_index`を破損した開始状態へ。`phil_*`のようなグローバルメーターは意図的にリセット*しない*——それらはゲーム全体を通して蓄積され、それこそがフィナーレでプレイスルー全体の哲学を読めるようにする。

Figmaにはリセットのプリミティブがないため、「レベル開始時のリセット」は文字通り、自分でオーサリングするSetアクションのシーケンスだ。1箇所（レベルごとのエントリーアクション、または共有の「レベルNをロードする」スタック）にまとめ、リセット契約が可視化され、レジストリと一致するようにすること。

**厳しい真実：Figmaにはセッションをまたぐ永続化がない。** プロトタイプのプレイセッションは1つの連続した実行だ。ファイルまたはプロトタイプが閉じられると、すべての変数はコレクションのデフォルトに戻る。localStorageも、セーブファイルも、「続きから」もない。これは設計を3つの点で形作る。

1. **1回の座り込みで完結するように、あるいは優雅に再スタートできるように設計せよ。** THE RESTORERは1つの穏やかなセッションとしてプレイ可能だ。より長いゲームが欲しいなら、章立てして、自然な区切り点が自然なデフォルト状態にもなるようにする。
2. **経過した実時間やオフライン進行を前提とするメカニクスは決して作らないこと**——時計はなく、閉じている間に進行することもない（スキル内の別の箇所にあるメディアの制約を参照）。
3. **永続化はコード移植側の関心事であり、Figma側の関心事ではない。** コードへ移植すると、同じレジストリが永続化レイヤーを得る。*global*および*setting*スコープの変数はセーブ状態になり（localStorage／バックエンドへシリアライズ）、*per-level*変数はセーブ済み進行とコンテンツから再水和（rehydrate）され、*ui*変数は一時的なまま、*computed*変数は決して永続化されず常に再導出される。Figmaのために埋めたscope列こそが、コードにどのフィールドを保存すべきかを教える列だ。それがスコープを早期にモデリングする見返りだ——移植を生き延びる。

---

## 4. 命名規則

名前は負荷を担う（load-bearing）。Figma variable、JSONフィールド、コードプロパティは名前で一致していなければならない（§7）ため、一貫した命名スキームこそがミラーを正直に保つ。全体を通して`snake_case`を用い、スコープや役割をエンコードするプレフィックスで始めること。

| プレフィックス／パターン | 役割 | 例 |
|---|---|---|
| ドメインメーター、例：`phil_*`、`meter_*` | グローバルなシステムメーター | `phil_purist`、`phil_romantic`、`phil_pragmatist` |
| `current_level`、`level_unlocked_NN`、`level_done_NN` | 進行 | `current_level`、`level_unlocked_05`、`level_done_03` |
| `levelNN_*` | レベルごとの作業状態 | `level03_stage`、`level03_step_done` |
| `ui_*` | 一時的なビュー状態 | `ui_panel`、`ui_hint_open` |
| `setting_*` | プレイヤーの設定 | `setting_reduced_motion`、`setting_text_size` |
| `calc_*` / `dominant_*` | 計算／派生（オンデマンドで再計算） | `calc_snapped`、`dominant_philosophy` |

型の規約は一目で読める。

- **Boolean** はフラグとゲートだ——`true`が「はい／開いている／完了」と読めるように名付ける：`level03_step_done`、`ui_hint_open`、`setting_reduced_motion`。
- **Number** はカウンター、メーター、インデックス、オフセットだ：`phil_purist`、`state_index`、`offset_x`。
- **String** は選択された分岐の識別子と計算されたカテゴリだ——実質的に閉じたドメインを持つ列挙型：`dominant_philosophy`、`ui_panel`。
- **Color** はプレイヤーまたはシステムが設定するテーマ可能な塗り：再着色スウォッチの`color_fill_current`。

2つの共有変数——`offset_x`と`offset_y`——は特筆に値する。これらはRealignツールの世界のすべてだ。ツールはそれらを方向に応じてターゲットへナッジし、スナップチェック（§6）がそれらを読む。このような周知の名前は安定させておくこと。多くのreadersに登場する。

---

## 5. Figmaのコレクションとmodes

変数は**コレクション**にグループ化され、コレクションは複数の**modes**を公開できる。各modeは同じ変数名に対して異なる値の集合を供給する。modesは適応的テーマと、交換可能な値集合を整理するためのFigma組み込みの仕組みだ——*同じ変数*に*文脈によって異なる値*を保持させたいときはmodesを、*別個の状態グループ*を整理したいときは別のコレクションを選ぶ。

マルチレベルゲームで推奨されるコレクションのレイアウトは、§3のスコープにきれいに対応する。

| コレクション | 保持する内容（スコープ） | Modes | なぜ |
|---|---|---|---|
| **Progression & Meters** | global / systemic | 単一mode | プレイスルーの背骨。1つのmode。これらの値は単に走行中の状態そのもの。 |
| **Level State** | per-level | 単一mode | レベル開始時にリセットされる作業変数。「入場時リセット」スタックが明白になるよう分けておく。 |
| **UI State** | ui | 単一mode | 一時的なビューフラグ。ゲームロジックから隔離する。 |
| **Settings** | setting | プリセット用のmodes *（任意）* | 例えば`text_size`のmodeセットを公開できる。通常は単純なトグルのコレクション。 |
| **Theme** | Colorトークン（と少数のサイジング） | **`purist` / `romantic` / `pragmatist` / `neutral`** | modesの自然な住処。各modeがパレット。適応的テーマは「このコレクションのmodeを切り替える」ことになる。 |

Themeコレクションはmodesの最良の姿を示す。`accent`、`surface_tint`、`seam_highlight`のようなColor変数を与え、哲学ごとに1つのmodeを定義する。隠しメーターが傾き`dominant_philosophy`が解決する（§6）と、Themeコレクションを対応するmodeへ切り替えると、バインドされたすべての塗りが一斉に変化する——修復された形見が、あなたが1つのフレームにも触れることなく、静かにロマンティックのパレットへ暖まったり、ピュリストのパレットへ冷めたりする。プレイヤーはメーターを決して見ず、その雰囲気だけを見る。

2つの注意点。第一に、modesは*どの変数が存在するか*ではなく*値*を変える——コレクションのどのmodeも同じ変数名を持つ。「レベルによって異なる変数を持つ」ことをmodesとしてモデリングしようとしないこと。レベルごとの差異は、同じLevel State変数に供給されるコンテンツデータ（§7）としてモデリングする。第二に、計算変数（§6）はmode駆動のコレクションから外しておくこと。それらは再計算されるものであり、modeごとに保存されるものではない。

---

## 6. 計算／派生状態

Figmaには**リアクティブな数式が存在しない。** `phil_purist`をSetしても`dominant_philosophy`は自動的に更新されない。変数は最後にSetされた値を保持するだけで、それをSetするアクションを明示的に実行するまで何も再計算されない。これを内面化すること。**派生値は再計算するまで陳腐（stale）である**、そして正しい瞬間に再計算をトリガーするのはあなたの仕事だ。

したがって`dominant_philosophy`のような計算変数は、「3つのメーターのリーダー」という生きた事実ではない——「再計算スタックを実行した後に最後に書き込んだ値」だ。オンデマンドで再計算する。それを読むどの条件分岐（フィナーレ分岐、テーマ切り替え）の直前でも、まず再計算を実行し、それから読む。

条件分岐はIF/ELSEのみで、ネストできず、else-ifもないため、「どのメーターがリードしているか」のような多分岐の選択は、**Set-defaultの後に続く、フラットで積み重ねられた相互排他的なIF条件分岐のシーケンス**として構築する——決してネストした分岐としてではない。ここでスケッチし、**references/emulation-patterns.md** で完全に扱うパターン：

```
# 説明用——最終コードではない
On "compute leader" (stacked actions, top to bottom):
  Set dominant_philosophy = "undecided"                          # まずデフォルト
  IF phil_purist > phil_romantic and phil_purist > phil_pragmatist
        THEN Set dominant_philosophy = "purist"
  IF phil_romantic > phil_purist and phil_romantic > phil_pragmatist
        THEN Set dominant_philosophy = "romantic"
  IF phil_pragmatist > phil_purist and phil_pragmatist > phil_romantic
        THEN Set dominant_philosophy = "pragmatist"
```

各IFは独立しており、厳密な最大値については1つの条件だけが真になりうる。同点は`"undecided"`のデフォルトへ落ちる。このフラットで積み重ねられた形は、このスキルで最も重要な構造的習慣だ——3つの最大値、ラップアラウンドカウンター、閾値内スナップのバリアントについては **references/emulation-patterns.md** を参照（最後のものは`calc_snapped`が`offset_x`／`offset_y`からどう派生されるかだ）。

「自動再計算がない」ことから2つのルールが導かれる。

- **ビューやゲートを計算変数にバインドして、それが最新だと決めつけてはならない。** 読む直前に必ず再計算する。
- **計算値を正本であるかのように永続化してはならない。** ミラー（§7）では、それらはFigma側でもコード側でも派生される——コードではコンテキストに対するセレクタ／ガードになり、決して保存されるフィールドにはならない。

---

## 7. ミラー：1つのレジストリ、3つの面

レジストリは、同期を保たねばならない3つの面へ投影される。変数名が結合キーであり、型とドメインはそのまま持ち越され、スコープが各面にそのフィールドをどう扱うかを教える。

```
                 ┌───────────────────────────┐
                 │   VARIABLE REGISTRY (§2)   │
                 │   single source of truth   │
                 └────────────┬──────────────┘
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
  Figma variables       Content JSON          Code state shape
  (the engine's         (authored level        (e.g. XState
   live memory)          data & defaults)        context + guards)
```

- **Figma variables** ——プレイ中のライブメモリ。§5のコレクションにグループ化される。
- **Content JSON** ——オーサリングされた決定論的なレベルデータ：各レベルの開始`offset_x`／`offset_y`、正しい`state_index`、複数選択の`Recall`オプションとどの選択が「正解」か、選択ごとのメーター差分。これが「レベルNをロードする」リセットスタックに供給される。コンテンツはデータであり、ロジックではない。
- **Code state shape** ——移植すると、global + setting変数は永続化されるコンテキストになり、per-level変数はコンテンツ + セーブから再水和され、ui変数は一時的なまま、computed変数はセレクタ／ガードになる（決して保存されない）。プロトタイプはすでに状態機械だったので、これは再設計ではなく翻訳だ。

型付きフィールド仕様が3つすべてを整合させる。一度書けば、あらゆる面へ読み込める。

```jsonc
// 説明用——最終コードではない。面をまたいで鏡合わせにされた型付きフィールド仕様。

// GLOBAL / SYSTEMIC  → Figma "Progression & Meters" · JSON save · code persisted context
phil_purist:          number   // 0..99  · default 0 · reset: never       · hidden meter
phil_romantic:        number   // 0..99  · default 0 · reset: never       · hidden meter
phil_pragmatist:      number   // 0..99  · default 0 · reset: never       · hidden meter
current_level:        number   // 1..12  · default 1 · reset: never       · progression pointer

// COMPUTED  → recomputed in Figma (flat stack) · derived in code (selector) · never persisted
dominant_philosophy:  "purist" | "romantic" | "pragmatist" | "undecided"   // default "undecided"

// PER-LEVEL  → Figma "Level State" · JSON content supplies per-level defaults · rehydrated in code
offset_x:             number   // -40..40 · default = content.levelNN.start_offset_x · reset: on_level_start
offset_y:             number   // -40..40 · default = content.levelNN.start_offset_y · reset: on_level_start
state_index:          number   //  0..K   · default = content.levelNN.broken_index    · reset: on_level_start
level03_step_done:    boolean  // flag    · default false                             · reset: on_level_start

// UI  → Figma "UI State" · not in JSON save · ephemeral in code
ui_panel:             "tools" | "detail" | "menu"   // default "tools" · reset: on_session_start

// SETTING  → Figma "Settings" · JSON save · code persisted context
setting_reduced_motion: boolean   // default false · reset: never
```

そしてレベルごとのデフォルトと選択肢を供給するコンテンツJSON——純粋にオーサリングされたデータで、ロジックはない。

```jsonc
// 説明用——最終コードではない。1つの遺物のためのコンテンツ。
{
  "level": 3,
  "start_offset_x": -18,
  "start_offset_y": 7,
  "broken_index": 0,
  "recall_choices": [
    { "id": 1, "text": "…with all my love, always.", "leans": { "phil_romantic": 2 } },
    { "id": 2, "text": "…yours faithfully.",          "leans": { "phil_purist": 2 } },
    { "id": 3, "text": "…write when the harvest is in.","leans": { "phil_pragmatist": 2 } }
  ]
}
```

ある面を変更するときは、まずレジストリを変更してから再投影すること。上記の型付き仕様は「Figmaで変数をリネームした」ことを静かに行えなくする契約だ——JSONとコードがレジストリと一致しなくなり、その不一致が可視化される。

---

## 8. モデリングチェックリスト

いかなるコンテンツビューを構築する前にも、確認すること。

- [ ] ゲームが必要とするすべての変数が、9列すべてを埋めた状態でレジストリに存在する。
- [ ] すべての変数がFigmaの4つの型からなる**type**と**閉じたドメイン**を持つ（Stringは列挙型。値のリストを書き出す）。
- [ ] すべての変数が少なくとも1つの**writer**と1つの**reader**を持つ（孤児は削除する）。
- [ ] すべての変数が曖昧さのない**reset rule**を持つ。「レベルNをロードする」スタックが各per-level変数をそのコンテンツデフォルトへSetする。
- [ ] **Scope** が割り当てられ、それが所属するコレクションと一致している（§5）。
- [ ] **Computed** 変数は読まれる直前にオンデマンドで再計算される——決して最新だと決めつけない（§6）。
- [ ] **多分岐** の派生は、まずSet-defaultを置くフラットな積み重ねIFパターンを用いる——決してネスト／else-ifを使わない（references/emulation-patterns.mdを参照）。
- [ ] 型付きフィールド仕様（§7）が書かれており、Figmaの名前、JSONフィールド、意図したコードコンテキストがすべて同じsnake_caseキーを用いている。
- [ ] いかなるメカニクスも、セッションをまたぐ永続化、実時計、オフライン進行に依存していない。

このリストをすべてチェック済みにすれば、プロトタイプは構成上ビルド可能になり、最終的なコード移植は、すでに信頼しているモデルの翻訳になる。
