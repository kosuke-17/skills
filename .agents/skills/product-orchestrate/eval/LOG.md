# product-orchestrate — 自己改善ループ LOG

このskillのトリガー精度の改善履歴。1行 = 1回の測定。
**昇格は held-out（pos_05 / pos_06 / bndn_02 / bndn_03）の数字だけで決める。**
held-in（先頭8件）は失敗診断に使うだけで、そこに合わせて description を編集しない。

## ループの回し方（手動2コマンド）

> 測定はこの skill 同梱の **`run_trigger_eval.py`**（サンドボックス文脈を中立化した
> 独自版）を使う。方法論の詳細はスクリプト冒頭 docstring の「測定方法メモ」参照。
> judge を使わないので **`ANTHROPIC_API_KEY` は不要**（claude サブスク認証だけ・API課金ゼロ）。
> Python 3.10+ が必要（このマシンでは `/opt/homebrew/bin/python3.13`）。

```bash
# 1) 測定（--runs-per-task 3 は固定。日付ごとにフォルダを分ける）
python3.13 .agents/skills/product-orchestrate/eval/run_trigger_eval.py \
  --skill-path .agents/skills/product-orchestrate \
  --tasks .agents/skills/product-orchestrate/eval/tasks.json \
  --output .agents/skills/product-orchestrate/eval/results/<YYYY-MM-DD>/ \
  --runs-per-task 3

# 2) 集計（カテゴリ別に見る。合算1スコアで判断しない）
python3.13 .agents/skills/skill-eval-harness/scripts/summarize.py \
  --results .agents/skills/product-orchestrate/eval/results/<YYYY-MM-DD>/results.json --show-reasoning
```

## ルール（ガードレール）

- **答え合わせ凍結**: description 編集セッションで `eval/spec.md` `eval/tasks.json` は触らない。
- **held-out で判定**: keep/revert は held-out 4件のみで決める。
- **3回まで**: 1セッション propose→measure は最大3回。3連敗なら spec.md の曖昧さを疑って ESCALATE。
- **本文は不変**: 変えるのは front-matter の `description` のみ。SKILL.md 本文は触らない。
- **昇格は二重ゲート**: held-out 改善が無ければ confidence 昇格も公開もしない。

## confidence

`Draft`（未検証）→ `Tried`（1回 held-out で改善確認）→ `Validated`（過去最高を更新）。

---

## 測定履歴

| 日付 | SHA | held-in | held-out | boundary不発火 | confidence | decision | メモ |
|---|---|---|---|---|---|---|---|
| 2026-07-04 | (uncommitted) | 96% (23/24) | 100% (12/12) | 89% (8/9) | Draft | baseline | bndn_01「PRFAQだけ書きたい」が1/3で過発火(分散あり)。held-out境界(bndn_02情報設計単独/bndn_03実装一気通貫=cdd領分)は6/6クリーン |
| 2026-07-04 | (uncommitted) | 100% (24/24) | 100% (12/12) | 100% (9/9) | Draft | keep (desc v2) | description に「〜だけやりたい/次の工程はまだ進めない=単一工程は対象外」を明文化 → bndn_01 解消、全36ラン一致・分散ゼロ。held-out は天井(100%)維持のため confidence 昇格は保留 |

### ベースライン所見（2026-07-04）

- **positive 100% / obvious_negative 100%**: 全正例(held-out含む)で確実に発火、無関係タスクでは発火しない。
- **boundary_negative 88.9%**: 唯一の失敗が **`bndn_01`（「新機能のPRFAQだけ書きたい。検証やデザインはまだやらない」）** の1/3過発火。
  最難関と想定した bndn_03（「設計から実装、テストまで一気通貫」= 実装工程で担当外）は3/3で正しく不発火。
- **次の一手**: held-in失敗クラス（単一工程+後工程明示保留）を一般化して description を1回修正
  （「〜だけやりたい」「次の工程はまだ進めない」の明文化）→ 再測定で held-out 非悪化を確認。

### desc v2 所見（2026-07-04）

- 全カテゴリ100%・全タスクで3run一致（分散ゼロ）。held-in の bndn_01 過発火が解消し、
  positive の Recall・held-out に悪化なし → **keep**。
- 以後の改善はタスク追加（held-out拡充）とセットで行うこと。現タスクセットは天井に達しており、
  これ以上 description を動かす根拠がない。
