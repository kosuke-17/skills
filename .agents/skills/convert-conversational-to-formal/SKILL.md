---
name: convert-conversational-to-formal
description: Converts conversational or spoken language to formal written text suitable for blog posts and documentation. Use when editing markdown files, blog posts, or documentation that contains conversational expressions, questions, or informal language that should be formalized.
---

# Convert Conversational to Formal Writing

## Purpose

This skill helps convert conversational or spoken language into formal written text appropriate for blog posts, documentation, and articles. It identifies and transforms informal expressions, questions, and conversational patterns into professional written language.

## Key Transformations

### 1. Remove Conversational Endings

Remove informal sentence endings that are characteristic of spoken language:

- 「〜ですね」「〜ですよね」→ Remove or convert to declarative statements
- 「〜でしょうか？」→ Remove or convert to statements
- 「いかがでしょうか？」→ Remove or convert to suggestions/recommendations

**Example:**
- Before: 「具体的に挙げられた9つの業務ステップは、開発の現場で最も「濃い」部分ですね。」
- After: 「開発現場における9つの業務ステップは、開発プロセスの核心部分です。」

### 2. Convert Questions to Statements

Transform rhetorical questions or conversational questions into declarative statements or recommendations:

- 「〜してみるのはいかがでしょうか？」→ 「〜することが有効です。」
- 「〜することも可能ですが、いかがでしょうか？」→ 「〜することで、〜できます。」

**Example:**
- Before: 「このワークフローを、例えば**Mermaid形式の図解（フローチャート）**にして出力することも可能ですが、いかがでしょうか？」
- After: 「このワークフローを**Mermaid形式の図解（フローチャート）**として可視化することで、より理解しやすく共有しやすい形にできます。」

### 3. Remove Direct Addresses

Remove references to specific conversations or interactions:

- 「前回挙げていただいた」→ 「開発現場で行われる」
- 「具体的に挙げられた」→ 「開発現場における」
- 「〜していただいた」→ Remove or use general terms

**Example:**
- Before: 「前回挙げていただいた業務内容は、SDLCの...」
- After: 「開発現場で行われる業務は、SDLCの...」

### 4. Convert Proposals to Formal Sections

Transform conversational proposals into formal article sections:

- 「💡 次のステップへの提案:」→ 「## 次のステップ」
- Remove question endings from proposals
- Convert suggestions to declarative statements

**Example:**
- Before: 
  ```
  > **💡 次のステップへの提案:**
  > このSDLCの考え方を使って、**「今のチームにおける各工程の課題」**を整理してみるのはいかがでしょうか？
  ```

- After:
  ```
  ## 次のステップ
  
  このSDLCの考え方を使って、**「チームにおける各工程の課題」**を整理することが有効です。
  ```

### 5. General Conversational Patterns

Identify and transform other conversational patterns:

- 「〜ですね」→ Remove or convert to 「〜です」
- 「〜ですよね」→ Remove or convert to 「〜です」
- 「〜でしょうか？」→ Remove or convert to statements
- 「〜してみましょうか？」→ 「〜します。」
- 「〜いたしますか？」→ Remove or convert to recommendations

## Workflow

When converting conversational text to formal writing:

1. **Identify conversational elements**: Look for question marks, informal endings, direct addresses, and conversational markers
2. **Transform questions**: Convert rhetorical questions to statements or recommendations
3. **Remove conversational endings**: Eliminate 「〜ですね」「〜ですよね」「〜でしょうか？」 patterns
4. **Generalize references**: Replace specific conversation references with general terms
5. **Restructure proposals**: Convert conversational proposals into formal article sections
6. **Maintain meaning**: Ensure the core message and information remain intact
7. **Verify tone**: Confirm the text reads as professional documentation or blog content

## Examples

### Example 1: Conversational Introduction

**Before:**
```
エンジニア組織でAgentic Coding（エージェンティック・コーディング）を導入し、その成果を可視化しようとする試みは非常に先進的で素晴らしいですね。

「単なるAIによる補完（Copilot型）」と「Agentic（自律型）」の境界線を明確にすることが、正確な指標作りの第一歩になります。まずはその定義と実態について整理します。
```

**After:**
```
AIによるコード生成ツールが普及する中、「単なるAIによる補完（Copilot型）」と「Agentic（自律型）」の違いが注目されています。本記事では、Agentic Codingの定義と実態について整理します。
```

### Example 2: Conversational Conclusion

**Before:**
```
まずはこの「定義」の部分で、組織内の認識とズレがないか確認するのが良さそうです。

次は、**「これらの活動をどうやって数値化するか（具体的なメトリクス案）」**について深掘りしましょうか？それとも、**「現在世の中で使われている主要なAgenticツールの調査」**から進めますか？
```

**After:**
```
## まとめ

Agentic Codingは、AIが単なるコード補完を超えて、自律的な意思決定と一連のタスク遂行を行う開発スタイルです。Copilot型との違いを理解し、実際の開発現場でどのような活動がAgenticなのかを把握することで、より効果的なAI活用が可能になります。

生産性を測る際は、時間（Speed）、自律度（Autonomy）、守備範囲（Scope）、サイクル（Iteration）といった観点からデータを収集し、効果を可視化することが重要です。
```

## Notes

- Preserve technical accuracy and specific terminology
- Maintain the logical flow and structure of the original content
- Keep examples, code snippets, and data tables unchanged
- Ensure the converted text reads naturally as formal documentation
- When in doubt, prefer declarative statements over questions
