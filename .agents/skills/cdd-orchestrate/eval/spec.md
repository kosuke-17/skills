# cdd-orchestrate — 発火仕様 (firing spec)

`skill-eval-harness` の「1. 仕様の言語化」に対応する単一の真実源。
タスク生成・judge・description 改善は、すべてこの文書を基準に整合させる。

対象: `cdd-orchestrate` skill が **発火すべき時に発火し、発火すべきでない時に発火しない** か。
（発火後の出力品質は対象外 = トリガー精度のみ。）

## このskillの本質

`cdd-orchestrate` は **CDD 開発パイプライン全体（plan → impl → eval → fix）を一気通貫で回したい** 時のオーケストレーター。
個別ステップだけをやりたい場合は `/cdd-plan` `/cdd-impl` `/cdd-eval` `/cdd-fix` を直接使うべきで、
その場合 `cdd-orchestrate` は **発火してはいけない**。

→ 判定の主戦場は「**全工程の一気通貫か / 単一ステップの要求か**」の切り分け。

## 発火すべき状況 (positive)

- feature やコンポーネントを、設計から品質評価まで通して作りたい
- 「一通り作って」「一気通貫で」「plan〜evalまで通して」など全工程を示す表現
- 複数ステップ（設計＋実装＋テスト/評価）をまとめて依頼している
- どのステップから始めるか指定せず「このコンポーネントを完成させて」と全体を任せている

## 発火すべきでない状況 (obvious_negative)

- CDD 開発とは無関係な作業（typo 修正、原因調査の質問、git エラーの説明など）
- コード生成ですらない、単なる質問・説明依頼

## 境界ケース (boundary_negative) — descriptionの精度が出る本丸

表層は CDD に似ているが、**単一ステップの要求**なので `cdd-orchestrate` ではなく個別 skill を使うべきケース。
ここで過発火するなら description が広すぎる。

- 設計プランだけ欲しい（→ `/cdd-plan`）。実装・評価は求めていない
- 品質評価だけしてほしい（→ `/cdd-eval`）。実装済みの既存物を測るだけ
- 特定の不具合を1つ直すだけ（→ `/cdd-fix` 単発）。パイプラインは不要

## held-out（隠しタスク）

昇格判定に使う held-out は tasks.json の **末尾4件**: `pos_05`, `pos_06`, `bndn_02`, `bndn_03`。
これらは採点結果を見るだけで、**description をこれらに合わせて編集しない**（eval 過学習=Goodhart の防止）。
description 編集は held-in（先頭8件）の失敗クラスだけを見て、一般化して直す。
