# ワークト例：THE RESTORER、端から端まで

このファイルは、スキルの手法全体を1つのコンセプトの上でミニチュアとして走らせ、モデルとして丸ごとコピーできる連続した成果物を1つ提供する。以下の8つのステップはそれぞれ、実際のブリーフで生み出すのと同じ種類の出力——フック、能力マップ、変数レジストリ、システムの計算、完全に仕様化された画面、コンテンツスキーマデータ、ビルド順序、コード移植のスケッチ——を、一度に読めるサイズに凝縮して生み出す。

ここには外部ファイルやリポジトリへの参照は一切ない。この例は自己完結している。姉妹リファレンスがある技法をより深く扱う場合は、インラインでその名を挙げる（例えば、フラットな多分岐については `references/emulation-patterns.md` を、完全な命名スキームについては `references/state-and-variable-modeling.md` を参照）。

## 目次

- [1段落で語るコンセプト](#1段落で語るコンセプト)
- [ステップ1 — メディア固有のフック](#ステップ1--メディア固有のフック)
- [ステップ2 — 能力マップ](#ステップ2--能力マップ)
- [ステップ3 — 変数レジストリ抜粋](#ステップ3--変数レジストリ抜粋)
- [ステップ4 — システムの計算](#ステップ4--システムの計算)
- [ステップ5 — 完全に仕様化された1つのコアループ画面](#ステップ5--完全に仕様化された1つのコアループ画面)
- [ステップ6 — コンテンツスキーマデータとしてのチュートリアルケース](#ステップ6--コンテンツスキーマデータとしてのチュートリアルケース)
- [ステップ7 — ミニFigmaビルド順序](#ステップ7--ミニfigmaビルド順序)
- [ステップ8 — コード移植のスケッチ](#ステップ8--コード移植のスケッチ)
- [この例が証明すること](#この例が証明すること)

## 1段落で語るコンセプト

あなたは見習いの修復師だ。人々が損傷した形見——「遺物（vestige）」：手紙、写真、ロケット、手描きの地図——を持ち込み、あなたがそれを修復する。損傷は抽象的ではない。壊れたグラフィックデザインのプロパティとして表現され、それを4つのツールで直す。**Realign**（ドリフトした要素を真の位置へ向かってナッジする）、**Reweave**（壊れたコンポーネントを無傷の状態へ循環させる）、**Recolor**（褪せた面に塗りを選ぶ）、**Recall**（時が消し去った一文の言い回しを選択肢から選ぶ）。フェイル状態はなく、単一の正解もめったにない。あらゆる選択が、隠れた三軸の「哲学」メーター——真実へ修復する、継ぎ目を美化する、生きている持ち主に尽くす——に静かに供給され、フィナーレまでにその隠れた傾きが4つのエンディングのうち1つを選ぶ。プレイヤーにメーターが示されることは決してない。

## ステップ1 — メディア固有のフック

**なぜこれがFigmaに、そしてほぼ他のどこにも属さないのか。** この設計手法の最初の問いは「このゲームは何か」ではなく、「このメディアが独自にできることは何で、できないことは何か」だ。勝ち筋は、コンセプトの*アイデンティティ*をFigmaの強みに依存させつつ、Figmaの弱みをコアとなる動詞に変えることだ。

- **制約をコアメカニクスに変える——選択がドロップゾーンを置き換える。** 「文字化けしたテキストを修復する」明白な方法はドラッグ&ドロップ——正しい単語を隙間へドラッグする——だ。Figmaの`On Drag`トリガーは方向と連続的な値のみを報告し、**ドロップゾーン／ヒットターゲットの検出はない**。これと戦うのではなく、Restorerは何かを正確に配置することを決して求めない。修復とは*選ぶこと*だ——複数選択の`Recall`、スウォッチ選択の`Recolor`、クリックで循環させる`Reweave`。物を空間内で動かす唯一のツールである`Realign`は、`On Drag`を*方向のみ*に使い、閾値内でスナップするため、これもヒットテストを必要としない。制約が動詞を書き、その動詞（「壊れた物をどう讃えるかを選ぶ」）は、単語をスロットへドラッグするよりもテーマ的にはるかに豊かだ。
- **背骨としてのFigmaの強み——隠れた記憶としての変数。** 3つの哲学メーターはNumber変数で、プレイセッション全体にわたって持続し、決してレンダリングされない。Figma variablesはプロトタイプが持つ*唯一の*永続的記憶であり、それが「あなたを静かに裁く隠しメーター」を自然かつ的確に成立させる。フィナーレはその記憶を読んで分岐する。
- **ボーナスメカニクス——来歴（provenance）としてのバージョン履歴。** すべてのFigmaファイルは、アクセス権を持つ誰もが再生できるスクラブ可能なバージョン履歴を持つ。*ファイル自身の履歴*を遺物の修復履歴として扱う。後半のシーンで、プレイヤーは名前付きチェックポイント（「最初のクリーニング」「継ぎ目の再織り」）をスクラブして遡り、取り消すことのできない記録として自分の以前の選択を見るよう誘われる。メディアのアンドゥ台帳が物語内のオブジェクトになる。
- **ボーナスメカニクス——持ち主のささやきとしてのカーソルチャット。** 共有ファイルでは誰もが互いのカーソルを見ることができ、カーソルチャット（`/`を押す）は全員に見え、数秒後に消える。2人プレイの「共同修復」モードでは、2人目のプレイヤーには持ち主の一時的な願いだけが与えられ、それはカーソルチャットとして打ち込まれて消えていく——修復師を、穏やかにそしてログに残らない形で、*プラグマティスト*（生きている持ち主に尽くす）の読みへと押しやる。

これらのいずれもFigmaに欠けている機能に頼っていない。このコンセプトは能力集合から引き出されたものであり、そこにボルト留めされたものではないため、構成上ビルド可能だ。

## ステップ2 — 能力マップ

いかなるコンテンツの前にも、各動詞をそれを実現する正確なFigmaプリミティブに対応づけ、最もリスクの高いものに最初のスパイクの印をつける。これは「良いアイデア」と「誰かがビルドできる状態機械」の間の橋だ。

| ツール | プレイヤーのアクション | Figmaトリガー | 状態を担うプリミティブ | 書き込まれる記憶 |
|---|---|---|---|---|
| **Realign** | ドリフトした要素を真の位置へナッジ | `On Drag`（方向のみ） | `offset_x`／`offset_y`をターゲットへ向けてSetする。フラットな`IF`条件分岐のスタックが閾値内でターゲットへスナップし、Smart Animateが動きをイージングする | `offset_x`、`offset_y`（Number） |
| **Reweave** | クリックで壊れた部分を無傷へ循環 | `On Click/Tap` | `state_index`を1つインクリメントし、単一の`IF`でラップ（剰余のエミュレーション）、次に一致するコンポーネントバリアントへ`Change To` | `state_index`（Number） |
| **Recolor** | 褪せた面に塗りを選ぶ | スウォッチ上の`On Click/Tap` | 面の塗りにバインドされたColor変数への`Set Variable` | Color変数（例：`color_locket_enamel`） |
| **Recall** | 消えた一文の言い回しを選ぶ | 選択ボタン上の`On Click/Tap` | 選択のNumberを`Set`し、次に一致するテキストバリアントへ`Change To` | `level01_recall_choice`（Number） |

すべてのツールは、いずれか1つの哲学メーターにも加算する（ステップ4）。何が*欠けている*かに注目：`random()`がないため、あらゆるケースは決定論的にオーサリングされる。有料プランでの動画を除き音声がないため、コアパスからは外しておく。実時計がないため、ファイルが閉じている間に何かが減衰することもない。

**どのプリミティブを最初にスパイクするか。** この設計全体で最もリスクが高いのは、いずれか単一のツールではない——それは隠れたリーダーを計算し、フィナーレで4つのエンディングから1つを選ぶ**フラットな多分岐**だ。Figmaの条件分岐は`IF`/`ELSE`のみで、ネストできず、else-ifもない。したがって「3つのうち最大を選ぶ」は、相互排他的な`IF`の積み重ねられたシーケンスとしてエミュレートしなければならない。そのパターンが期待通り振る舞わなければ、ゲームにエンディングはない。だから検証優先のスパイク（ステップ7）は、遺物を1つも描く前に、*だけ*`dominant_philosophy`の計算を構築し、4つの結果すべてが発火することを証明する。`Reweave`のラップ（1つの`IF`による剰余）は2番目にリスクが高く、同じスパイクに相乗りする。

## ステップ3 — 変数レジストリ抜粋

レジストリは一度オーサリングされ、3通りに鏡合わせにされる。今はFigma variables、次にコンテンツJSONスキーマ（ステップ6）、後でコードの状態形状（ステップ8）だ。以下はこの例が触れる部分の抜粋だ。完全な規約は `references/state-and-variable-modeling.md` にある。

| 変数 | Type | グループ | 目的 | 初期値 |
|---|---|---|---|---|
| `phil_purist` | Number | メーター（隠し） | 真実へ修復する傾き | `0` |
| `phil_romantic` | Number | メーター（隠し） | 継ぎ目を美化する傾き | `0` |
| `phil_pragmatist` | Number | メーター（隠し） | 生きている持ち主に尽くす傾き | `0` |
| `dominant_philosophy` | String | 計算（`dominant_*`） | オンデマンドで再計算。`"purist"` / `"romantic"` / `"pragmatist"` / `"undecided"` のいずれか | `"undecided"` |
| `current_level` | Number | 進行 | プレイ中の遺物のインデックス | `1` |
| `level_done_01` | Boolean | 進行 | チュートリアル遺物が完了 | `false` |
| `level_unlocked_02` | Boolean | 進行 | 2つ目の遺物が利用可能 | `false` |
| `level01_stage` | Number | レベルごと（`level01_`） | チュートリアル内のサブステップ（0 intro → 1 recall → 2 reflect） | `0` |
| `level01_recall_choice` | Number | レベルごと | どのRecallオプションが選ばれたか（`0` = なし） | `0` |
| `level01_step_recall_done` | Boolean | レベルごと | Recallステップが解決済み | `false` |
| `offset_x` | Number | 空間 | Realignの水平ドリフト（ターゲットへ向けて） | ケースごとにオーサリング |
| `offset_y` | Number | 空間 | Realignの垂直ドリフト（ターゲットへ向けて） | ケースごとにオーサリング |
| `ui_active_tool` | String | UI（`ui_*`） | 現在選択されているツールのラベル（`"recall"` など） | `"none"` |
| `setting_reduce_motion` | Boolean | 設定（`setting_*`） | Smart Animateのイージングをスキップ。プレイヤーを尊重する | `false` |

命名は一目で読める。booleanはフラグ／ゲート、numberはカウンター／メーター／オフセット、唯一のStringメーターサマリーは選択された分岐の識別子、そしてグループプレフィックスがスコープを教える。`dominant_philosophy`は*計算*値だ——保存された真実として信頼されることは決してなく、必要になるたびに3つのメーターから書き直される。

## ステップ4 — システムの計算

### 隠しメーターとそのオンデマンドのリーダー

3つの`phil_*`メーターは静かに蓄積する。ゲームが現在の傾き（ゲーム中盤の微妙なテーマの変化、あるいはフィナーレの分岐）を必要とするたびに、1つのトリガー上でフラットな条件分岐のスタックによって`dominant_philosophy`を*ゼロから再計算する*。これはこのスキルで唯一最も重要なパターンなので、正確にここに示す。

Figmaの条件分岐はネストできずelse-ifもないため、`if largest… else if…`とは**書かない**。同じトリガー上で上から下へ実行される、**Set-defaultに続く相互排他的な`IF`**を書く。

```
# 説明用——最終コードではない
# Trigger: On Click of the "reveal the verdict" node (or any point we need the leader)

1. Set  dominant_philosophy = "undecided"                        # まずデフォルト
2. IF   phil_purist    >= phil_romantic + 3
        and phil_purist >= phil_pragmatist + 3
        → Set dominant_philosophy = "purist"
3. IF   phil_romantic    >= phil_purist + 3
        and phil_romantic >= phil_pragmatist + 3
        → Set dominant_philosophy = "romantic"
4. IF   phil_pragmatist    >= phil_purist + 3
        and phil_pragmatist >= phil_romantic + 3
        → Set dominant_philosophy = "pragmatist"
```

2つの性質がこれを安全にする。

- **構成による相互排他性。** 分岐は、その軸が*両方の*他軸をマージン`3`以上で上回るときにのみ発火する。ピュリストがロマンティックを≥3で上回るなら、ロマンティックが同時にピュリストを≥3で上回ることはできない。行2〜4のうち高々1つしか真になりえないため、その順序は問題にならず、後の書き込みが先の書き込みを上書きすることもない。
- **僅差の帯が4つ目の結果。** どの軸も`3`のマージンで他の両方をクリアしなければ、3つの`IF`すべてが素通りし、デフォルトの`"undecided"`が生き残る。閾値は端数処理の細部ではない——それが*4つ目のエンディングそのもの*だ。哲学に決して身を投じない修復師は、意図的に「undecided」のフィナーレを得る。

マージン（`3`）は唯一の調整ノブだ。上げるとエンディングは得にくくなり（「undecided」が増える）、`1`へ下げると僅差は先に抜け出した方に解決する。マージンを`0`に設定すること——各行で単純な厳密な`>`——は、このスキルの正典的な*ベース*パターンだ（`references/emulation-patterns.md`を参照）：リーダーが1点差で勝ち、正確な同点だけが`"undecided"`へ落ちる。THE RESTORERはそれを`3`へ引き上げ、哲学に*身を投じる*には、迷い込んだ1点ではなく、選択の持続的なパターンが要るようにする。構造（まずSet-default、次に相互排他的な`IF`）は同一であり、閾値だけが異なる。

### 小さなバランス表——すべてのエンディングが到達可能

上記のスタック（マージン`3`）を通した、4つの代表的なプレイスルーの最終メーター集計：

| ケース | `phil_purist` | `phil_romantic` | `phil_pragmatist` | リーダーの2位に対するマージン | `dominant_philosophy` | エンディング |
|---|---|---|---|---|---|---|
| A — アーキビスト | 12 | 5 | 4 | 7 | `"purist"` | エンディングI：*True to the Original* |
| B — 美化者 | 6 | 11 | 5 | 5 | `"romantic"` | エンディングII：*The Beautiful Seam* |
| C — 従者 | 4 | 6 | 10 | 4 | `"pragmatist"` | エンディングIII：*For the Living* |
| D — 放浪者 | 8 | 7 | 6 | 1 | `"undecided"` | エンディングIV：*You Never Chose* |

4つすべてが発火し、ケースDは帯が仕事をしている様子を示す。ピュリストがリードしているが`1 < 3`でしかないため、この実行はプレイヤーが実際には身を投じなかった空虚な「purist」勝利ではなく`"undecided"`に解決する。各修復の選択がちょうど1つの軸に`+2`を加える（ステップ5）ため、6遺物のプレイスルーは3つのメーターにおおよそ12点を分配する。だからこそ上記の集計はもっともらしい範囲に着地し、4〜7のマージンは達成可能だが決して保証されない。

## ステップ5 — 完全に仕様化された1つのコアループ画面

チュートリアルの**Recall**ステップ：判読不能な一文がある水染みの手紙。これは、ビルダーとエンジニアがそれ以上の質問なしに構築できるべき画面だ。

### ASCIIワイヤーフレーム

```
+------------------------------------------------------------+
|  THE RESTORER             vestige 01 / 06    tool: Recall   |
+------------------------------------------------------------+
|                                                            |
|   +----------------------------------------------------+   |
|   |   ~ a water-stained letter ~                       |   |
|   |                                                    |   |
|   |   My dearest,                                      |   |
|   |   the winter was long, but  ░░▓ ▒e▓░ y▒▓ again,   |   |  <- garbled line
|   |   and the garden is yours.                         |   |     (variant: text_garbled)
|   |                                                    |   |
|   +----------------------------------------------------+   |
|                                                            |
|   The line is illegible. How do you restore it?            |
|                                                            |
|   ( A )  "...I will see you again,"      restore to truth   |
|   ( B )  "...I am home with you again,"  beautify the seam  |
|   ( C )  "...I am yours again,"          serve the owner    |
|                                                            |
|   [ ambient note: there is no wrong reading ]              |
+------------------------------------------------------------+
```

文字化けした行は、4つのバリアントを持つコンポーネントの1つのインスタンスだ：`text_garbled`（初期）、`text_choice_1`、`text_choice_2`、`text_choice_3`。ボタンを選ぶと一致するバリアントへ`Change To`するので、手紙はその場で目に見えて癒える。ドラッグも、ヒットテストもない——ステップ1の制約をメカニクスに、を実現したものだ。

### Figma側のインタラクションテーブル（trigger → condition → 順序付きactions）

各ボタンは`On Click/Tap`だ。ここではボタン*内*の分岐はない——アクションは無条件の順序付きスタックだ——それがまさに、これが安全な最初のコンテンツ画面である理由だ。

| ノード／トリガー | 条件 | 順序付きアクション（上 → 下） |
|---|---|---|
| ボタンA — *On Click* | （なし） | 1. `Set` `level01_recall_choice = 1` · 2. `Set` `phil_purist = phil_purist + 2` · 3. `Change To` 文字化けした行 → バリアント `text_choice_1` · 4. `Set` `level01_step_recall_done = true` · 5. `Set` `level01_stage = 2` |
| ボタンB — *On Click* | （なし） | 1. `Set` `level01_recall_choice = 2` · 2. `Set` `phil_romantic = phil_romantic + 2` · 3. `Change To` 文字化けした行 → バリアント `text_choice_2` · 4. `Set` `level01_step_recall_done = true` · 5. `Set` `level01_stage = 2` |
| ボタンC — *On Click* | （なし） | 1. `Set` `level01_recall_choice = 3` · 2. `Set` `phil_pragmatist = phil_pragmatist + 2` · 3. `Change To` 文字化けした行 → バリアント `text_choice_3` · 4. `Set` `level01_step_recall_done = true` · 5. `Set` `level01_stage = 2` |
| "Continue" アフォーダンス — *On Click* | `IF level01_step_recall_done == true` → reflectionフレームへNavigate。**それ以外**（`ELSE`分岐）は3つのボタンを短くパルスさせて「まず選んで」を示す | （唯一許される`IF`/`ELSE`を用いる） |

"Continue"の行は画面上で唯一の条件分岐であり、許可された唯一の二分岐`IF`/`ELSE`を用いる——ゲートがちょうど1つなので積み重ねは不要だ。リデュースモーションの尊重：ステップ3の`Change To`は`setting_reduce_motion == false`のときのみSmart Animateを使い、それ以外は即座の入れ替えになる。

### コード側の状態遷移の等価物

同じ画面を自己完結した状態機械として表したもの。ステップ8の移植が機械的になるように。

| State | Event | Guard | Actions（context更新） | Next state |
|---|---|---|---|---|
| `recall.garbled` | `CHOOSE(n)` | none | `recall_choice = n`; `phil[axisFor(n)] += 2`; `stage = 2` | `recall.restored` |
| `recall.restored` | `CONTINUE` | `stepDone === true` | — | `reflection` |
| `recall.restored` | `CONTINUE` | `stepDone === false` | pulse hint | `recall.restored` |

`axisFor(1)="purist"`、`axisFor(2)="romantic"`、`axisFor(3)="pragmatist"`。Figmaの`Set … done = true`が状態名`recall.restored`に畳み込まれることに注目——その状態に入ること*が*done フラグそのものだ。

## ステップ6 — コンテンツスキーマデータとしてのチュートリアルケース

同じチュートリアル遺物を、コンテンツスキーマに対するデータとしてオーサリングしたもの。これはレジストリの2つ目のミラーだ：すべてのフィールド名は変数またはバリアントへ遡れる。ビルダーはこれを読んでフレームを埋め、エンジニアはこれを読んで後でコンテンツをシードする。

```jsonc
// 説明用——最終コードではない
{
  "case_id": "level01",
  "vestige_type": "letter",
  "title": "A Water-Stained Letter",
  "unlocks_next": "level_unlocked_02",
  "tools_present": ["recall"],          // 抜粋：ここではRecallのビートだけを仕様化している。完全な最初の遺物は4つのツールすべてを順に教える——references/mechanics-and-narrative-patterns.md §4.1を参照
  "reduce_motion_aware": true,
  "steps": [
    {
      "stage": 1,
      "tool": "recall",
      "target_node": "line_illegible",
      "initial_variant": "text_garbled",
      "prompt": "The line is illegible. How do you restore it?",
      "writes_choice_to": "level01_recall_choice",
      "sets_done_flag": "level01_step_recall_done",
      "choices": [
        {
          "choice": 1,
          "label": "\"...I will see you again,\"",
          "gloss": "restore to truth",
          "reveal_variant": "text_choice_1",
          "meter_delta": { "phil_purist": 2 }
        },
        {
          "choice": 2,
          "label": "\"...I am home with you again,\"",
          "gloss": "beautify the seam",
          "reveal_variant": "text_choice_2",
          "meter_delta": { "phil_romantic": 2 }
        },
        {
          "choice": 3,
          "label": "\"...I am yours again,\"",
          "gloss": "serve the owner",
          "reveal_variant": "text_choice_3",
          "meter_delta": { "phil_pragmatist": 2 }
        }
      ]
    }
  ]
}
```

すべての`meter_delta`キーはレジストリ変数であり、すべての`reveal_variant`は実在するコンポーネントバリアントだ。`writes_choice_to`と`sets_done_flag`は、ステップ5のアクションが書き込む正確な変数を名指しする。ここにあるものは、2つのミラーのいずれかが目に見えて食い違うことなしにはFigmaビルドからずれることができない——それがレジストリを一度だけオーサリングする狙いだ。

## ステップ7 — ミニFigmaビルド順序

依存関係の順に、最もリスクの高いプリミティブを最初に、コンテンツを最後に構築する。ゲームを終わらせる分岐が証明されるまで、遺物を1つも描かないこと。

1. **検証優先のスパイク（使い捨て）。** 1つのフレーム、`phil_purist`／`phil_romantic`／`phil_pragmatist`に配線された3つの数値ステッパー、そしてステップ4の正確なフラットスタックを担う「reveal verdict」ボタン。4つ目のステッパーに`Reweave`風のラップ（`+1`してから1つの`IF`で`2 → 0`をラップ）を追加し、剰余のエミュレーションを証明する。成功基準：メーターを駆動してバランス表の4行すべてを再現でき、`dominant_philosophy`が`"purist"`、`"romantic"`、`"pragmatist"`、`"undecided"`に着地するのを見られること。それからフレームを削除する。これが失敗すれば、アートが存在する前に設計全体が再交渉される。
2. **デザインシステム。** 変数コレクションと、初期値を持つすべてのレジストリ変数を作成する。4つのコアコンポーネントをそのバリアントとともに構築する：手紙の行のテキストコンポーネント（`text_garbled` + 3つの選択）、ツールボタン、選択ボタン、スウォッチ。`Recolor`が書き込む対象を持てるよう、塗りをColor変数にバインドする。イージングをグローバルに抑制できるよう`setting_reduce_motion`のmodeをセットアップする。
3. **ハブ。** `current_level`、`level_done_01`、`level_unlocked_02`に駆動される遺物選択画面。「遺物に入る」を`ui_active_tool`をセットし、フラットな`IF`のスタック（verdictと同じパターン——レベルごとに1つの`IF`、相互排他的）で`current_level`によってルーティングするよう配線する。これはスパイクで証明済みのプリミティブを再利用する。だからこそスパイクが先に来た。
4. **チュートリアルケース（`level01`）。** ステップ6のデータを用いて、ステップ5のRecall*ビート*を組み立てる——意図的に*最も単純な*スライス（1つのツール、無条件のボタンスタック、Continueに単一の`IF`/`ELSE`）にして、最初の実コンテンツがパイプラインを端から端まで検証するようにする。最初の遺物はその後、後のケースでマルチツールの複雑さが到来する前に、同じ証明済みの配線の上に自身のRealign、Reweave、Recolorのビート（`references/mechanics-and-narrative-patterns.md` §4.1の4ツールシーケンス）を追加する。

`level01`がクリーンにプレイできて初めて、残りの遺物を、そして最後に`dominant_philosophy`を読んで4つのエンディングの1つを表示するフィナーレフレームをオーサリングする。

## ステップ8 — コード移植のスケッチ

プロトタイプはすでに決定論的な状態機械（有限状態機械）なので、移植は再設計ではなく翻訳だ。変数はコンテキストになり、積み重ねられた条件分岐はガード付き遷移になり、`Change To`バリアントはビュー状態になる。以下は階層をコンパクトなステートチャートとして示したもの——設計のみで、コードではない。

```
restorer (machine)
├── boot ──start──▶ hub
├── hub
│    ├── (reads current_level, level_done_01, level_unlocked_02)
│    └── enterCase ──▶ case
├── case (compound; one active vestige)
│    ├── intro ──begin──▶ repairing
│    ├── repairing (per-tool sub-steps run in authored order)
│    │     ├── recall     : garbled ──CHOOSE(n)──▶ restored
│    │     ├── reweave    : broken  ──CYCLE──▶ (wrap) ──▶ intact
│    │     ├── recolor    : faded   ──PICK(color)──▶ tinted
│    │     └── realign    : drifted ──NUDGE(dir)──▶ (snap<thr) ──▶ true
│    └── reflection ──done──▶ hub   [set level_done_NN, unlock next]
└── finale (entered when all cases done)
     └── (recompute dominant_philosophy) ──▶ ending{ purist | romantic | pragmatist | undecided }
```

負荷を担うエッジの遷移テーブル：

| From | Event | Guard | Contextへの影響 | To |
|---|---|---|---|---|
| `boot` | `START` | — | — | `hub` |
| `hub` | `ENTER_CASE(id)` | `level_unlocked_id === true` | `current_level = id`; `ui_active_tool = firstTool(id)` | `case.intro` |
| `case.repairing.recall.garbled` | `CHOOSE(n)` | — | `recall_choice = n`; `phil[axisFor(n)] += 2` | `…recall.restored` |
| `case.repairing.reweave.broken` | `CYCLE` | — | `state_index = (state_index + 1) mod k` | 揃ったときに `…reweave.intact` |
| `case.reflection` | `DONE` | — | `level_done_id = true`; `level_unlocked_next = true` | `hub` |
| `hub` | `ALL_DONE` | すべての `level_done_*` が true | — | `finale` |
| `finale` | `RESOLVE` | — | ステップ4のスタック経由で `dominant_philosophy` を再計算 | `ending.<value>` |

2つのものが移植をそのまま生き延び、往復（round-trip）を証明する。`reweave`の`mod k`ラップは、スパイクが1つの`IF`でエミュレートしたのと同じ剰余だ。そして`finale.RESOLVE`のガードチェーンは、ステップ4と*同じフラットな相互排他的比較の集合*だ——コードでは単一の`Math.max`に畳み込まれるかもしれないが、マージンルールが即興ではなく仕様化されていたため、Figma版とコード版は同一の結果を計算する。

## この例が証明すること

順に歩めば、8つのステップはこのスキルが主張するすべてを実証する。**制約がコアの動詞になった**（ドロップゾーンなし → 選択ベースの修復）。**隠れた数値メーター**が完全に変数の中に存在する。**4分岐のエンディング**は、明示的な僅差の帯を持つ*相互排他的な`IF`のフラットなスタック*であり、決してネスト／else-ifではない。すべてのコンテンツが**決定論的**だ（`random()`なし）。テーマとリデュースモーションは**variable modes**に乗る。設計は**ノーフェイル**で人間的だ。ビルドは**検証優先**だ（アートの前に分岐をスパイクする）。そして全体が実在の状態機械へ**1:1で移植される**。この形——フック、能力マップ、レジストリ、計算、1つの画面、スキーマデータ、ビルド順序、移植——を、いかなる新しいコンセプトにもコピーすれば、Figmaビルダーとエンジニアが推測なしに実行できる、完全なコード実装前の実装設計に到達する。
