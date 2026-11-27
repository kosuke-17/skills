# devcontainer セキュリティノート

Phase 2（devcontainer 骨格）で参照する。

## mount の分離パターン

### 基本原則
- agent の作業ディレクトリだけを bind mount する
- ホストの秘密情報を含むディレクトリは mount しない
- 必要に応じて read-only mount を使う

### 危険な mount
以下のパスは agent に見せてはいけない:
- `~/.ssh/` — SSH 秘密鍵
- `~/.aws/` — AWS 認証情報
- `~/.config/gcloud/` — GCP 認証情報
- `~/.docker/config.json` — Docker Hub トークン
- `~/.npmrc` — npm トークン
- `~/.gitconfig` — git 認証情報（credential helper 経由で）
- `~/.env`、`.env.local` 等 — アプリケーションの秘密情報
- `/etc/shadow`、`/etc/passwd` — システムユーザー情報

### devcontainer.json での mount 制御

```jsonc
{
  "mounts": [
    // 作業ディレクトリのみ bind mount
    "source=${localWorkspaceFolder},target=/workspace,type=bind,consistency=cached",
    // ホストの .ssh は mount しない（デフォルトで devcontainer が forwarding する場合があるので明示的に無効化）
  ],
  "workspaceMount": "",  // デフォルトの workspace mount を無効化
  "workspaceFolder": "/workspace"
}
```

## ネットワーク分離

### 完全遮断（理想）
```jsonc
{
  "runArgs": ["--network=none"]
}
```
npm install 等が必要な場合は post-create.sh で事前にインストールし、実行時は network off にする。

### 制限付きアクセス
完全遮断が難しい場合:
- Docker の user-defined network + iptables で許可する通信先を制限
- proxy 経由でのアクセスに限定

### DNS リークに注意
`--network=none` でも、コンテナ内のプロセスが /etc/resolv.conf を読んでホストの DNS サーバーを知ることがある（情報漏洩ではないが、attack surface の把握として）。

## ユーザー分離

### root で動かさない
```dockerfile
RUN useradd -m -s /bin/bash agent
USER agent
```

### UID/GID の一致
bind mount したファイルの所有者がコンテナ内ユーザーと一致しないと permission denied になる。`remoteUser` と `containerUser` を適切に設定する:

```jsonc
{
  "remoteUser": "agent",
  "containerUser": "agent"
}
```

または Dockerfile で host の UID/GID に合わせたユーザーを作る:
```dockerfile
ARG USER_UID=1000
ARG USER_GID=1000
RUN groupadd --gid $USER_GID agent && \
    useradd --uid $USER_UID --gid $USER_GID -m agent
```

## リソース制限

### Docker run args
```jsonc
{
  "runArgs": [
    "--memory=2g",
    "--cpus=2",
    "--pids-limit=256",
    "--read-only",
    "--tmpfs=/tmp:rw,noexec,nosuid,size=512m"
  ]
}
```

### read-only root filesystem
`--read-only` でルートファイルシステムを読み取り専用にし、書き込み可能な場所を `/tmp` と作業ディレクトリに限定する。これにより agent がシステムファイルを改竄するリスクを排除できる。

### tmpfs の制限
- `noexec` — /tmp に配置したバイナリの実行を禁止
- `nosuid` — setuid ビットを無効化
- `size=512m` — /tmp のサイズ上限

## capabilities の制限

デフォルトで Docker は多くの Linux capabilities を drop するが、明示的に最小化する:

```jsonc
{
  "runArgs": [
    "--cap-drop=ALL",
    "--cap-add=CHOWN",
    "--cap-add=SETUID",
    "--cap-add=SETGID"
  ]
}
```

`--cap-drop=ALL` で全て落とし、必要最小限だけ戻す。

## seccomp と AppArmor

さらに厳格にするなら:
- `--security-opt=no-new-privileges` — 権限昇格を禁止
- `--security-opt seccomp=profile.json` — カスタム seccomp プロファイルで syscall を制限
- AppArmor プロファイル — ファイルアクセスをさらに制限

Phase 2 の初期実装ではここまで必要ないが、本番運用を見据える場合は検討する。

## よくある失敗

- **devcontainer features の過剰利用**: `docker-in-docker`、`ghcr.io/devcontainers/features/common-utils` 等は便利だが attack surface が増える
- **post-create.sh での curl | bash**: パッケージのインストールで検証なしのスクリプト実行をしてしまう
- **volume の永続化**: named volume で agent の作業結果を永続化すると、前回のゴミが次回に影響する。毎回クリーンな状態から始める
