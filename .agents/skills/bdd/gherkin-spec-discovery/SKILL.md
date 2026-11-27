---
name: gherkin-spec-discovery
description: プロダクトの画面URLを受け取り、実画面とコードからGherkin記法で仕様を洗い出す。Feature/Rule/Scenario、Given-When-Then、Scenario Outline、Examplesを使って受け入れ条件、正常系、異常系、境界値、未確定事項を整理し、docs/features/ にmdファイルとして保存する。「画面の仕様を洗い出して」「Gherkinで仕様化」「URLの画面仕様」などの依頼時に使う。
---

# Gherkin仕様洗い出し（画面URL起点）

指定されたプロダクトURLの画面を起点に、実画面・コード・既存仕様からGherkin仕様を洗い出す。
目的はきれいな文章を書くことではなく、仕様の穴、前提の飛躍、未確認の業務ルールを露出させること。

このskillの入口はプロダクト画面URLです。要件、Issue、バックログ、曖昧な実装依頼を起点に仕様を明確化する場合は `bdd-spec-clarifier` を使います。

## 必須入力

**プロダクトの画面URLは必須。** URLが渡されていない場合は、作業を開始せず先にURLを確認する。

受け付けるURL例:

- 本番: `https://www.tamusite.com/`
- ローカル: `http://localhost:3000/`
- 相対パス: `/ai-roi/`（このリポジトリの `constant/path.ts` と照合して解決する）

URLがこのプロダクト外の場合は、対象外として止める。

## 依存skill

Gherkinの構文、Feature/Rule/Scenario、Given-When-Then、Scenario Outline/Examples、検査方針は `gherkin-notation` skill に従う。
BDD skill 群の全体像は [../README.md](../README.md) を参照する。

## 核心原則

- 画面で観測できる事実と、コードから読み取れる振る舞いを分ける
- 事実、仮説、未確定事項を分ける
- 正常系だけで終わらせず、異常系、境界値、権限、状態遷移、重複操作を掘る
- Gherkinの書き方は `gherkin-notation` に寄せ、このskill内で独自ルールを増やさない
- 曖昧な仕様を勝手に確定しない。重要な不明点は質問または `未確定事項` に残す

## Quick Start

1. **画面URLを確認する**（未指定なら質問して止める）
2. **画面を調査する**（ブラウザ + コードベース）
3. ユーザー、目的、対象機能、状態、操作、期待結果を抽出する
4. 仕様観点で抜けを洗い出す
5. `gherkin-notation` に従って Gherkin に分解する
6. **`docs/features/` に md ファイルを作成する**
7. 保存後に `gherkin-notation` のチェッカーを実行し、`error` を修正する
8. 会話上にサマリー、作成ファイルパス、残った `warning` を返す

## ワークフロー

### Step 0: URLを検証する

次を確認する。

- URLが渡されているか
- パスがこのプロダクトのルートか（`constant/path.ts`、`app/` のルーティングと照合）
- ローカルURLの場合、dev server が起動しているか（未起動なら `pnpm dev` を起動してから再調査）

feature slug は URL パスから kebab-case で決める。

| URL パス            | feature slug      | 出力先                           |
| ------------------- | ----------------- | -------------------------------- |
| `/ai-roi/`          | `ai-roi`          | `docs/features/ai-roi/`          |
| `/ai-roi/settings/` | `ai-roi-settings` | `docs/features/ai-roi-settings/` |
| `/blogs/search/`    | `blogs-search`    | `docs/features/blogs-search/`    |

末尾スラッシュは除去し、空パス `/` は `home` とする。

### Step 1: 画面を調査する

**ブラウザ調査（必須）**

`cursor-ide-browser` MCP を使い、対象URLの画面仕様を網羅的に観測する。

1. `browser_navigate` で対象URLを開く
2. `browser_snapshot` でアクセシビリティツリーを取得する
3. 画面上の主要要素を洗い出す
   - 見出し、説明文、ラベル、ボタン、リンク、入力、タブ、モーダル、トースト
   - 一覧、空状態、ローディング、エラー表示
   - ナビゲーション、パンくず、戻る導線
4. 操作可能な要素は可能な範囲で操作し、遷移・表示変化・バリデーションを観測する
5. モーダル、ドロワー、タブ切替、フィルタ、ページネーションなど状態変化を追う
6. 必要なら `browser_take_screenshot` で視覚確認する

**コードベース調査（必須）**

URL パスから対応する実装を特定し、画面だけでは分からない振る舞いを補完する。

- `app/` の page / layout
- `features/` の関連コンポーネント
- API Route、Server Action、カスタムフック
- 既存の `docs/features/{slug}/` や Issue、要件メモ

ブラウザ観測とコード調査の結果を突合し、矛盾があれば `未確定事項` に残す。

### Step 2: 入力を正規化する

次を抜き出す。

- **対象URL**: 調査した画面URL
- **対象機能**: 何の仕様か
- **画面構成**: セクション、主要UI、導線
- **ユーザー/アクター**: 誰が使うか、誰が影響を受けるか
- **目的**: 何を達成したいか
- **操作**: ユーザーまたは外部システムが何をするか
- **状態**: 事前条件、データ状態、認証状態、権限
- **期待結果**: 画面表示、保存結果、通知、遷移、エラー、ログなど
- **制約**: 仕様、技術、セキュリティ、アクセシビリティ、運用ルール

書かれていない内容は `仮説` または `未確定事項` に分離する。

### Step 3: 仕様観点を洗い出す

最低限、以下の観点を確認する。

| 観点         | 確認すること                                         |
| ------------ | ---------------------------------------------------- |
| 正常系       | 期待どおりに完了する主要フロー                       |
| 異常系       | 入力不正、権限不足、データなし、通信失敗、競合       |
| 境界値       | 最小/最大、空文字、長文、0件/1件/複数件              |
| 状態遷移     | before/after、再実行、キャンセル、戻る、リロード     |
| 権限         | 未ログイン、一般ユーザー、管理者、所有者/非所有者    |
| データ整合性 | 重複、削除済み、古いデータ、同時更新                 |
| UI状態       | loading、empty、error、success、disabled             |
| 非機能       | パフォーマンス、アクセシビリティ、セキュリティ、監査 |

画面調査で見つかった UI 要素ごとに、上記観点が欠けていないか確認する。

### Step 4: Gherkinに分解する

`gherkin-notation` skill を参照し、Feature / Rule / Scenario / Scenario Outline / Examples に分解する。
このskillでは Gherkin 構文を再定義しない。

- 画面で観測した事実は `Given` や `Then` の根拠として使う
- コードから読み取った振る舞いは、観測事実と分けて `仮説` または `未確定事項` に残す
- 同じ振る舞いを複数データで確認する場合は `Scenario Outline` と `Examples` を使う
- Gherkin本文は `gherkin.md` の `gherkin` コードフェンス内に保存する

### Step 5: `docs/features/` に保存する

**ファイル作成は必須。** 会話への出力だけで終わらせない。

出力先:

```text
docs/features/{feature-slug}/
  README.md      # 仕様サマリー、対象URL、画面構成、前提、観点、未確定、リスク
  gherkin.md     # Gherkin仕様全文
  ui-inventory.md # 画面調査で見つけたUI要素・導線・状態の一覧
```

#### `README.md` テンプレート

```markdown
# {機能名}

## 対象URL

- {調査したURL}

## 仕様サマリー

- 対象機能:
- 主なアクター:
- 目的:

## 画面構成

- {セクション名}: {役割}

## 前提

- 確定:
- 仮説:

## 洗い出した観点

- 正常系:
- 異常系:
- 境界値:
- 権限:
- 状態遷移:

## 未確定事項

- ...

## 仕様上のリスク

- ...

## 関連ファイル

- {app/...}
- {features/...}
```

#### `gherkin.md` テンプレート

````markdown
# Gherkin仕様: {機能名}

対象URL: {調査したURL}

```gherkin
Feature: ...
```
````

#### `ui-inventory.md` テンプレート

```markdown
# UIインベントリ: {機能名}

対象URL: {調査したURL}

## 画面要素

| 種別 | 名称/ラベル | 操作 | 遷移/結果 | 備考 |
| --- | --- | --- | --- | --- |

## 導線

- {起点} -> {操作} -> {到達先}

## 観測したUI状態

- loading:
- empty:
- error:
- success:
- disabled:
````

既存の `docs/features/{feature-slug}/` がある場合は上書き更新する。更新日と調査URLを README に明記する。

### Step 6: Gherkinを検査する

`docs/features/{feature-slug}/gherkin.md` を保存した後、プロジェクトルートから次を実行する。

```bash
node <SKILL_DIR>/../gherkin-notation/scripts/check.mjs docs/features/{feature-slug}/gherkin.md
```

`error` は同じ作業内で修正する。
`warning` はレビュー対象として会話への返却に含めるが、今回の標準ゲートでは失敗扱いにしない。

## 会話への返却

ファイル作成後、会話上では次を短く返す。

- 対象URL
- 作成/更新したファイルパス
- 仕様サマリー（3-5行）
- 未確定事項の要点
- Gherkinチェッカーの `error` 件数と残った `warning` の要点
- 追加調査が必要な画面状態があればその旨

## 質問が必要なサイン

次のいずれかに当てはまる場合は、先に質問する。

- **画面URLが未指定**
- 画面URLにアクセスできない（dev server 未起動、認証不足、404）
- 対象ユーザーが特定できない
- 成功条件が観測可能な結果として書けない
- 権限や認証が関わるがルールがない
- データ保存、外部API、課金、個人情報など失敗時の影響が大きい
- 複数の業務ルールが衝突している

ただし、軽微な不足は質問で止めず、仮説を明示して仕様案を出す。

## 品質チェックリスト

- [ ] 画面URLを受け取り、実画面を調査した
- [ ] 対応するコードベースを調査した
- [ ] `gherkin-notation` に従って Gherkin を作成した
- [ ] Gherkinチェッカーを実行し、`error` を0件にした
- [ ] 正常系、異常系、境界値、権限、状態遷移を検討している
- [ ] 未確定事項が隠されず明示されている
- [ ] `docs/features/{feature-slug}/README.md` を作成した
- [ ] `docs/features/{feature-slug}/gherkin.md` を作成した
- [ ] `docs/features/{feature-slug}/ui-inventory.md` を作成した
- [ ] 実装者とテスターが同じ仕様を読んで同じ期待結果を導ける
