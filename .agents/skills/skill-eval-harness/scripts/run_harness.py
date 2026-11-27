#!/usr/bin/env python3
"""Skill triggering evaluation scorer.

This script does NOT execute any tasks itself and never spawns a `claude`
CLI process or calls a model API. Task execution happens earlier, inside the
calling Claude Code session, via the built-in **Agent tool** (see SKILL.md
step 3): for each task/run, the assistant spawns a subagent with the task's
`user_message` as its prompt. That subagent has the same skill access as a
real session, so it naturally triggers (or doesn't trigger) the skill under
test. Each Agent tool call returns an `agent_id`; the assistant records these
into a "runs manifest" JSON file.

This script then, for each manifest entry:
  1. Locates that subagent's transcript on disk by agent_id
     (~/.claude/projects/**/subagents/agent-<agent_id>.jsonl)
  2. Scans it for a `Skill` tool_use block naming the skill under test
     -> that is what "fired" means
  3. Compares fired vs expected_fire and deterministically assigns
     verdict + failure category (no model call, no judge)
  4. Appends the result to output-dir/results.json

Usage:
  python run_harness.py \
    --skill-path /path/to/skill \
    --tasks tasks.json \
    --runs-manifest runs_manifest.json \
    --output results/

Runs manifest format (produced by the assistant while spawning agents):
  [
    {"task_id": "pos_01", "run_idx": 0, "agent_id": "aa437789e6b78e686"},
    {"task_id": "pos_01", "run_idx": 1, "agent_id": "bb12ff0..."},
    ...
  ]

Requires: Python 3.10+ (standard library only). No `claude` CLI, no API key,
no SDK package — the only dependency is being able to read
~/.claude/projects on the local disk, which is the same machine this script
and the calling Claude Code session both run on.

Caveat: the subagent-transcript path layout under ~/.claude/projects is an
internal Claude Code storage convention, not a documented public contract.
If a future Claude Code version changes it, update `find_transcript` below.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


# --- Data structures ----------------------------------------------------------


@dataclass
class Task:
    id: str
    category: str
    user_message: str
    expected_fire: bool
    rationale: str


@dataclass
class RunResult:
    task_id: str
    run_idx: int
    fired: bool
    expected_fire: bool
    verdict: str  # "pass" | "fail"
    failure_category: str | None
    reasoning: str
    duration_s: float


# --- Transcript lookup + fired detection ---------------------------------------


def find_transcript(agent_id: str) -> Path | None:
    """Locate the JSONL transcript for a subagent spawned via the Agent tool."""
    root = Path.home() / ".claude" / "projects"
    matches = list(root.rglob(f"agent-{agent_id}.jsonl"))
    if not matches:
        return None
    # Prefer the most recently modified match in the unlikely case of a
    # collision across projects/sessions.
    return max(matches, key=lambda p: p.stat().st_mtime)


def load_transcript_events(transcript_path: Path) -> list[dict]:
    events: list[dict] = []
    with transcript_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def detect_fired(events: list[dict], skill_name: str) -> bool:
    """Return True if the transcript contains a Skill tool_use for this skill.

    Skills are invoked via a dedicated `Skill` tool call with
    `input = {"skill": "<skill-name>"}` — that is the "fired" signal.
    """
    for event in events:
        if event.get("type") != "assistant":
            continue
        message = event.get("message") or {}
        for block in message.get("content", []) or []:
            if block.get("type") != "tool_use":
                continue
            if block.get("name") == "Skill" and (block.get("input") or {}).get(
                "skill"
            ) == skill_name:
                return True
    return False


def compute_duration_s(events: list[dict]) -> float:
    """Approximate run duration from the transcript's own event timestamps."""
    timestamps = []
    for event in events:
        ts = event.get("timestamp")
        if not ts:
            continue
        try:
            timestamps.append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
        except ValueError:
            continue
    if len(timestamps) < 2:
        return 0.0
    return round((max(timestamps) - min(timestamps)).total_seconds(), 2)


# --- Deterministic scoring -----------------------------------------------------


def classify(task: Task, fired: bool) -> tuple[str, str | None, str]:
    """Derive (verdict, failure_category, reasoning) mechanically.

    No model call: verdict and category follow directly from fired vs
    expected_fire. `reasoning` just surfaces the task's own rationale so the
    4.3 manual-review step has something concrete to read per failing task.
    """
    if fired == task.expected_fire:
        return "pass", None, ""
    if fired and not task.expected_fire:
        return (
            "fail",
            "description_too_broad",
            f"Fired for \"{task.user_message}\" but expected_fire=false. "
            f"Task rationale: {task.rationale}",
        )
    return (
        "fail",
        "description_too_narrow",
        f"Did not fire for \"{task.user_message}\" but expected_fire=true. "
        f"Task rationale: {task.rationale}",
    )


# --- Skill metadata -----------------------------------------------------------


def read_skill_frontmatter(skill_md_path: Path) -> tuple[str, str]:
    """Parse YAML frontmatter from SKILL.md. Returns (name, description)."""
    text = skill_md_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{skill_md_path} has no YAML frontmatter")
    end = text.find("\n---", 3)
    if end == -1:
        raise ValueError(f"{skill_md_path} frontmatter not terminated")
    front = text[3:end].strip()
    # Minimal YAML: name: ..., description: ... (may span multiple lines)
    name = ""
    description_lines: list[str] = []
    current_key: str | None = None
    for raw in front.splitlines():
        if raw.startswith("name:"):
            name = raw.split(":", 1)[1].strip()
            current_key = "name"
        elif raw.startswith("description:"):
            description_lines.append(raw.split(":", 1)[1].strip())
            current_key = "description"
        elif current_key == "description" and (
            raw.startswith(" ") or raw.startswith("\t")
        ):
            description_lines.append(raw.strip())
    description = " ".join(line for line in description_lines if line)
    return name, description


# --- Loading -------------------------------------------------------------------


def load_tasks(tasks_path: Path) -> list[Task]:
    raw = json.loads(tasks_path.read_text(encoding="utf-8"))
    # Accept either {"tasks": [...]} or a bare list
    items = raw["tasks"] if isinstance(raw, dict) and "tasks" in raw else raw
    tasks = []
    for item in items:
        tasks.append(
            Task(
                id=item["id"],
                category=item["category"],
                user_message=item["user_message"],
                expected_fire=bool(item["expected_fire"]),
                rationale=item.get("rationale", ""),
            )
        )
    # Basic validation
    seen = set()
    for t in tasks:
        if t.id in seen:
            raise ValueError(f"Duplicate task id: {t.id}")
        seen.add(t.id)
        if t.category not in {"positive", "obvious_negative", "boundary_negative"}:
            raise ValueError(f"Invalid category for {t.id}: {t.category}")
    return tasks


def load_manifest(manifest_path: Path) -> list[dict]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = raw["runs"] if isinstance(raw, dict) and "runs" in raw else raw
    for entry in entries:
        for key in ("task_id", "run_idx", "agent_id"):
            if key not in entry:
                raise ValueError(f"Manifest entry missing '{key}': {entry}")
    return entries


# --- Main loop ----------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--skill-path",
        required=True,
        type=Path,
        help="Directory containing SKILL.md for the skill under test",
    )
    parser.add_argument("--tasks", required=True, type=Path, help="Path to tasks.json")
    parser.add_argument(
        "--runs-manifest",
        required=True,
        type=Path,
        help="Path to the runs manifest (task_id/run_idx/agent_id triples) "
        "produced while spawning Agent-tool runs",
    )
    parser.add_argument(
        "--output", required=True, type=Path, help="Output directory (will be created)"
    )
    args = parser.parse_args()

    skill_md = args.skill_path / "SKILL.md"
    if not skill_md.is_file():
        sys.stderr.write(f"ERROR: {skill_md} not found\n")
        return 1

    skill_name, skill_description = read_skill_frontmatter(skill_md)
    print(f"[harness] Skill under test: {skill_name}")
    print(f"[harness] SKILL.md path:    {skill_md.resolve()}")

    tasks = load_tasks(args.tasks)
    tasks_by_id = {t.id: t for t in tasks}
    manifest = load_manifest(args.runs_manifest)
    print(f"[harness] Loaded {len(tasks)} tasks, {len(manifest)} manifest entries")

    args.output.mkdir(parents=True, exist_ok=True)
    results_path = args.output / "results.json"

    results: list[RunResult] = []
    skipped = 0

    for i, entry in enumerate(manifest, start=1):
        task = tasks_by_id.get(entry["task_id"])
        if task is None:
            sys.stderr.write(
                f"[harness] WARNING: manifest entry {i} references unknown "
                f"task_id={entry['task_id']!r}, skipping\n"
            )
            skipped += 1
            continue

        transcript_path = find_transcript(entry["agent_id"])
        if transcript_path is None:
            sys.stderr.write(
                f"[harness] WARNING: no transcript found for agent_id="
                f"{entry['agent_id']!r} (task={task.id}, run={entry['run_idx']}), "
                "skipping\n"
            )
            skipped += 1
            continue

        events = load_transcript_events(transcript_path)
        fired = detect_fired(events, skill_name)
        duration = compute_duration_s(events)
        verdict, category, reasoning = classify(task, fired)

        rr = RunResult(
            task_id=task.id,
            run_idx=entry["run_idx"],
            fired=fired,
            expected_fire=task.expected_fire,
            verdict=verdict,
            failure_category=category,
            reasoning=reasoning,
            duration_s=duration,
        )
        results.append(rr)

        status = "✓" if verdict == "pass" else "✗"
        print(
            f"[harness] {i}/{len(manifest)} {status} {task.id} run={entry['run_idx']} "
            f"fired={fired} expected={task.expected_fire}"
        )

        # Persist incrementally so a crash doesn't lose work
        _write_results(results_path, skill_name, skill_description, tasks, results)

    if skipped:
        print(f"[harness] {skipped} manifest entries skipped (see warnings above)")
    print(f"\n[harness] Done. Results: {results_path}")
    print(
        f"[harness] Run `python scripts/summarize.py --results {results_path}` to see aggregates."
    )
    return 0


def _write_results(
    path: Path,
    skill_name: str,
    skill_description: str,
    tasks: list[Task],
    results: list[RunResult],
) -> None:
    runs_per_task = round(len(results) / len(tasks)) if tasks else 0
    payload = {
        "skill_name": skill_name,
        "skill_description": skill_description,
        "runs_per_task": runs_per_task,
        "tasks": [asdict(t) for t in tasks],
        "results": [asdict(r) for r in results],
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
