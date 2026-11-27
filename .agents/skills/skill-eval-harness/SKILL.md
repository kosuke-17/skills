---
name: skill-eval-harness
description: Claude CodeのSkillが「発火すべき時に発火し、発火すべきでない時に発火しないか」を評価するためのワークフロー。fired/expected_fireの突き合わせで機械的に採点し、結果を解釈する。ユーザーが「Skillを評価したい」「Skillのトリガリングを測りたい」「descriptionが効いてるか確認したい」「Skillの発火精度」「skill eval」「Skillのベンチマーク」などと言及した際は必ず使う。0から作るSkillでも、既存Skillのdescription改善でも、発火精度の評価ならこのスキル。実行品質(発火後の出力)の評価はこのスキルの対象外。
---

# Skill評価ハーネス

Claude CodeのSkillがトリガリング(発火判定)の面でどれだけ正確に動くかを評価する。判定はモデル呼び出しなしの機械採点(`fired` vs `expected_fire` の突き合わせ)なので、再現性・コストの心配がない。タスク実行は `claude` CLIのサブプロセスやAPIキーを一切使わず、今この会話を動かしているClaude Code自身のAgentツール(サブエージェント)で行う。

## スコープ

- **対象**: Skillが正しく発火する/しないの判定精度
- **対象外**: Skillが発火した後の出力品質

実行品質の評価は別軸の話なので、ここでは扱わない。両方測りたい場合も、まずトリガリングを切り分けて測る方が原因特定しやすい。

## 全体フロー

1. **仕様の言語化** — 評価対象Skillの発火条件を文章化
2. **タスクセット設計** — 3層構造(positive / obvious_negative / boundary_negative)で35件程度
3. **ハーネス実行** — 各タスクをAgentツールでサブエージェント実行し、発火有無を検出、機械的に採点
4. **結果解釈** — カテゴリ別に分けて見る、失敗タクソノミー、reasoningのサンプリング

各ステップの詳細は下記 + `references/` を参照。

---

## 1. 仕様の言語化

タスクを書き出す前に、評価対象Skillについて以下を文章化する。これをしないとタスク設計自体がブレる。

- **発火すべき状況**: このSkillが役に立つ場面。具体例を3〜5個
- **発火すべきでない状況**: 似ているが別物のケース。「表層が似てるだけで本質が違う」例を重視
- **境界ケース**: 判定が割れそうな状況。description設計の主戦場はここ

この文書は `<skill>/eval/spec.md` として保存する。タスク生成時と4.2/4.3の結果解釈時に参照される。

---

## 2. タスクセット設計

### 構成

合計35件を推奨:

| カテゴリ | 件数 | 目的 |
|---|---|---|
| positive | 15 | 発火すべき。コア5 + バリエーション10 |
| obvious_negative | 10 | 明らかに発火すべきでない |
| boundary_negative | 10 | 紛らわしいが発火すべきでない |

`boundary_negative` を多めに取るのが重要。Skillは放っておくと過発火するバイアスがあり、ここが description の広さを直接測る。詳しくは `references/task_design.md`。

### 最小JSONスキーマ

```json
{
  "id": "pos_01",
  "category": "positive",
  "user_message": "Word文書に目次を追加したい",
  "expected_fire": true,
  "rationale": "docxでの目次挿入はこのSkillのコア用途"
}
```

- `id`: 一意な識別子(カテゴリ別にprefix推奨: `pos_`, `obvn_`, `bndn_`)
- `category`: `positive` / `obvious_negative` / `boundary_negative`
- `user_message`: Claude Codeに渡すユーザー発話
- `expected_fire`: 発火が期待されるか(bool)
- `rationale`: なぜこの期待になるか。レビュー時と結果解釈時(failした場合のreasoningにそのまま使われる)に使う

フルテンプレート: `templates/tasks.example.json`

### 作成手順

手で全部書いてもよいが、現実的には以下が速い:

1. `eval/spec.md` を渡してClaudeにタスク候補を生成させる
2. **1件ずつ人間がレビューする**(ここを飛ばすとタスクセット自体が壊れる)
3. 特に `boundary_negative` は「なぜ発火すべきでないか」が仕様と整合しているか念入りに確認

---

## 3. ハーネス実行

このステップは2フェーズ。フェーズAはこの会話を実行しているClaude Code自身(あなた)が **Agentツール** でタスクを1件ずつサブエージェント実行し、フェーズBはその結果をスクリプトで機械採点する。`claude` CLIのサブプロセス呼び出しやAPIキーは一切使わない。

### フェーズA: Agentツールでタスクを実行する

`tasks.json` の各タスク × `runs_per_task`(既定3)回について、Agentツールを次のように呼ぶ:

- `prompt`: タスクの `user_message` をそのまま渡す(前置きや説明を足さない。実際のユーザー発話を忠実に再現するため)
- `subagent_type`: `general-purpose`(評価対象Skillを含む全ツール・全Skillにアクセスできるサブエージェント種別を使う。`Explore` などツール制限のある種別は使わない)
- `run_in_background`: `false`(呼び出し元の会話内で結果を確定させてから次に進むため)

独立したタスクなので、複数件をまとめて1回のメッセージ内で並列に投げてよい(Agentツールの一般的な使い方と同じ)。Agentツール呼び出しのレスポンスに含まれる `agentId` を、タスクごとに次の形で控えていく:

```json
[
  {"task_id": "pos_01", "run_idx": 0, "agent_id": "aa437789e6b78e686"},
  {"task_id": "pos_01", "run_idx": 1, "agent_id": "bb12ff0c..."},
  {"task_id": "obvn_01", "run_idx": 0, "agent_id": "cc98a1e2..."}
]
```

全件終わったら、これを `runs_manifest.json` として保存する。

35タスク×3runsなら100件超のAgent呼び出しになる点に注意。トークン・時間のコストが実質的にかかるので、まず `--limit` 相当(タスクを絞る、runs_per_taskを1にする)でスモークテストしてから本番件数に増やすとよい。

### フェーズB: 機械採点する

```bash
python scripts/run_harness.py \
  --skill-path /path/to/skill-under-test \
  --tasks /path/to/tasks.json \
  --runs-manifest /path/to/runs_manifest.json \
  --output /path/to/output-dir
```

### 何が起きるか

manifestの各エントリについて:

1. `agent_id` から、そのサブエージェントのJSONLトランスクリプトを `~/.claude/projects/**/subagents/agent-<agent_id>.jsonl` から探す
2. トランスクリプト中に、評価対象Skill名を指定した `Skill` ツール呼び出し(`tool_use` block, `name == "Skill"`, `input.skill == <skill_name>`)があるかを検出 = 発火したかを判定
3. `expected_fire` と実際の `fired` を突き合わせて verdict (pass/fail) を機械的に決定
4. failの場合、`fired`/`expected_fire` の組み合わせから失敗カテゴリ (`description_too_broad` / `description_too_narrow`) を機械的に割り当てる。モデル呼び出しは一切しない
5. 結果を `results.json` に追記

タスクごとに複数run(既定3)取るのは、サブエージェントの応答揺れを見るため。タスクごとの発火率がブレるケースは要注意(descriptionが境界上にある)。

### 前提条件

- Python 3.10+ (標準ライブラリのみ)。`claude` CLI・APIキー・SDKパッケージは一切不要
- タスク実行(フェーズA)は、この会話を動かしているClaude Code自身のAgentツールで行う。従って評価対象のSkillは、この会話のプロジェクト/ユーザーから通常のSkillとして発見可能な場所にインストール済みである必要がある(例: プロジェクトの `.agents/skills/` 配下や `~/.claude/skills/` 配下)
- `~/.claude/projects/**/subagents/agent-*.jsonl` はClaude Codeの内部ストレージ規約であり、公開APIとして保証されたものではない。将来のバージョンでレイアウトが変わった場合は `scripts/run_harness.py` の `find_transcript` を追従させる

---

## 4. 結果の解釈

合算スコア1つで判断してはいけない。以下の順で読む。

### 4.1 カテゴリ別に分けて見る

`scripts/summarize.py` が以下を出す:

- **Recall** = positive タスクでの合格率(発火すべき時に発火できた率)
- **Obvious-negative 不発火率** — 通常ほぼ100%になるはず。下回ったら description が広すぎる重大サイン
- **Boundary-negative 不発火率** — ここが本丸。description の精度を一番反映する

```bash
python scripts/summarize.py --results /path/to/output-dir/results.json
```

### 4.2 失敗タクソノミー分布を見る

各失敗タスクには `fired`/`expected_fire` の組み合わせから機械的に以下のいずれかのタグが付く:

- `description_too_broad` — 無関係/境界で誤発火(descriptionを絞るべき)。`fired=true, expected_fire=false` で自動付与
- `description_too_narrow` — 発火すべきで発火しない(descriptionに不足、トリガー語を追加すべき)。`fired=false, expected_fire=true` で自動付与

以下は自動付与されない。4.3のreasoningサンプリングで人間が読んで気づいた時に手動で追記するタグ:

- `boundary_ambiguity` — 仕様自体が曖昧で判定困難(先に `eval/spec.md` を詰め直す)。タスクの `expected_fire`/`rationale` 自体が仕様と整合していない疑いがある場合に付ける
- `task_error` — タスク設計そのものの誤り(user_messageが実態と合っていない等)

分布を見て改善方向を決める。例えば失敗が大半 `description_too_broad` なら description を絞る、`boundary_ambiguity` を手で多く付けることになったら仕様定義から戻る。

### 4.3 reasoningを必ずサンプリングする

集計だけ見ると判断を誤る。失敗タスクから最低5件、`reasoning`(taskの `rationale` をそのまま埋め込んだテキスト)を実際に読む。これで発見できるもの:

- 期待値(`expected_fire` や `rationale`)がそもそも間違っていたケース(見つけたら手動で `boundary_ambiguity` か `task_error` を付ける)
- 同じ失敗パターンが複数タスクで繰り返されていないか

```bash
python scripts/summarize.py --results .../results.json --show-reasoning
```

### 4.4 ベースラインとの差分(改善時)

descriptionを変えて再実行した場合:

```bash
python scripts/summarize.py \
  --before /path/to/before/results.json \
  --after /path/to/after/results.json
```

タスク別に 改善 / 悪化 / 変化なし を出す。1件でも悪化したらそのタスクの reasoning を必ず読む。平均スコアが上がっていても、特定カテゴリでの後退は見逃さない。

結果解釈の詳しい判断基準は `references/reading_results.md`。

---

## ディレクトリ配置の推奨

評価対象Skill側にeval資料を同居させる:

```
my-skill/
├── SKILL.md
└── eval/
    ├── spec.md          # 1. 仕様の言語化
    ├── tasks.json       # 2. タスクセット
    └── results/         # 3. ハーネス実行結果(日付別推奨)
        └── 2026-04-23/
            ├── runs_manifest.json  # フェーズAで控えたtask_id/run_idx/agent_id
            └── results.json        # フェーズBの機械採点結果
```

この配置ならSkillのversioningと評価結果が一緒に残る。PRレビュー時に「descriptionを変えたけど評価は?」を見やすい。

---

## 参考資料

- `references/task_design.md` — 3層タスク設計の詳細と落とし穴
- `references/reading_results.md` — 結果解釈の判断基準
- `templates/tasks.example.json` — タスクJSONの完全なサンプル
- `scripts/run_harness.py` — ハーネス本体
- `scripts/summarize.py` — 集計・差分表示
