---
name: gherkin-notation
description: Gherkinを書く・読む・検査する際の共通基盤。Feature/Rule/Scenario、Given-When-Then、Scenario Outline/Examples、チェッカー実行方針を定義する。bdd-spec-clarifier・gherkin-spec-discovery・test-spec-from-gherkinから参照される。「Gherkinの書き方」「Gherkin記法ルール」「Feature/Scenarioの構造」「Gherkin検査」などの依頼時にも使う。
---

# Gherkin記法 共通ルール

Gherkin仕様を書く・読む・構造化・検査する際の共通基盤。
`bdd-spec-clarifier`、`gherkin-spec-discovery`、`test-spec-from-gherkin` はこのskillを参照する。

目的はきれいな文章を書くことではなく、仕様の意図を観測可能な振る舞いとして明文化すること。

BDD skill 群全体の役割分担と標準フローは [../README.md](../README.md) を参照する。

## Quick Start

Gherkin仕様を機械的に検査する場合は、同梱スクリプトを実行する。
構造違反は `error`、意味品質に近い指摘は `warning` として出力する。
標準ゲートでは `error` を修正必須、`warning` をレビュー対象として扱う。

`<SKILL_DIR>` はこのスキルが配置されているディレクトリ（配備先に応じて
`.claude/skills/bdd/gherkin-notation`、`.cursor/skills/bdd/gherkin-notation`、
`.agents/skills/bdd/gherkin-notation` 等）。実行時に実パスへ置き換える。

```bash
node <SKILL_DIR>/scripts/check.mjs
node <SKILL_DIR>/scripts/check.mjs docs/features/blogs-search/gherkin.md
node <SKILL_DIR>/scripts/check.mjs docs/features/
node <SKILL_DIR>/scripts/check.mjs --json
node <SKILL_DIR>/scripts/check.mjs --strict
node <SKILL_DIR>/scripts/check.mjs --help
```

既定では `docs/features/**/*.md` を検査する。
Markdown は `gherkin` または `feature` のコードフェンスだけを検査し、`.feature` ファイルはファイル全体をGherkinとして検査する。
`--strict` は warning も失敗扱いにしたい場合だけ使う。

## 核心原則

- 自然言語の要望をそのままGherkinに写さない
- 事実、仮説、未確定事項を分ける
- 1 Scenario は 1 つの観測可能な振る舞いだけを検証する
- UI文言や実装詳細ではなく、ユーザー行動とシステムの結果を書く
- 曖昧な仕様を勝手に確定しない。重要な不明点は質問または `未確定事項` に残す

## キーワード一覧

| キーワード | 役割 |
| --- | --- |
| `Feature` | 機能の高レベル説明。関連する Scenario をまとめる |
| `Rule` | 守るべき業務ルール。関連する Scenario をグループ化する |
| `Scenario` / `Example` | ビジネスルールの具体例。Given-When-Then のステップで構成 |
| `Given` | シナリオ開始前の前提条件・初期状態 |
| `When` | ユーザーまたは外部システムの操作・イベント |
| `Then` | 観測可能な期待結果 |
| `And` / `But` | 連続する Given / When / Then の追加 |
| `Background` | 複数 Scenario で共通する Given ステップ |
| `Scenario Outline` | パラメータ化された Scenario テンプレート |
| `Examples` | Scenario Outline のパラメータ値テーブル |
| `"""` / Doc Strings | 複数行テキストをステップに渡す |
| `\|` / Data Tables | 表形式データをステップに渡す |
| `@` / Tags | Feature や Scenario の分類・フィルタ |
| `#` / Comments | コメント（行頭のみ） |

詳細なキーワード解説は [references/gherkin-keywords.md](references/gherkin-keywords.md) を参照する。

## 基本構造

```gherkin
Feature: {対象機能}
  {ユーザー価値を1-2文で書く}

  Rule: {守るべき業務ルール}

    Scenario: {観測可能な振る舞い}
      Given {前提条件}
      And {追加の前提条件}
      When {ユーザーまたは外部システムの操作}
      Then {観測可能な結果}
      And {追加の結果}
```

### Scenario Outline + Examples

複数データで同じ振る舞いを検証する場合:

```gherkin
Scenario Outline: {振る舞い}
  Given {前提条件}
  When <input> を入力する
  Then <result> が表示される

  Examples:
    | input | result |
    | ...   | ...    |
```

## Given / When / Then の役割

| ステップ | 書くこと | 書かないこと |
| --- | --- | --- |
| `Given` | シナリオ開始前の状態、データ、認証・権限 | ユーザー操作、操作の結果 |
| `When` | 1つの操作またはイベント | 複数の独立した操作 |
| `Then` | ユーザーまたは外部システムから観測できる結果 | 実装手段、DB内部の状態 |

### 書き方の指針

- `Given` は過去形・状態表現で書く（例: 「ログイン済みである」「検索結果が0件である」）
- `When` は操作を1つに絞る（複数操作が必要なら Scenario を分割する）
- `Then` は観測可能な出力で書く（画面表示、通知、遷移、メッセージ）
- UIの細かい文言に依存しすぎない（意味が伝わる表現を優先する）
- Scenario名だけ読んでも仕様の意図が分かるようにする

## 構造化の手順

1. 対象機能を `Feature` にまとめる（ユーザー価値を1-2文で説明する）
2. 業務ルールごとに `Rule` で分ける
3. 各 Rule 配下に `Scenario` を置く（1 Scenario = 1 振る舞い）
4. 同じ振る舞いを複数データで検証する場合は `Scenario Outline` + `Examples` を使う
5. 共通の前提条件は `Background` でまとめる（4行を超える場合は高レベルなステップに昇格する）

## 解析ルール（読み取り時）

Gherkin仕様を読み取る際は、次の要素を抽出する。

- Feature名と目的（Feature直後の説明文）
- Rule（あれば）
- Scenario / Scenario Outline
- Examples（Scenario Outline 配下）
- Given の前提条件
- When の操作
- Then の期待結果
- 未確定事項、仮説、仕様リスク（周辺ドキュメントにあれば）

Scenario Outline は Examples の各行を個別ケースとして扱う。

## 書き方の品質チェック

出力前に以下を確認する。

- [ ] `Given` に操作結果を書いていない
- [ ] `When` が複数の独立した操作を含んでいない
- [ ] `Then` が実装手段ではなく観測可能な結果になっている
- [ ] UIの細かい文言に依存しすぎていない
- [ ] 同じ意味の Scenario が重複していない
- [ ] Scenario名だけ読んでも仕様の意図が分かる
- [ ] Feature がユーザー価値を表している
- [ ] Rule が業務ルール単位で分かれている
- [ ] Scenario が1振る舞い1検証になっている
- [ ] Given/When/Then が役割どおりに書かれている

## 参照

- BDD skill 群の全体像: [../README.md](../README.md)
- キーワード詳細: [references/gherkin-keywords.md](references/gherkin-keywords.md)
- 要件起点の仕様明確化: `bdd-spec-clarifier` skill
- 仕様洗い出し: `gherkin-spec-discovery` skill
- テスト仕様書変換: `test-spec-from-gherkin` skill
