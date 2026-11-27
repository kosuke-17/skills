#!/usr/bin/env node
// audit.mjs — Skillの静的品質チェック(定量評価)
//
// 対象SkillのSKILL.mdを解析し、機械的に判定できるチェック項目の合否を出す。
// API不要・高速。LLMによる定性評価(rubric.md)とは独立。
//
// 使い方:
//   node audit.mjs <skill-dir-or-SKILL.md>
//   node audit.mjs <path> --json      # 機械可読なJSONのみ出力
//
// 終了コード: error水準の未達があれば 1、それ以外は 0。

import { readFileSync, existsSync, statSync, readdirSync } from "node:fs";
import { join, dirname, resolve, relative } from "node:path";

// --- 引数 --------------------------------------------------------------------

const args = process.argv.slice(2);
const jsonOnly = args.includes("--json");
const target = args.find((a) => !a.startsWith("--"));

if (!target) {
  console.error("usage: node audit.mjs <skill-dir-or-SKILL.md> [--json]");
  process.exit(2);
}

const skillMdPath = target.endsWith(".md") ? resolve(target) : resolve(target, "SKILL.md");
if (!existsSync(skillMdPath)) {
  console.error(`SKILL.md not found: ${skillMdPath}`);
  process.exit(2);
}
const skillDir = dirname(skillMdPath);
const raw = readFileSync(skillMdPath, "utf-8");

// --- frontmatter解析 ---------------------------------------------------------

function parseFrontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n?/);
  if (!m) return { fm: null, body: text };
  const fm = {};
  for (const line of m[1].split("\n")) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (kv) fm[kv[1]] = kv[2].trim();
  }
  return { fm, body: text.slice(m[0].length) };
}

const { fm, body } = parseFrontmatter(raw);
const bodyLines = body.split("\n").length;

// コードフェンス(```/~~~)とインラインコード(`code`)を除去した「検査用テキスト」。
// 壊れリンク・Windowsパス・西暦チェックは、解説やコード例として意図的に書かれた
// 文字列を実コンテンツと誤検出しないよう、この scanText に対して行う(表示用の body とは分離)。
const scanText = body
  .replace(/```[\s\S]*?```/g, "")
  .replace(/~~~[\s\S]*?~~~/g, "")
  .replace(/`[^`\n]*`/g, "");

// --- チェック定義 ------------------------------------------------------------
// severity: "error"(致命/規約違反) | "warn"(改善推奨)
// weight: スコア配点。error=2, warn=1。

const checks = [];
function check(id, severity, ok, message, detail) {
  checks.push({ id, severity, status: ok === null ? "skip" : ok ? "pass" : "fail", message, detail: detail || "" });
}

const RESERVED = ["anthropic", "claude"];

// メタデータ
check("frontmatter_present", "error", !!fm, "frontmatterが存在する");
const name = fm?.name || "";
const desc = fm?.description || "";

check("name_present", "error", !!name, "nameフィールドがある");
check("name_length", "error", name ? name.length <= 64 : null, "nameは64文字以下", `len=${name.length}`);
check("name_charset", "error", name ? /^[a-z0-9-]+$/.test(name) : null,
  "nameは小文字・数字・ハイフンのみ", name);
check("name_no_reserved", "warn", name ? !RESERVED.some((w) => name.includes(w)) : null,
  "nameに予約語(anthropic/claude)を含まない", name);
check("name_gerund", "warn", name ? /ing(-|$)/.test(name) : null,
  "name は動名詞形(動詞+ing)が推奨", name);

check("desc_present", "error", !!desc, "descriptionフィールドがある");
check("desc_length", "error", desc ? desc.length <= 1024 : null, "descriptionは1024文字以下", `len=${desc.length}`);
check("desc_no_xml", "error", desc ? !/<[^>]+>/.test(desc) : null, "descriptionにXMLタグを含まない");
// WHEN: トリガー語の有無(日英)
const whenPat = /(際に|ときに|とき|したい|して」|リクエスト|使用してください|使う|when |use this|use when|triggers?)/i;
check("desc_has_when", "warn", desc ? whenPat.test(desc) : null,
  "descriptionにWHEN(いつ使うか)が含まれる");
// WHAT: 機能を示す語(雑なヒューリスティック: 一定の長さ+助詞/動詞)
check("desc_has_what", "warn", desc ? desc.length >= 30 : null,
  "descriptionにWHAT(何をするか)を説明する十分な記述がある");
// 三人称: 一人称・お手伝い表現を避ける
const firstPersonPat = /(お手伝いできます|私が|することができます|あなたの)/;
check("desc_third_person", "warn", desc ? !firstPersonPat.test(desc) : null,
  "descriptionが三人称で書かれている(「お手伝いできます」等を避ける)");

// 本体構造
check("body_under_500", "error", bodyLines <= 500, "SKILL.md本体は500行以下", `lines=${bodyLines}`);

// Windowsパス(バックスラッシュ区切り)
const winPath = /[A-Za-z0-9_]\\[A-Za-z0-9_]/.test(scanText);
check("no_windows_path", "warn", !winPath, "Windowsスタイルのパス(\\)を使っていない");

// 時間依存情報: 「古い/legacy/deprecated」文脈外の西暦
const yearMatches = [...scanText.matchAll(/\b(20\d{2})\b/g)];
const hasLegacyContext = /(古い|レガシー|legacy|deprecated|非推奨)/i.test(body);
check("no_timesensitive", "warn", yearMatches.length === 0 || hasLegacyContext,
  "時間依存情報(西暦)が無い、または「古いパターン」文脈にある",
  yearMatches.length ? `years=${[...new Set(yearMatches.map((m) => m[1]))].join(",")}` : "");

// 参照リンク: 相対mdリンクが実在し、1階層浅いか
const linkPat = /\[[^\]]+\]\(([^)]+)\)/g;
const brokenLinks = [];
const deepLinks = [];
for (const m of scanText.matchAll(linkPat)) {
  let href = m[1].trim();
  if (/^(https?:|mailto:|#)/.test(href)) continue;
  href = href.split("#")[0];
  if (!href) continue;
  const abs = resolve(skillDir, href);
  if (!existsSync(abs)) {
    brokenLinks.push(href);
    continue;
  }
  // 1階層深さ: skillDirからの相対が2階層以上(scripts/a/b.md など)を警告対象にはしない。
  // ここでは「壊れていないか」を主に見る。
}
check("links_resolve", "error", brokenLinks.length === 0,
  "本文中の相対リンクが全て実在する",
  brokenLinks.length ? `broken=${brokenLinks.join(", ")}` : "");

// 段階的開示: 本体が長い(>250行)のに参照ファイルが無い場合は警告
const refFiles = listFiles(skillDir).filter((f) => f !== "SKILL.md" && f.endsWith(".md"));
check("progressive_disclosure", "warn",
  bodyLines <= 250 ? true : refFiles.length > 0,
  "本体が長い場合は詳細を別ファイルに分割している",
  `bodyLines=${bodyLines}, refMdFiles=${refFiles.length}`);

function listFiles(dir, base = dir) {
  const out = [];
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...listFiles(p, base));
    else out.push(relative(base, p));
  }
  return out;
}

// --- スコア集計 --------------------------------------------------------------

const W = { error: 2, warn: 1 };
let earned = 0;
let total = 0;
for (const c of checks) {
  if (c.status === "skip") continue;
  total += W[c.severity];
  if (c.status === "pass") earned += W[c.severity];
}
const score = total ? Math.round((earned / total) * 100) : 0;

const errorFails = checks.filter((c) => c.severity === "error" && c.status === "fail");
const warnFails = checks.filter((c) => c.severity === "warn" && c.status === "fail");

const result = {
  skill: name || "(unknown)",
  path: relative(process.cwd(), skillMdPath),
  bodyLines,
  descLength: desc.length,
  score,
  earned,
  total,
  errorFailCount: errorFails.length,
  warnFailCount: warnFails.length,
  checks,
};

// --- 出力 --------------------------------------------------------------------

if (jsonOnly) {
  console.log(JSON.stringify(result, null, 2));
} else {
  const icon = { pass: "✅", fail: "❌", skip: "⚪️" };
  console.log(`\n# 静的品質チェック: ${result.skill}`);
  console.log(`定量スコア: ${score}/100  (error未達 ${errorFails.length}, warn未達 ${warnFails.length})`);
  console.log(`本体行数: ${bodyLines} / description長: ${desc.length}\n`);
  for (const c of checks) {
    const sev = c.severity === "error" ? "[E]" : "[W]";
    const detail = c.detail ? `  — ${c.detail}` : "";
    console.log(`${icon[c.status]} ${sev} ${c.message}${detail}`);
  }
  console.log("");
}

process.exit(errorFails.length > 0 ? 1 : 0);
