# 公式資料と採用原則

閲覧日：2026-10-21。7社・12ページの公式資料を実際に確認した。以下は短い要約であり、原文の転載ではない。

仕様レビュー／技術レビューの2分類は、ユーザーとの合意による本Skill独自の設計であり、各製品に共通する公式分類ではない。「採用する原則」は資料を参考にした編集判断として、製品の説明と分けて示す。業務上の正解・PBIとの適合は仕様、実現機構・技術的正しさ・設計・安全性・規約は技術とし、第3分類は設けない。仕様不足は不具合ではなく判定保留にする。

ベンダー固有の取得範囲、連携条件、表示方式、容量制限を本Skillの制限へ移植しない。検出精度、速度、優位性などの製品性能主張は採用しない。資料は原則の出典であり、個別PRの業務仕様を代替しない。

## 目次

- [CR1：リンクIssueとの照合](#cr1)
- [CR2：不確定な判定](#cr2)
- [QD1：チケット文脈](#qd1)
- [QD2：仕様差分の証拠](#qd2)
- [QD3：指摘の構成](#qd3)
- [QD4：却下理由](#qd4)
- [QD5：資料取得の限界](#qd5)
- [CU2：要求を明示取得](#cu2)
- [GH1：誤検出と修正案検証](#gh1)
- [GP2：具体的な規則](#gp2)
- [GT1：呼出関係の探索](#gt1)
- [GL1：周辺文脈と取得限界](#gl1)

## CR1

**正式タイトル**：PR validation using linked issues — CodeRabbit

**URL**：https://docs.coderabbit.ai/issues/pr-validation

- **公式資料の事実**：Issueの目的とPR変更を比較し、充足・不充足・不明を区別する。明確な目的、期待結果、範囲、受入条件の記述を推奨する。
- **採用する原則（編集判断）**：PBI・受入条件ごとに実装根拠を対応づけ、不明を不具合へ変換しない。
- **一般化しない制限**：製品はIssueコメント・議論を分析しないと記載する。本Skillでは承認済みの変更決定を必要に応じて確認する。

## CR2

**正式タイトル**：Built-in Pre-Merge Checks — CodeRabbit

**URL**：https://docs.coderabbit.ai/pr-reviews/pre-merge-checks

**再確認日**：2026-10-22。[Results in the Walkthrough](https://docs.coderabbit.ai/pr-reviews/pre-merge-checks#results-in-the-walkthrough) の判定名と説明を確認した。

- **公式資料の事実**：Issue Assessmentは要求への対応と範囲外変更を確認する。結果表のInconclusiveは指示不完全・情報不足・分析未完了を表す。各チェックには判定に加え、説明と修正方法の欄がある。
- **採用する原則（編集判断）**：本Skillでは情報不足や分析未完了を判定保留として扱い、不足資料、確認先、再判定条件を付け、確認済みの不充足と分離する。
- **一般化しない制限**：Docstring Coverage固有のindeterminateの説明と、結果表のInconclusiveを混同しない。製品の非ブロッキング表示やマージ制御は運用設定であり、本Skillがマージ承認権限を持つ根拠にはしない。

## QD1

**正式タイトル**：Use ticket context in code reviews — Qodo Documentation

**URL**：https://docs.qodo.ai/integrations/ticketing-integrations

- **公式資料の事実**：チケット情報で変更意図を把握し、要求未充足、目的との不整合、追加の手動確認が必要な箇所を示す。取得フィールドは連携先により異なる。
- **採用する原則（編集判断）**：リンクの存在と本文・受入条件の取得を区別する。実行確認が必要な期待結果は静的確認済みと混同しない。
- **一般化しない制限**：Jiraの受入条件をcustom fieldから取得する条件や、無関係変更の検出設定はQodo固有である。

## QD2

**正式タイトル**：View requirement gaps in your findings — Qodo Documentation

**URL**：https://docs.qodo.ai/code-review/view-requirement-gaps-in-findings

- **公式資料の事実**：リンクした仕様と実装を比較し、不十分な実装を指摘する。説明、関連コード、検証に使った仕様箇所、修正用プロンプトを示す。
- **採用する原則（編集判断）**：仕様不充足には、要求・期待結果・実装実態・影響・仕様箇所・コード箇所をそろえる。
- **一般化しない制限**：Spec AgentはResearch Previewで、出力検証を求める。製品の成熟度や精度保証の根拠にはしない。

## QD3

**正式タイトル**：Anatomy of a Qodo Code Review — Qodo Documentation

**URL**：https://docs.qodo.ai/code-review/comment-anatomy

- **公式資料の事実**：指摘に影響の説明、コード箇所、規約・チケット等の証拠を添える。分類、品質影響、重大度、解決状態を別に示す。
- **採用する原則（編集判断）**：分類と重大度を分け、具体的な影響と判定根拠を説明する。根拠の確かさも重大度とは独立に扱う。
- **一般化しない制限**：Qodoの複数の製品分類・重大度名称を、今回の2分類や独自の判定基準と同一視しない。

## QD4

**正式タイトル**：Dismiss a code review finding — Qodo Documentation

**URL**：https://docs.qodo.ai/code-review/dismiss-a-finding

- **公式資料の事実**：誤検出、意図的な実装、後日修正等の却下理由を区別し、見落としではなく検討済みであることを残す。
- **採用する原則（編集判断）**：指摘候補を反証し、誤検出・承認済みの意図・今回の範囲外を区別する。過去の却下も今回の条件で再確認する。
- **一般化しない制限**：後日修正は問題なしを意味しない。仕様不足は却下理由へ押し込まず、判定保留として扱う。

## QD5

**正式タイトル**：Documentation & design integrations — Qodo Documentation

**URL**：https://docs.qodo.ai/integrations/documentation-and-design-integrations

- **公式資料の事実**：仕様・デザイン文書をレビューへ取り込む。仕様文書とデザイン文書は各1件までで、同種URLが複数なら最初だけを処理する。
- **採用する原則（編集判断）**：参照予定資料と実際に読めた資料の差を記録し、複数仕様の優先順位・更新決定・競合を確認する。
- **一般化しない制限**：文書数制限を本Skillへ持ち込まない。リンクを並べただけで全資料を確認済みにしない。

## CU2

**正式タイトル**：Reviewing Code with Cursor — Cursor Docs

**URL**：https://cursor.com/for/code-review

- **公式資料の事実**：外部連携でIssue等の文脈を取得できると説明し、リンクIssueを取り寄せ、要求と実装を比較する依頼例を示す。
- **採用する原則（編集判断）**：仕様レビューでは変更コードから要求を逆算せず、PBI本文・受入条件を明示的に取得して照合する。
- **一般化しない制限**：連携の存在は取得成功の保証ではない。例示されたレビュー規則をRails全般の必須規則にはしない。

## GH1

**正式タイトル**：Application card: GitHub Copilot Agents — GitHub Docs

**URL**：https://docs.github.com/en/copilot/responsible-use/agents

- **公式資料の事実**：コードレビューには見逃し・誤検出があり、修正案も意味・構文・安全性や問題解決の点で誤る場合があると説明し、出力の検討と検証を求める。
- **採用する原則（編集判断）**：指摘を仮説として実装・要求・再現条件で確かめ、修正方向にも副作用がないか確認する。未実施の検証を実施済みにしない。
- **一般化しない制限**：全AIレビューの誤検出率や性能を定量化する資料ではない。自動修正の実行許可も意味しない。

## GP2

**正式タイトル**：Customization — Graphite

**URL**：https://graphite.com/docs/ai-review-customization

- **公式資料の事実**：1規則を1つの具体的関心事へ絞り、望ましくない例・望ましい例・理由を示す方法を推奨する。広すぎる除外は正当な指摘も消すと説明する。
- **採用する原則（編集判断）**：要求やレビュー原則は適用条件を明確にし、対照例と理由で解釈を固定する。例外は対象と理由を限定する。
- **一般化しない制限**：製品内の規則設定方式や例示されたDB方針は一般的なRails要件として採用しない。

## GT1

**正式タイトル**：Graph-based Codebase Context — Greptile

**URL**：https://www.greptile.com/docs/how-greptile-works/graph-based-codebase-context

- **公式資料の事実**：関数呼出、参照、依存関係、呼出元、利用箇所、類似処理を探索し、変更の文脈として扱う仕組みを説明する。
- **採用する原則（編集判断）**：差分だけで業務動作を断定せず、入口・呼出元・呼出先・副作用を追い、PBIの期待結果まで到達するか確認する。
- **一般化しない制限**：完全なコードグラフや全影響の発見を本Skillが保証するとはしない。動的なRails呼出等は別途証拠を確認する。

## GL1

**正式タイトル**：Code Review Flow — GitLab Docs

**URL**：https://docs.gitlab.com/user/duo_agent_platform/flows/foundational_flows/code_review/

- **公式資料の事実**：差分を起点に周辺ファイル・テスト・依存を事前取得し、レビューへ渡す。レビュー段階では追加取得できず、取得量の上限と切捨ても存在する。
- **採用する原則（編集判断）**：差分から必要な周辺文脈を取得し、欠落や切捨てが判定へ与える影響を残す。未取得を実装不存在と扱わない。
- **一般化しない制限**：製品の数値上限、段階構成、追跡するコメント範囲を本Skillへ移植しない。可能なら必要資料を追加取得する。
