# BDD Skill Suite

`.cursor/skills/bdd/` は、BDD を使ってプロダクトの振る舞いを仕様化し、検証設計へつなげるための skill 群です。

目的は Gherkin をきれいに書くことではありません。要件、実画面、既存仕様から「何を満たせば正しいのか」を明確にし、実装者と QA が同じ期待結果を導ける状態を作ることです。

## Skill の責務

| Skill | 入口 | 主な責務 | 主な出力 |
| --- | --- | --- | --- |
| `gherkin-notation` | Gherkin の作成・読解・検査 | Gherkin 構文、Feature/Rule/Scenario、Given-When-Then、検査コマンドを定義する | ルール参照、チェッカー実行結果 |
| `bdd-spec-clarifier` | 要件、Issue、バックログ、曖昧な実装依頼 | 実装前に受け入れ条件、未決定事項、スコープ、テスト層の高レベル分類を整理する | 受け入れシナリオ、意思決定リスト |
| `gherkin-spec-discovery` | プロダクト画面 URL | 実画面とコードから UI・導線・状態を観測し、Gherkin 仕様として保存する | `README.md`, `gherkin.md`, `ui-inventory.md` |
| `test-spec-from-gherkin` | 検査済み Gherkin | Scenario をテストケース、テスト種別、自動化可否、優先度へ変換する | テスト仕様書 |

## 依存関係

`gherkin-notation` を Gherkin 構文・品質基準・検査コマンドの唯一の基盤にします。

```text
gherkin-notation
  -> bdd-spec-clarifier
  -> gherkin-spec-discovery
  -> test-spec-from-gherkin
```

`test-spec-from-gherkin` は、`gherkin-notation` のチェッカーで `error` がない Gherkin を入力として扱います。

## 標準フロー

### 要件・Issue 起点

1. `bdd-spec-clarifier` で、意図された振る舞い、受け入れシナリオ、未決定事項、スコープを整理する。
2. Gherkin を書く場合は `gherkin-notation` に従う。
3. 仕様として保存する必要がある場合は、保存後にチェッカーを実行する。
4. テスト仕様書が必要な場合は、`test-spec-from-gherkin` に渡す。

### 画面 URL 起点

1. `gherkin-spec-discovery` で対象 URL、実画面、コード、既存仕様を調査する。
2. `docs/features/{slug}/README.md`, `gherkin.md`, `ui-inventory.md` を作成または更新する。
3. 保存後に `gherkin-notation` のチェッカーを実行する。
4. `error` がある場合は同じ作業内で修正する。
5. テスト仕様書が必要な場合は、`test-spec-from-gherkin` で `docs/features/{slug}/test-spec.md` を作る。

### 既存 Gherkin 起点

1. 入力ファイルまたは貼り付けられた Gherkin を読む。
2. チェッカーで `error` がないことを確認する。
3. `test-spec-from-gherkin` でテスト仕様書へ変換する。
4. 保存する場合は、同じ feature ディレクトリの `test-spec.md` を標準にする。

## 成果物の保存先

画面 URL 起点の仕様は、次の構成を標準にします。

```text
docs/features/{slug}/
  README.md       # 仕様サマリー、対象URL、画面構成、前提、未確定事項、リスク
  gherkin.md      # Gherkin仕様全文
  ui-inventory.md # 画面調査で見つけたUI要素・導線・状態
  test-spec.md    # Gherkinから変換したテスト仕様書
```

## 検査方針

Gherkin 仕様を保存または更新したら、プロジェクトルートから次を実行します。

```bash
node .cursor/skills/bdd/gherkin-notation/scripts/check.mjs <path>
```

- `error`: 修正必須。同じ作業内で解消する。
- `warning`: レビュー対象。今回の標準ゲートでは失敗扱いにしない。
- `--strict`: warning も失敗扱いにしたい場合だけ使う。

`package.json` に BDD 用 script は追加しません。標準コマンドは `node .cursor/skills/bdd/gherkin-notation/scripts/check.mjs <path>` です。
