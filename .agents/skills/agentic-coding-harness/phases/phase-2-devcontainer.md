# Phase 2: devcontainer 骨格

## 目的

agent の実行環境を devcontainer で定義し、ホストとの物理的な分離を確立する。

## 前提

- Phase 0 の `REQUIREMENTS.md` が完成していること
- Phase 1 の `THREAT_MODEL.md` が完成していること
- `references/devcontainer-security.md` を読んでから作業に入ること

## 作業手順

1. `templates/devcontainer.json.tmpl` と `templates/Dockerfile.tmpl` を読む

2. `THREAT_MODEL.md` の Assets to Protect を元に mount 設計を行う:
   - agent の作業ディレクトリのみを bind mount する
   - ホストの `~/.ssh`、`~/.aws`、`~/.config` 等は **mount しない**
   - `/tmp` はコンテナ内で独立させる
   - 必要なら read-only mount を使う

3. ネットワーク設計:
   - `THREAT_MODEL.md` の Network セクションに基づく
   - デフォルト deny が理想。必要な通信先のみ許可
   - `--network=none` が使えるなら使う。npm registry 等が必要なら post-create で事前 install して本番は network off

4. ユーザー設計:
   - root で動かさない
   - 専用ユーザーを作成し、必要最小限の権限を付与

5. リソース制限:
   - `REQUIREMENTS.md` の Resource Limits を `devcontainer.json` の `runArgs` に反映
   - `--memory`, `--cpus`, `--pids-limit`

6. 以下のファイルを作成する:
   - `.devcontainer/devcontainer.json`
   - `.devcontainer/Dockerfile`
   - `.devcontainer/post-create.sh`

7. コンテナをビルドして起動確認する:
   ```bash
   docker build -t harness-test .devcontainer/
   docker run --rm harness-test whoami  # root でないことを確認
   ```

8. 分離の検証:
   - コンテナ内からホストの秘密情報にアクセスできないことを確認
   - mount されていないパスが見えないことを確認

## ゲート条件（Phase 2 → Phase 3 に進むための必須条件）

- [ ] `.devcontainer/devcontainer.json` が存在する
- [ ] `.devcontainer/Dockerfile` が存在する
- [ ] `.devcontainer/post-create.sh` が存在する
- [ ] コンテナが正常にビルド・起動できる
- [ ] agent の作業ディレクトリのみが mount されている（ホストの秘密情報は見えない）
- [ ] コンテナ内のユーザーが root でない
- [ ] リソース制限（memory, cpu）が設定されている
- [ ] ユーザーがレビュー済み

## 注意事項

- devcontainer.json の `features` で便利機能を入れすぎない。attack surface が増える
- post-create.sh でパッケージをインストールする場合、バージョンを固定する
- この時点ではまだ harness コードは書かない。箱だけ作る
