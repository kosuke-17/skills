# Skill品質監査レポート: {{skill_name}}

- 対象: `{{skill_path}}`
- 監査日: {{date}}
- 総合判定: **{{overall_label}}** (定量 {{quant_score}}/100 ・ 定性平均 {{qual_avg}}/5)

## サマリー

{{one_paragraph_summary}}

---

## 定量評価 (静的チェック)

`audit.mjs` の結果。スコア **{{quant_score}}/100** (error未達 {{error_fails}}, warn未達 {{warn_fails}})

| 判定 | 重要度 | チェック項目 | 備考 |
|---|---|---|---|
{{quant_table_rows}}

> error未達は規約違反。修正必須。warn未達は改善推奨。

---

## 定性評価 (ルーブリック採点)

| 観点 | 点 | 根拠 |
|---|---|---|
| 1. スコープの適切さ | {{s1}}/5 | {{r1}} |
| 2. descriptionの質 | {{s2}}/5 | {{r2}} |
| 3. 簡潔さ | {{s3}}/5 | {{r3}} |
| 4. 情報アーキテクチャ | {{s4}}/5 | {{r4}} |
| 5. 実行可能性 | {{s5}}/5 | {{r5}} |
| 6. 保守性・一貫性 | {{s6}}/5 | {{r6}} |
| **平均** | **{{qual_avg}}/5** | |

---

## 強み

- {{strength_1}}
- {{strength_2}}

## 弱み

- {{weakness_1}}
- {{weakness_2}}

## 改善提案 (優先度順)

1. **[必須]** {{action_1}}
2. **[推奨]** {{action_2}}
3. **[任意]** {{action_3}}

> 各提案は「どのファイルの・どこを・どう直すか」まで具体的に書く。抽象的な助言は書かない。

---

## 次の一手

- 発火精度(トリガリング)を実測したい → `skill-eval-harness` を実行
- 良いskillの原則を確認したい → `skill-conventions`
