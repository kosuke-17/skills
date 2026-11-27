# 利用技術のJSONキャッシュ

キャッシュは利用技術の再抽出を省くために使う。脆弱性データの更新確認を省く用途には使わない。

## 保存内容

```json
{
  "schema_version": 1,
  "source_fingerprint": "<付属スクリプトが計算>",
  "technologies": [
    {
      "name": "<技術名>",
      "kind": "library",
      "version": "<正確な版、未確認ならnull>",
      "dependency_scope": "production",
      "evidence": [
        {
          "path": "<対象内の相対パス>",
          "location": "<行番号またはJSON pointer>",
          "sha256": "<付属スクリプトが計算>"
        }
      ]
    }
  ]
}
```

kindはlibrary、framework、runtime、hosting、other。dependency_scopeはproduction、development、unknown、not_applicable。versionが範囲しか分からない場合はnullとし、任意のdeclared_versionにその宣言を残せる。

## 更新する

技術抽出結果を `{"technologies": [...]}` のJSONにまとめ、次を実行する。入力時のevidenceにはpathとlocationを指定すればよく、ハッシュはスクリプトが付加する。

```sh
python3 <skill>/scripts/technology_cache.py save \\
  --root <product> --cache <cache.json> --technologies <extracted.json>
```

キャッシュには秘密値やソース全文を入れない。根拠は探索で許可された対象内ファイルを指定する。

保存時には探索結果も機械的に添える。スクリプトは技術の意味解釈・バージョン抽出・脆弱性照合を行わない。

## 再利用する

```sh
python3 <skill>/scripts/technology_cache.py status --root <product> --cache <cache.json>
```

列挙した対象ファイルの集合と内容ハッシュ、探索・キャッシュ処理の版が同じならreusable。変わっていればstale。読み取り不足があればincomplete。日時だけの変化では失効しない。

JSONのキー、技術リスト、根拠の順序は固定して保存する。再利用状態の判定で現在日時を使わない。技術の解釈や適用条件の判断は、この機械的な判定とは区別する。
