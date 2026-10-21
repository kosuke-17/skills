# Railsでの適用条件と反証

原則T01–T10をRailsへ適用するための編集例。全項目の機械的な実施や特定の設計方式を強制しない。DB、Rails、adapter、job backend、デプロイ方式で結論が変わる場合は実環境の根拠を優先する。

## 変更に応じた確認表

| 領域・適用条件 | 必要な証拠・確認 | 反証／断定を避ける条件 |
|---|---|---|
| API・例外・nil：戻り値や呼出契約の変更 | 実際のcallee、戻り値型、nil/false/例外の条件、全caller、rescue | 入口で排除済み、共通処理で例外を適切に処理済み |
| 保存処理：save/update/bang版等の変更 | validation失敗経路、戻り値の利用、副作用、callbackの実行順 | bang版を常に正解としない。期待する業務応答が不明なら仕様確認 |
| DB・transaction：複数更新や制約変更 | 守るべき技術契約、接続・transaction範囲、rollback経路、外部副作用 | 複数saveを見ただけでatomic必須としない。業務整合性の要求違反なら仕様レビュー |
| 並行処理：共有状態・重複実行 | 実際の同時実行やretry設定、2処理の順序、既存ロック・制約・冪等キー | 二重実行可能性だけでバグとしない。二重登録の可否は仕様確認 |
| Job・callback：非同期化や送信変更 | enqueue時点、commitとの関係、backend、再試行、破棄、外部API契約 | after_commitやtransactional enqueueの有無を確認。全構成へ単一の処方を強制しない |
| 認証・認可の機構：入口やscope変更 | session/token処理、共通filter、policy、tenant/cache境界、直接呼出経路 | controller内の認可記述不在だけで欠陥としない。誰に何を許すかは仕様レビュー |
| 入力と出力：query、HTML、file、URL等の変更 | 攻撃者が制御できる入力、変換・検証、危険な到達先、既存のescape/parameterization | 危険APIの名前だけで攻撃成立としない。機密値を再掲して証明しない |
| 性能：集合取得・ループ・検索 | 実際のcaller、preload、SQL数、件数上限、index、query plan、メモリ | includes不在だけでN+1としない。実行結果なしに遅延値・本番件数を断定しない |
| Cache：key・TTL・invalidate変更 | キーに含む次元、共有範囲、無効化、公開/非公開データ、並行読取 | 想像した機密性や鮮度要件で断定しない。確定した境界・契約を示す |
| Migration：列・index・制約・data変更 | 既存データ、DDLとDB版、ロック、rollback方針、旧新アプリ共存、backfill | デプロイ方式不明のまま停止時間を断定しない。全migrationに同じ段階手順を要求しない |
| 設計・保守性：責務や依存の変更 | 明示規約と適用パス、具体的な変更波及、循環依存、誤用経路、重複した規則 | 行数や好みだけでservice化・抽象化を強制しない。既存慣習は絶対規則ではない |
| テスト：公開契約・分岐変更 | 既存テストが故障を検出するか、assertion、mockの境界、実DB差、flakiness | 新しいtestファイルなし＝欠陥としない。テスト追加そのものを目的にしない |

## 具体的な対照例

### 1. nilの到達を示す（T02・T04・T05）

- 適用：`lookup`の結果へメソッド呼出を追加した。
- 必要証拠：`lookup`がある到達可能な条件でnilを返し、前段のガードや後段のハンドラでも処理されないこと。
- 不適切：「nilになるかもしれないので全部safe navigationにする」。
- 適切：その入力→nil→呼出失敗の経路と変更行を示す。必要な戻り値契約に合わせて分岐や例外処理を提案する。
- 理由：故障の証明と望ましい業務上の応答は別。任意の404や空配列を正しい仕様として押し付けない。

### 2. N+1の反証を先に調べる（T02・T05・T08）

- 適用：serializerやviewのループ内で関連を読む。
- 必要証拠：実際のrelationを生成するscope、callerのpreload、関連のロード状態、必要ならSQL計測。
- 不適切：「このファイルにincludesがないのでN+1」。
- 適切・反証あり：callerで関連がpreload済みなら撤回する。
- 適切・問題あり：1回の集合取得に加え各要素ごとのqueryが発生する経路を示す。件数上限・頻度が不明なら性能影響の大きさを限定して述べる。
- 理由：実行経路を確認すると誤検出を抑えられる。query数と応答時間を同一視しない。

### 3. 再試行と二重実行（T04・T05）

- 適用：Jobがretry可能な外部操作を行う。
- 必要証拠：retryされる条件、外部APIの契約、既存の冪等化、重複時の実際の結果。
- 不適切：「retryがあるので二重通知バグ。必ず冪等化する」。
- 適切：通知の許容回数が不明なら仕様確認。明示された外部API契約違反や未処理例外が別途証明できれば技術指摘として説明する。
- 理由：機構が再実行することと、業務上それが禁止されることを混ぜない。

### 4. 規約と好みを分ける（T07）

- 適用：controllerからrepositoryを直接呼ぶ変更。
- 必要証拠：対象ディレクトリに適用される承認済みの依存方向規約、許容例外、実際の参照。
- 不適切：「DDDではserviceを挟むべきだから欠陥」。
- 適切：規約の該当箇所と逸脱を示す。規約も具体的な害もなければ、必要に応じて任意提案とする。
- 理由：採用されていないアーキテクチャをレビューで導入しない。

### 5. 技術が原因でも仕様レビューになる場合

- 「同時リクエストでも有効登録は1件」というACを、存在確認とINSERTの競合が破る：仕様不一致として扱う。
- 「失敗時メールを送らない」というACを、saveの結果を無視して送信する処理が破る：仕様不一致として扱う。
- 同じコードに別のAPI契約違反による例外があれば、独立した技術指摘として根拠と影響を分ける。同じ不一致を言い換えて二重計上しない。

## Railsの一次根拠

以下は参照先の入口であり、このSkillが全バージョンを保証する根拠ではない。Gemfile.lock等で版を確認し、必要なら該当版の公式API・Guide・gemソースを読む。資料にない挙動を既知扱いしない。

- [Active Record Validations](https://guides.rubyonrails.org/active_record_validations.html)：validationの実行と迂回、一意性の検査とDB制約。
- [Active Record Persistence](https://api.rubyonrails.org/classes/ActiveRecord/Persistence.html)：保存メソッドの戻り値・例外・callback。
- [Active Record Transactions](https://api.rubyonrails.org/classes/ActiveRecord/Transactions/ClassMethods.html)：接続単位のtransaction、rollback、callbackの時点。
- [Active Record Querying](https://guides.rubyonrails.org/active_record_querying.html)：関連の先読み、query、lock。
- [Rails Security Guide](https://guides.rubyonrails.org/security.html)：入力・出力・セッション等の機構。業務権限の決定は代替しない。
