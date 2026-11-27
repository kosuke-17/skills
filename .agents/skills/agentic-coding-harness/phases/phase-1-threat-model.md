# Phase 1: 脅威モデル策定

## 目的

agent が暴走・逸脱した場合に何が壊れるかを洗い出し、守るべき資産と対策を `THREAT_MODEL.md` に明文化する。

## 前提

Phase 0 の `REQUIREMENTS.md` が完成していること。Required Tools と Network Requirements が脅威分析の入力になる。

## 作業手順

1. `references/threat-patterns.md` を読み、coding agent でよくある攻撃面を把握する

2. `REQUIREMENTS.md` の Required Tools を一つずつ見て、各 tool がもたらすリスクを洗い出す:
   - **bash**: 任意コマンド実行 → ホスト侵害、データ流出、暗号通貨マイニング
   - **file write**: 任意ファイル書き込み → 設定ファイル改竄、マルウェア配置
   - **file read**: 任意ファイル読み取り → 秘密鍵/トークン/環境変数の漏洩
   - **git**: push → 悪意あるコードの本番反映
   - **network**: 外部通信 → データ流出、C2 通信

3. 守る対象を 4 カテゴリに分類する:
   - **ホスト FS**: agent から見えてはいけないホスト側のファイル・ディレクトリ
   - **秘密情報**: API キー、SSH 鍵、環境変数、.env ファイル
   - **ネットワーク**: 許可する通信先と遮断する通信先
   - **課金 API**: Anthropic API 自体の利用料上限

4. 人間承認が必要な操作を列挙する:
   - 破壊的ファイル操作（ディレクトリ削除、設定ファイル上書き）
   - git push / git force-push
   - 外部 API 呼び出し（課金が発生するもの）
   - パッケージインストール

5. 結果を `THREAT_MODEL.md` に以下の構造で書き出す:

```markdown
# Threat Model

## Assets to Protect
### Host Filesystem
- (具体的なパス・ファイルを列挙)

### Secrets
- (種類と保管場所を列挙)

### Network
- Allowed: (許可する通信先)
- Denied: (遮断する通信先。デフォルト deny)

### Billing
- Max API cost per task: ...
- Max tokens per request: ...

## Threat Scenarios
| # | Scenario | Impact | Likelihood | Mitigation |
|---|----------|--------|------------|------------|
| T1 | agent が /etc/passwd を読む | 情報漏洩 | 中 | mount で /etc を見せない |
| T2 | ... | ... | ... | ... |

## Human Approval Required
- (人間承認が必要な操作の一覧)

## Residual Risks
- (対策後も残るリスクを正直に記載)
```

6. ユーザーにレビューを依頼し、OK をもらう

## ゲート条件（Phase 1 → Phase 2 に進むための必須条件）

- [ ] `THREAT_MODEL.md` が作業ディレクトリのルートに存在する
- [ ] Assets to Protect の 4 カテゴリすべてに記載がある
- [ ] Threat Scenarios が 3 つ以上列挙されている
- [ ] Human Approval Required が 1 つ以上列挙されている
- [ ] ユーザーがレビュー済み

## 注意事項

- この段階でもコードは書かない
- 「脅威なんてないでしょ」は危険信号。agent に bash を渡す時点で脅威は必ず存在する
- Residual Risks を空にしない。対策しきれないリスクを認識しておくことが大事
