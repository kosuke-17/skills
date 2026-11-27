#!/usr/bin/env python3
"""product-orchestrate 用 トリガー精度ラッパ (サンドボックス文脈を中立化した独自版).

共有ツール skill-eval-harness/run_harness.py には、現行 Claude Code (2.x) と
噛み合わない点があるため、それを避けたトリガー判定だけの薄いラッパ。
実測で判明した3つの問題を、この実装で個別に解決している。

  問題① 発火検出が古い: 旧ハーネスは SKILL.md の絶対パスをトレースから探すが、
         現行の skill 発火は `Skill` ツール呼び出し {"skill":"<name>"} として現れ、
         パスは出ない → 常に fired=False。
         → `Skill` ツール名 + input.skill 一致で検出 (_event_fires)。
  問題② 重量級 skill の暴走: オーケストレーター系 skill は発火後にパイプライン全体を走らせるため、
         素朴に待つとタイムアウトし、負例では偽 pass、正例では観測消失になる。
         → stream-json を1行ずつ観測し、発火を見た瞬間に即 kill (observe_firing)。
  問題③ 測定条件で発火挙動が変わる (最重要): --max-turns を絞りすぎたり変更系ツールを
         禁止すると、positive すら発火しなくなる (発火前に探索で打ち切られる/そもそも
         起動を諦める)。つまり「安全のための制限」が測定対象を歪める。
         → 自然なツール環境のまま、実行を隔離サンドボックス (空の一時 dir に対象 skill
           だけ symlink) で行う (build_sandbox)。書き込みはサンドボックスに閉じ、
           実リポジトリは一切変更されない。max-turns は 5 (探索してから発火も捕捉)。

judge は使わない。pass/fail は決定論 (fired == expected_fire)。
失敗分類も fired/expected から機械導出するので ANTHROPIC_API_KEY は不要
(claude CLI のサブスク認証だけで完結、API 課金なし)。

出力 results.json は skill-eval-harness/scripts/summarize.py と互換。
集計はそのまま:
  python .agents/skills/skill-eval-harness/scripts/summarize.py --results <out>/results.json

Usage:
  python run_trigger_eval.py \
    --skill-path .agents/skills/product-orchestrate \
    --skill-name product-orchestrate \
    --tasks .agents/skills/product-orchestrate/eval/tasks.json \
    --output .agents/skills/product-orchestrate/eval/results/ \
    --runs-per-task 3
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def read_skill_name(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8")
    for raw in text.splitlines():
        if raw.startswith("name:"):
            return raw.split(":", 1)[1].strip()
    raise ValueError(f"no name: in {skill_md} frontmatter")


def _event_fires(event: dict, skill_name: str, target_path: str) -> bool:
    """1つの stream-json イベントが対象skillの発火を示すか。"""
    if event.get("type") != "assistant":
        return False
    for b in (event.get("message", {}).get("content") or []):
        if b.get("type") != "tool_use":
            continue
        inp = b.get("input", {}) or {}
        name = b.get("name", "")
        # 現行方式: Skill ツール名 + input の skill/name/command が一致
        if name.lower() == "skill":
            called = str(inp.get("skill") or inp.get("name") or inp.get("command") or "")
            if called == skill_name:
                return True
        # 後方互換: 何らかのツール input に SKILL.md 絶対パスが出た旧挙動
        if target_path in json.dumps(inp, ensure_ascii=False):
            return True
    return False


def build_sandbox(skill_path: Path, skill_name: str) -> Path:
    """隔離サンドボックスを作る。実リポジトリを一切変更させないための土台。

    なぜサンドボックスか (この eval で判明した方法論上の要点):
      - ツールを禁止すると発火挙動そのものが変わる (positive が発火しなくなる)。
        → 忠実な測定には「自然なツール環境」が要る。
      - しかし自然なツールを実リポジトリで許すと、発火後のパイプラインや
        直接作業でファイルを変更しうる。
      - 解決: 空の一時ディレクトリを cwd にして claude を走らせ、対象 skill だけを
        .claude/skills/<name> に symlink で発見可能にする。書き込みはサンドボックス内に
        隔離され、発火判定 (Skill ツール呼び出し) は自然に観測できる。
    """
    sb = Path(tempfile.mkdtemp(prefix=f"trigeval-{skill_name}-"))
    (sb / ".claude" / "skills").mkdir(parents=True)
    (sb / ".claude" / "skills" / skill_name).symlink_to(skill_path.resolve())
    (sb / "CLAUDE.md").write_text("# sandbox project\nPersonal product development workspace.\n", encoding="utf-8")
    return sb


def observe_firing(user_message: str, skill_name: str, skill_md: Path, timeout: int,
                   max_turns: int, cwd: Path) -> tuple[bool, str]:
    """claude -p を stream-json でストリーム観測し、発火を見た瞬間に即 kill する。

    cwd は隔離サンドボックス。自然なツール環境 (制限なし) で観測するので発火挙動が歪まない。
    重量級 skill が発火後にパイプラインを走らせても、発火検出時点で止めるので
    タイムアウト暴走 (= 負例の偽pass) を構造的に防ぐ。max_turns で「探索してから発火」も捕捉。

    Returns (fired, note). note は 'fired-early' / 'ended-nofire' / 'timeout'.
    """
    target_path = str(skill_md.resolve())
    cmd = [
        "claude", "-p", user_message,
        "--output-format", "stream-json",
        "--verbose",
        "--max-turns", str(max_turns),
    ]
    try:
        proc = subprocess.Popen(
            cmd, cwd=str(cwd),
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1,
        )
    except FileNotFoundError:
        sys.stderr.write("ERROR: `claude` CLI not found on PATH.\n")
        raise

    deadline = time.monotonic() + timeout
    fired = False
    try:
        for line in proc.stdout:  # type: ignore[union-attr]
            line = line.strip()
            if line:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    event = None
                if event and _event_fires(event, skill_name, target_path):
                    fired = True
                    break  # 発火確定。パイプラインを走らせる前に打ち切る
            if time.monotonic() > deadline:
                proc.kill()
                return False, "timeout"
    finally:
        if proc.poll() is None:
            proc.kill()
        try:
            proc.wait(timeout=10)
        except Exception:
            pass
    return (True, "fired-early") if fired else (False, "ended-nofire")


def derive_category(fired: bool, expected: bool) -> str | None:
    if fired == expected:
        return None
    return "description_too_broad" if fired and not expected else "description_too_narrow"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill-path", required=True, type=Path, help="SKILL.md を含むディレクトリ")
    ap.add_argument("--skill-name", default=None, help="skill 名 (省略時は frontmatter から)")
    ap.add_argument("--tasks", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path, help="出力ディレクトリ (results.json を書く)")
    ap.add_argument("--runs-per-task", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=120, help="1回あたりの上限秒 (default 120)")
    ap.add_argument("--max-turns", type=int, default=5, help="claude -p の最大ターン (default 5: 探索してから発火も捕捉)")
    ap.add_argument("--limit", type=int, default=None, help="先頭 N タスクだけ (スモーク用)")
    args = ap.parse_args()

    skill_md = args.skill_path / "SKILL.md"
    if not skill_md.is_file():
        sys.stderr.write(f"ERROR: {skill_md} not found\n")
        return 1
    skill_name = args.skill_name or read_skill_name(skill_md)
    _, skill_description = skill_name, ""
    # description (summarize 表示用) を frontmatter から拾う
    txt = skill_md.read_text(encoding="utf-8")
    desc_lines, cur = [], None
    for raw in txt.split("\n---", 1)[0].splitlines():
        if raw.startswith("description:"):
            desc_lines.append(raw.split(":", 1)[1].strip()); cur = "desc"
        elif cur == "desc" and (raw.startswith(" ") or raw.startswith("\t")):
            desc_lines.append(raw.strip())
        elif raw and not raw.startswith(("description:", " ", "\t")):
            cur = None
    skill_description = " ".join(d for d in desc_lines if d)

    raw = json.loads(args.tasks.read_text(encoding="utf-8"))
    tasks = raw["tasks"] if isinstance(raw, dict) and "tasks" in raw else raw
    if args.limit:
        tasks = tasks[: args.limit]

    sandbox = build_sandbox(args.skill_path, skill_name)
    print(f"[trigger-eval] skill:   {skill_name}")
    print(f"[trigger-eval] sandbox: {sandbox}  (自然ツール・変更は隔離)")
    print(f"[trigger-eval] tasks:   {len(tasks)} x {args.runs_per_task} runs (max-turns {args.max_turns}, no judge)")

    args.output.mkdir(parents=True, exist_ok=True)
    results_path = args.output / "results.json"
    results = []
    total = len(tasks) * args.runs_per_task
    done = 0
    try:
      for t in tasks:
        expected = bool(t["expected_fire"])
        for run_idx in range(args.runs_per_task):
            done += 1
            t0 = time.monotonic()
            fired, note = observe_firing(t["user_message"], skill_name, skill_md,
                                         timeout=args.timeout, max_turns=args.max_turns,
                                         cwd=sandbox)
            dur = time.monotonic() - t0
            if note == "timeout":
                # ストリーム検出で発火は即killするので、ここに来るのは「1ターン内で発火せず
                # かつ観測がtimeoutまで終わらなかった」異常ケース。観測不能として明示する。
                reasoning = f"[deterministic] no-judge; OBSERVATION TIMEOUT at {args.timeout}s (uncertain, treat as no-fire)"
            else:
                reasoning = f"[deterministic] no-judge; fired={fired} ({note}) expected={expected} via streamed Skill-tool detection"
            verdict = "pass" if fired == expected else "fail"
            results.append({
                "task_id": t["id"],
                "run_idx": run_idx,
                "fired": fired,
                "expected_fire": expected,
                "verdict": verdict,
                "failure_category": derive_category(fired, expected) if verdict == "fail" else None,
                "reasoning": reasoning,
                "duration_s": round(dur, 2),
            })
            mark = "✓" if verdict == "pass" else "✗"
            print(f"[trigger-eval] {done}/{total} {mark} {t['id']} run={run_idx} fired={fired} expected={expected} ({dur:.1f}s)")
            # 逐次保存 (クラッシュ耐性)
            payload = {
                "skill_name": skill_name,
                "skill_description": skill_description,
                "judge_model": "none (deterministic, no judge)",
                "runs_per_task": args.runs_per_task,
                "tasks": [
                    {"id": x["id"], "category": x["category"], "user_message": x["user_message"],
                     "expected_fire": bool(x["expected_fire"]), "rationale": x.get("rationale", "")}
                    for x in tasks
                ],
                "results": results,
            }
            results_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)

    print(f"\n[trigger-eval] done -> {results_path}")
    print(f"[trigger-eval] summarize: python .agents/skills/skill-eval-harness/scripts/summarize.py --results {results_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
