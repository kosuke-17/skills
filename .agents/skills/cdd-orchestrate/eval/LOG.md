# cdd-orchestrate — 自己改善ループ LOG

このskillのトリガー精度の改善履歴。1行 = 1回の測定。
**昇格は held-out（pos_05 / pos_06 / bndn_02 / bndn_03）の数字だけで決める。**
held-in（先頭8件）は失敗診断に使うだけで、そこに合わせて description を編集しない。

## ループの回し方（手動2コマンド）

> 測定は共有 `skill-eval-harness` ではなく、この skill 同梱の **`run_trigger_eval.py`** を使う。
> 理由は下の「測定方法メモ」参照（共有harnessは現行Claude Codeと非互換のため別ラッパにした）。
> judge を使わないので **`ANTHROPIC_API_KEY` は不要**（claude サブスク認証だけ・API課金ゼロ）。

```bash
# 1) 測定（--runs-per-task 3 は固定：LLM出力の揺れを見る。日付ごとにフォルダを分ける）
python .agents/skills/cdd-orchestrate/eval/run_trigger_eval.py \
  --skill-path .agents/skills/cdd-orchestrate \
  --tasks .agents/skills/cdd-orchestrate/eval/tasks.json \
  --output .agents/skills/cdd-orchestrate/eval/results/<YYYY-MM-DD>/ \
  --runs-per-task 3

# 2) 集計（カテゴリ別に見る。合算1スコアで判断しない。集計は共有harnessのまま流用可）
python .agents/skills/skill-eval-harness/scripts/summarize.py \
  --results .agents/skills/cdd-orchestrate/eval/results/<YYYY-MM-DD>/results.json --show-reasoning
```

## 測定方法メモ（なぜ別ラッパか）

`run_trigger_eval.py` は実測で判明した3問題を解決している（詳細はスクリプト冒頭 docstring）:
1. **検出方式**: 現行の発火は `Skill` ツール呼び出し `{"skill":"cdd-orchestrate"}` として現れる。
   共有harnessの「SKILL.md絶対パス探索」では常に fired=False になるため、Skillツール名で検出。
2. **暴走防止**: cdd-orchestrate は発火後にパイプライン全体を走らせる。stream-jsonを1行ずつ観測し
   **発火を見た瞬間に即kill**（負例の偽pass／正例の観測消失を防ぐ）。
3. **測定条件で発火が歪む（最重要）**: `--max-turns` を絞る/変更系ツールを禁止すると positive すら
   発火しなくなる。→ **自然なツール環境のまま隔離サンドボックス**（空の一時dirに対象skillのみ
   symlink）で実行。書き込みはサンドボックスに閉じ、実リポジトリは一切変更されない。

description を変えて再測定したら before/after 差分で悪化タスクを必ず確認：

```bash
python .agents/skills/skill-eval-harness/scripts/summarize.py \
  --before <baseline>/results.json --after <new>/results.json
```

## ルール（ガードレール）

- **答え合わせ凍結**: description 編集セッションで `eval/spec.md` `eval/tasks.json` は絶対に触らない（先に commit 済み。混入すれば git diff に出る）。
- **held-out で判定**: keep/revert は held-out 4件のみで決める。
- **3回まで**: 1セッション propose→measure は最大3回。3連敗なら description ではなく spec.md の曖昧さを疑って ESCALATE（既存 `fix loop>3` ルールと同じ）。
- **本文は不変**: 変えるのは front-matter の `description` 1行のみ。SKILL.md 本文は触らない。
- **昇格は二重ゲート**: held-out 改善が無ければ confidence 昇格も `move-skill.sh` 公開もしない。

## confidence

`Draft`（未検証）→ `Tried`（1回 held-out で改善確認）→ `Validated`（過去最高を更新）。
昇格したら SKILL.md 先頭8KB内に `<!-- egl-validation: tried|validated -->` を付与。

---

## 測定履歴

<!-- 形式: | 日付 | git SHA | held-in Recall% | held-out Recall% | held-out境界不発火% | confidence | decision | メモ | -->

| 日付 | SHA | held-in | held-out | boundary不発火 | confidence | decision | メモ |
|---|---|---|---|---|---|---|---|
| 2026-07-03 | d6c1b15 | 88% (21/24) | 100% (12/12) | 67% (6/9) | Draft | baseline | bndn_01「品質評価だけ(実装済)」が3/3で過発火。分散ゼロ＝再現性あり |

### ベースライン所見（2026-07-03）

- **positive 100% / obvious_negative 100%**：発火すべき時に確実に発火、明らかな無関係では発火しない。
- **boundary_negative 66.7%**：唯一の失敗が **`bndn_01`（eval単独要求「品質評価だけしてほしい。実装はもう済んでる」）**。
  cdd-orchestrate が3/3で過発火＝`description_too_broad`。本来 `/cdd-eval` に委ねるべき単一ステップ。
  - held-out（bndn_02 plan単独 / bndn_03 fix単独）は 4/4 pass でクリーン。**過発火は eval 系の語に限定**の可能性。
- **分散フラグ無し**：全タスクで3runとも一致 → 測定が安定・再現可能。
- **次の一手（Phase1 リファイン）**：この所見を踏まえ、description の「eval だけの依頼では発火しない」
  境界を1回だけ一般化して直し、再測定。held-in で bndn_01 が改善し、held-out（bndn_02/03）と
  positive が悪化しないかを **held-out の数字だけ**で判定する。3連敗なら spec.md を見直す。
