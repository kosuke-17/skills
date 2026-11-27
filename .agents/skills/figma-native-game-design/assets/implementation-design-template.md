# コード実装前の実装設計 — <FILL: ゲームタイトル>

**テンプレート。** このファイルをコピーし、すべての `<FILL: ...>` を置き換え、すべての表を埋めてから、`> _Guidance:_` で始まる行をすべて削除する。残るものが、誰かがコードを書き始める直前に Figma ビルダーとソフトウェアエンジニアに渡す、完全で曖昧さのない仕様である。設計のみ — 実行可能なプロダクションコードは書かない。ごく小さな説明用スニペットには `illustrative — not final code` とラベルを付ける。

> _Guidance:_ これを埋める間、エンジンの事実を視野に入れておくこと — Figma プロトタイプは決定論的な状態機械（有限状態機械）である（メモリ = 変数、ロジック = IF/ELSE 条件分岐の上から下への順序付きスタック、ビュー = Change To で切り替えるコンポーネントバリアント）。ネストなし、else-if なし、配列／ループ／関数なし、ランダムなし、ドロップゾーンのヒットテストなし、オーディオなし（動画のみ）、システムクロックなし、セッションをまたぐセーブなし。すべてを状態 + 遷移としてモデル化すれば、構成上ビルド可能になる。

---

## 目次

1. [マストヘッドとメタデータ](#1-マストヘッドとメタデータ)
2. [コンセプトとピッチ](#2-コンセプトとピッチ)
3. [デザインの柱](#3-デザインの柱)
4. [制約をメカニクスにするテーゼ](#4-制約をメカニクスにするテーゼ)
5. [プレイヤー体験とコアループ](#5-プレイヤー体験とコアループ)
6. [コンテンツと世界モデル](#6-コンテンツと世界モデル)
7. [スクリーンインベントリとワイヤーフレーム](#7-スクリーンインベントリとワイヤーフレーム)
8. [変数レジストリ](#8-変数レジストリ唯一の信頼できる情報源)
9. [状態モデルと遷移テーブル](#9-状態モデルと遷移テーブル)
10. [インタラクション仕様（Trigger → Condition → Action）](#10-インタラクション仕様trigger--condition--action)
11. [多分岐の仕様（フラットにスタックした条件分岐）](#11-多分岐の仕様フラットにスタックした条件分岐)
12. [コンポーネントとバリアントのインベントリ](#12-コンポーネントとバリアントのインベントリ)
13. [テーマと variable modes](#13-テーマと-variable-modes)
14. [コンテンツスキーマ（擬似 JSON）](#14-コンテンツスキーマ擬似-json)
15. [バランスとチューニングの表](#15-バランスとチューニングの表)
16. [ビルド仕様とシーケンシング](#16-ビルド仕様とシーケンシング)
17. [リスクレジスター](#17-リスクレジスター)
18. [意思決定ログ](#18-意思決定ログ)
19. [ポータビリティ — コード状態のマッピング](#19-ポータビリティ--コード状態のマッピング)
20. [アクセシビリティと人間的な設計](#20-アクセシビリティと人間的な設計)
21. [未解決の問いとスコープ外](#21-未解決の問いとスコープ外)

---

## 1. マストヘッドとメタデータ

このドキュメントを手に取った誰もが、何を・誰が・いつ、を分かるように識別する。

| フィールド | 値 |
|---|---|
| 作業タイトル | <FILL: title> |
| 一行のジャンル | <FILL: 例: 穏やかなノーフェイルのナラティブパズル> |
| 作者 | <FILL: 氏名> |
| バージョン / 日付 | <FILL: v0.1 — YYYY-MM-DD> |
| 対象の Figma プラン | <FILL: Starter / Pro / Org — 動画には有料プランが必要> |
| セッションモデル | 単一の連続したプレイセッション — **セッションをまたぐセーブは存在しない** |
| ステータス | <FILL: draft / review / frozen-for-build> |

---

## 2. コンセプトとピッチ

体験全体をひと息で、続けて一段落で述べる。

- **ログライン:** <FILL: 一文 — プレイヤーが誰で、何をし、なぜそれが重要か>
- **ファンタジー:** <FILL: プレイヤーが買っている感覚>
- **エレベーターパラグラフ:** <FILL: ログラインをループとペイオフへ展開する3〜5文>

> _Guidance（例、削除する）:_ THE RESTORER — 見習いの修復師が、壊れたグラフィックデザインのプロパティを4つのツール（Realign, Reweave, Recolor, Recall）で直すことで、損傷した形見（「vestiges」）を修復する。選択が隠された三軸の哲学メーターに反映され、4つのエンディングのうち1つを形作る。

---

## 3. デザインの柱

3〜5個の中核をなす約束。以降のすべての意思決定はいずれかに奉仕しなければならない。

| # | 柱 | 意味 | 禁じるもの |
|---|---|---|---|
| 1 | <FILL: pillar> | <FILL: definition> | <FILL: anti-goal> |
| 2 | <FILL: pillar> | <FILL: definition> | <FILL: anti-goal> |
| 3 | <FILL: pillar> | <FILL: definition> | <FILL: anti-goal> |

---

## 4. 制約をメカニクスにするテーゼ

意図的にゲームのアイデンティティに変えている Figma の制限を挙げる — これが設計の背骨である。

| Figma の制約 | このゲームがそれをどうメカニクスに変えるか |
|---|---|
| ドロップゾーンのヒットテストなし | <FILL: 例: ドラッグでターゲットへ運ぶ代わりに、選択肢を Set する多肢選択ボタンを使う> |
| 真の乱数なし | <FILL: 例: 決定論的にオーサリングしたコンテンツ。カウンター + 剰余による擬似的なバリエーション> |
| オーディオなし（動画のみ） | <FILL: 音なしで体験を完結させる方法、またはコアパス外の動画にオーディオを乗せる方法> |
| セッションをまたぐセーブなし | <FILL: 1回の連続した着席としてランをどう満足のいくものに保つか> |
| IF/ELSE のみ、ネストなし | <FILL: どの意思決定がフラットにスタックした条件分岐になるか> |
| Figma 固有のアフォーダンス | <FILL: 活用するマルチプレイヤーカーソル / カーソルチャット / 永続的なコメント / スクラブ可能なバージョン履歴があれば> |

---

## 5. プレイヤー体験とコアループ

刻々のループとセッションのアークを記述する。

- **コアループ（1反復）:** <FILL: 知覚 → 決定 → 行動 → フィードバック → 進行>
- **セッションの形:** <FILL: オンボーディング → 複雑さの上昇 → フィナーレ、おおよその長さ>
- **勝利 / 解決条件:** <FILL: 何がランを終わらせるか。柱に従いハードフェイルなしに保つ>
- **失敗への姿勢:** <FILL: プレイヤーを罰することなく後退をどう扱うか>

```
[ ASCII loop diagram ]
<FILL: sketch the loop, e.g. >
   +-----------+     +----------+     +-----------+
   |  present  | --> |  player  | --> |  feedback |
   |  problem  |     |  acts    |     |  + update |
   +-----------+     +----------+     +-----------+
        ^                                   |
        +------------ next beat <-----------+
```

---

## 6. コンテンツと世界モデル

ゲームの名詞（エンティティ）と、それぞれいくつリリースするかを列挙する。

| エンティティ | v1 での数 | 主要な属性 | 補足 |
|---|---|---|---|
| <FILL: 例: level / vestige> | <FILL: n> | <FILL: id, title, difficulty…> | <FILL:> |
| <FILL: 例: tool> | <FILL: n> | <FILL:> | <FILL:> |
| <FILL: 例: ending> | <FILL: n> | <FILL:> | <FILL:> |

- **コンテンツは決定論的にオーサリングされているか?** <FILL: yes/no — yes でなければならない。擬似的なバリエーションをどこでどう偽装するか記す>
- **ナラティブの背骨（あれば）:** <FILL: コンテンツを貫く一本の線>

---

## 7. スクリーンインベントリとワイヤーフレーム

すべての個別のスクリーン／フレームを列挙し、中核をなすものを ASCII で描く。

| スクリーン id | 目的 | どこから到達するか | 主要な要素 | 使用するバリアント |
|---|---|---|---|---|
| <FILL: screen_title> | <FILL:> | <FILL: entry trigger> | <FILL:> | <FILL:> |
| <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

```
[ ASCII wireframe — <FILL: screen name> ]
+--------------------------------------------------+
| <FILL: header / meter / title>                   |
|                                                  |
|   +------------------+   +-------------------+    |
|   | <FILL: work area>|   | <FILL: tool tray> |    |
|   +------------------+   +-------------------+    |
|                                                  |
| <FILL: footer / progress / controls>             |
+--------------------------------------------------+
```

---

## 8. 変数レジストリ（唯一の信頼できる情報源）

すべての変数の権威あるリスト。ここで一度だけオーサリングし、Figma variables、コンテンツ JSON スキーマ（§14）、コードの状態形状（§19）へ 1:1 でミラーする。

> _Guidance:_ snake_case。プレフィックスでグループ化する — グローバルメーター `meter_*`（またはドメイン名）、進行（`current_level`, `level_unlocked_NN`, `level_done_NN`）、レベルごとの状態 `levelNN_*`（例: `level01_stage`, `level01_step_done`）、UI 状態 `ui_*`、設定 `setting_*`、オンデマンドで再計算される計算値／導出値 `calc_*` / `dominant_*`。Boolean = フラグ／ゲート、Number = カウンター／メーター／オフセット、String = 選ばれた分岐 id と計算されたカテゴリ、Color = テーマ化可能な fill。セッションを越えた永続性はない。

| 変数名 | 型 | グループ | 初期値 | 許容値 / 範囲 | 書き込み元（trigger/action） | 読み取り元 | 目的 |
|---|---|---|---|---|---|---|---|
| <FILL: 例: current_level> | Number | progression | <FILL: 1> | <FILL: 1..N> | <FILL:> | <FILL:> | <FILL:> |
| <FILL: 例: phil_purist> | Number | meter | <FILL: 0> | <FILL: 0..N> | <FILL:> | dominant_* calc | 隠された哲学の軸 |
| <FILL: 例: dominant_philosophy> | String | derived | "undecided" | "purist"/"romantic"/"pragmatist"/"undecided" | recompute stack (§11) | <FILL:> | 計算された首位 |
| <FILL: 例: state_index> | Number | level (shared scratch) | <FILL: 0> | <FILL: 0..k> | <FILL:> | variant Change To | 循環するコンポーネント状態。レベル入場時にリセット |
| <FILL: 例: offset_x> | Number | level (shared scratch) | <FILL: 0> | <FILL: min..max> | Realign nudge | snap check | 位置のずれ。レベル入場時にリセット |
| <FILL: 例: ui_panel_open> | Boolean | ui | false | true/false | <FILL:> | <FILL:> | パネルのゲート |
| <FILL: 例: setting_reduce_motion> | Boolean | setting | false | true/false | <FILL:> | <FILL:> | アクセシビリティ |
| <FILL: 例: theme_accent> | Color | theme | <FILL: hex> | <FILL: palette> | <FILL:> | fill binding | テーマ化可能な fill |

---

## 9. 状態モデルと遷移テーブル

ステートフルな各スクリーン／エンティティの有限状態と、それらの間の遷移を定義する。

**状態機械: `<FILL: machine name, e.g. level flow>`**

| 遷移元の状態 | イベント / トリガー | ガード（IF 式、フラット） | 遷移先の状態 | 副作用アクション（順序付き） |
|---|---|---|---|---|
| <FILL:> | <FILL:> | <FILL: 例: level01_step_done == true> | <FILL:> | <FILL:> |
| <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

- **ガードのスタイルの注意:** 条件は `== != > < >= <=` と `and` / `or` のみを使う単一のフラットな式 — ネストなし、else-if なし。
- **状態の格納先:** <FILL: この状態機械の状態を保持する変数>

---

## 10. インタラクション仕様（Trigger → Condition → Action）

すべてのインタラクティブ要素を、網羅的に。スタックしたアクション1つにつき1行を、実行順に書く — プロトタイプは各トリガーでスタックを上から下へ実行する。

> _Guidance:_ 利用可能なトリガー: On Click/Tap, On Drag（方向／連続値のみ — ドロップターゲットなし）, While Hovering, Mouse Enter/Leave, While Pressing, Mouse Up/Down, After Delay, Key/Gamepad, On Media。条件分岐は IF/ELSE のみでネスト不可。代わりに独立した条件分岐をスタックする。Set Variable はリテラルまたは式を代入できる。

**要素: `<FILL: element / node name>`（スクリーン: `<FILL: screen id>`）**

| 順序 | Trigger | Condition（IF、フラット — 空欄 = 無条件） | TRUE の場合のアクション（順序付き） | FALSE / ELSE の場合のアクション（順序付き） | 補足 |
|---|---|---|---|---|---|
| 1 | <FILL: On Click> | <FILL: or blank> | <FILL: Set var / Change To / Navigate> | <FILL: or —> | <FILL:> |
| 2 | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |
| 3 | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

> _Guidance:_ この要素ブロックをインタラクティブなノードごとに複製する。ドラッグ「ナッジ」の場合は、On Drag の方向と、正確な `Set offset_x = offset_x + <step>`（または `-`）に加えて、後方にスタックした IF としてスナップチェックを指定する。

---

## 11. 多分岐の仕様（フラットにスタックした条件分岐）

3つ以上の結果を持つあらゆる意思決定。Figma には else-if もネストもないので、すべての多分岐は**デフォルトを Set した後に、互いに排他的なスタックした IF 条件分岐が続く**形になり、上から下へ評価される。

**分岐: `<FILL: 例: compute dominant_philosophy>` — trigger: `<FILL:>`**

| 順序 | アクション | Condition（IF、フラット） | 結果 |
|---|---|---|---|
| 0 | Set default | — | `<FILL: dominant_philosophy = "undecided">` |
| 1 | Conditional Set | `<FILL: phil_purist > phil_romantic and phil_purist > phil_pragmatist>` | `<FILL: dominant_philosophy = "purist">` |
| 2 | Conditional Set | `<FILL: phil_romantic > phil_purist and phil_romantic > phil_pragmatist>` | `<FILL: dominant_philosophy = "romantic">` |
| 3 | Conditional Set | `<FILL: phil_pragmatist > phil_purist and phil_pragmatist > phil_romantic>` | `<FILL: dominant_philosophy = "pragmatist">` |

- **同点の扱い:** <FILL: どの条件が同点で勝つか、または同点でデフォルトが保たれる仕組みを述べる。順序が結果を壊せないよう、分岐が互いに排他的であることを保証する>
- **アンチパターンのチェック:** どの分岐もネストされた条件分岐や else-if に依存していないことを確認する — していたらフラット化する。

---

## 12. コンポーネントとバリアントのインベントリ

Change To で状態を切り替えるすべてのコンポーネントと、そのバリアントセット。

| コンポーネント | バリアントプロパティ | バリアント値 | 駆動する変数 | Change-To トリガー | Smart Animate? |
|---|---|---|---|---|---|
| <FILL:> | <FILL: 例: state> | <FILL: v0 / v1 / v2> | <FILL: state_index> | <FILL:> | <FILL: yes/no> |
| <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

- **state-index → バリアントのマップ:** <FILL: 例: 0→"broken", 1→"partial", 2→"whole"。+1 してラップする循環ルールに注意>

---

## 13. テーマと variable modes

ゲームが自身を再スキンする場合、collection の modes と各 mode が公開するものを定義する。

| Collection | Mode | 公開するもの（variables → values） | 選択される条件 |
|---|---|---|---|
| <FILL:> | <FILL: 例: default> | <FILL: theme_accent = …> | <FILL: condition> |
| <FILL:> | <FILL: 例: dominant-purist> | <FILL:> | <FILL: dominant_philosophy == "purist"> |

- **modes を使わない?** <FILL: "N/A" と記してこのセクションを削除する>

---

## 14. コンテンツスキーマ（擬似 JSON）

オーサリングされたコンテンツの型付きの形状 — 後で実データファイルからロードするのと同じフィールド。`illustrative — not final code`。

```jsonc
// illustrative — not final code
{
  "levels": [
    {
      "id": "<FILL: level01>",
      "title": "<FILL:>",
      "difficulty": <FILL: 1>,
      "steps": [
        {
          "tool": "<FILL: Realign|Reweave|Recolor|Recall>",
          "target": { "<FILL: offset_x>": <FILL: 0>, "<FILL: offset_y>": <FILL: 0> },
          "snap_threshold": <FILL: number>,
          "choices": ["<FILL: option A>", "<FILL: option B>"],
          "meter_effects": { "phil_purist": <FILL: 0>, "phil_romantic": <FILL: 0>, "phil_pragmatist": <FILL: 0> }
        }
      ]
    }
  ],
  "endings": [
    { "id": "<FILL:>", "for_dominant": "<FILL: purist|romantic|pragmatist|undecided>", "text": "<FILL:>" }
  ]
}
```

> _Guidance:_ ここのすべてのフィールドは、§8 の変数、またはオーサリングされたコピーに対応しなければならない。プロトタイプエンジン自体には配列も関数も存在しない — このスキーマは人間／オーサリング／コードのビューであり、Figma では各具体値が変数または静的なテキストプロパティになる。

---

## 15. バランスとチューニングの表

デザイナーが構造に触れずに調整したくなるすべての数値。

| パラメータ | 裏付ける変数 | 現在の値 | 範囲（min–max） | 影響するもの | チューニングの注意 |
|---|---|---|---|---|---|
| <FILL: snap threshold> | <FILL: —> | <FILL:> | <FILL:> | <FILL: Realign の許容度の感触> | <FILL:> |
| <FILL: meter step per choice> | <FILL: phil_*> | <FILL:> | <FILL:> | <FILL: エンディングの感度> | <FILL:> |
| <FILL: nudge step> | <FILL: offset_x/y delta> | <FILL:> | <FILL:> | <FILL: ドラッグの感触> | <FILL:> |

---

## 16. ビルド仕様とシーケンシング

Figma ビルダーがこれを組み立てる順序。検証優先。

### 16.1 検証優先のスパイクチェックリスト

コンテンツを作る**前に**これを行う。最もリスクの高いプリミティブ — 通常は多分岐のフラット条件分岐 — が実際に動くことを証明する、小さな使い捨てフレームを作る。

- [ ] 最もリスクの高いメカニクスに必要な §8 の最小限の変数を持つ、使い捨てフレームを作る。
- [ ] `<FILL: 最もリスクの高いプリミティブ — 例: §11 のフラットにスタックした条件分岐の多分岐>` をエンドツーエンドで実装する。
- [ ] スタックした IF 条件分岐が上から下へ評価され、正しい勝者を生むことを確認する（各分岐 + 同点をテストする）。
- [ ] Change To が駆動する変数から正しいバリアントを切り替えることを確認する。
- [ ] Set Variable の式（`+ - * /`, 文字列 `+`, `and`/`or`）が書いたとおりに振る舞うことを確認する。
- [ ] コミットする前に、公式ドキュメントに対して現在の Figma の能力を再検証する — エンジンは進化する。未リリースの式機能に依存しない。
- [ ] 証明できたらスパイクを削除する（または脇に置く）。それからコンテンツを作る。

### 16.2 ビルド順序

| ステップ | 成果物 | 依存 | 完了条件 |
|---|---|---|---|
| 1 | Variable collections + 初期値（§8） | — | <FILL:> |
| 2 | スパイクの証明（§16.1） | 1 | <FILL:> |
| 3 | ベースコンポーネント + バリアント（§12） | 1 | <FILL:> |
| 4 | 1つのバーティカルスライスのレベルをエンドツーエンドで配線 | 2,3 | <FILL:> |
| 5 | 残りのコンテンツを決定論的にオーサリング | 4 | <FILL:> |
| 6 | フィナーレ / 分岐の解決（§11） | 4 | <FILL:> |
| 7 | テーマ、磨き込み、アクセシビリティパス | 5,6 | <FILL:> |

---

## 17. リスクレジスター

ビルドや体験を壊しうるものと、それぞれのスパイク／緩和策を追跡する。

| ID | リスク | カテゴリ（engine / design / content / scope） | 可能性（L/M/H） | 影響（L/M/H） | スパイク / 緩和策 | オーナー | ステータス |
|---|---|---|---|---|---|---|---|
| R1 | <FILL: 例: 多分岐の順序を誤る> | engine | <FILL:> | <FILL:> | <FILL: §16.1 のスパイク> | <FILL:> | <FILL: open> |
| R2 | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

---

## 18. 意思決定ログ

不可逆または議論を呼んだ選択を記録し、未来の自分がなぜそうしたかを分かるようにする。

| ID | 日付 | 決定 | 文脈 / 理由 | 検討した代替案 | 帰結 | ステータス |
|---|---|---|---|---|---|---|
| D1 | <FILL: YYYY-MM-DD> | <FILL: 例: ドラッグ&ドロップの代わりに選択肢ボタン> | <FILL: Figma にはドロップゾーン検出がない> | <FILL: ドラッグでターゲットへ> | <FILL:> | <FILL: accepted> |
| D2 | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> | <FILL:> |

---

## 19. ポータビリティ — コード状態のマッピング

設計が後で本物の状態機械（例: XState）へ 1:1 で移植できることを示す。§8 をミラーする。

| Figma variable | 型 | コードの状態フィールド | エンジニアへの注記 |
|---|---|---|---|
| <FILL: current_level> | Number | <FILL: state.currentLevel> | <FILL:> |
| <FILL: dominant_philosophy> | String | <FILL: derived selector> | 保存せず、再計算する |
| <FILL:> | <FILL:> | <FILL:> | <FILL:> |

- **状態機械のアウトライン:** <FILL: §9/§10 の表がコードでなる状態／イベントを挙げる>

---

## 20. アクセシビリティと人間的な設計

ハードフェイルなし。プレイヤーを尊重する。設計がどう人間的で到達可能なままかを記す。

- **ノーフェイルの姿勢:** <FILL: 後退からどう回復するか>
- **モーション:** <FILL: `setting_reduce_motion` を尊重する。設定時は Smart Animate をオフに>
- **判読性 / コントラスト / ターゲットサイズ:** <FILL:>
- **オーディオの注記:** エンジンには単体のオーディオがない — 意味を音でゲートしない。動画はコアパスから外しておく。
- **マルチプレイヤーのエチケット（使う場合）:** <FILL: カーソルチャットは公開され一時的、コメントは永続する — それに応じて設計する>

---

## 21. 未解決の問いとスコープ外

未決のものと、意図的に作らないものを囲って、ドキュメントを締めくくる。

**未解決の問い**

- [ ] <FILL: 未解決の問い + 誰が決めるか>
- [ ] <FILL:>

**v1 のスコープ外**

- <FILL: 明示的に除外する機能>
- <FILL:>
