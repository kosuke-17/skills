#!/usr/bin/env python3
"""Summarize harness results.

Reads results.json produced by run_harness.py and prints:
  - Per-category pass rates (recall, obvious_negative no-fire rate, boundary_negative no-fire rate)
  - Failure taxonomy distribution
  - Per-task variance (flags tasks where runs disagree)
  - Optionally: reasoning samples for failing tasks

Also supports diffing two runs (--before / --after) to highlight
which tasks improved, regressed, or stayed the same.

Usage:
  python summarize.py --results results/results.json
  python summarize.py --results results/results.json --show-reasoning
  python summarize.py --before old.json --after new.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

CATEGORIES = ["positive", "obvious_negative", "boundary_negative"]


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


# --- Per-run aggregation ------------------------------------------------------


def per_task_aggregate(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Aggregate runs per task. Returns {task_id: {...}}."""
    tasks = {t["id"]: t for t in data["tasks"]}
    by_task: dict[str, list[dict]] = defaultdict(list)
    for r in data["results"]:
        by_task[r["task_id"]].append(r)

    out: dict[str, dict[str, Any]] = {}
    for tid, runs in by_task.items():
        task = tasks[tid]
        n = len(runs)
        fire_count = sum(1 for r in runs if r["fired"])
        pass_count = sum(1 for r in runs if r["verdict"] == "pass")
        out[tid] = {
            "task_id": tid,
            "category": task["category"],
            "expected_fire": task["expected_fire"],
            "user_message": task["user_message"],
            "rationale": task.get("rationale", ""),
            "runs": n,
            "fire_rate": fire_count / n if n else 0.0,
            "pass_rate": pass_count / n if n else 0.0,
            "failure_categories": Counter(
                r["failure_category"] for r in runs if r["failure_category"]
            ),
            "run_details": runs,
        }
    return out


def print_summary(data: dict[str, Any], show_reasoning: bool) -> None:
    agg = per_task_aggregate(data)
    print(f"Skill:       {data['skill_name']}")
    print(f"Tasks:       {len(agg)}   Runs per task: {data['runs_per_task']}")
    print()

    # --- Per-category rates ---
    print("=" * 68)
    print("PER-CATEGORY RATES")
    print("=" * 68)

    by_cat: dict[str, list[dict]] = defaultdict(list)
    for t in agg.values():
        by_cat[t["category"]].append(t)

    for cat in CATEGORIES:
        tasks = by_cat.get(cat, [])
        if not tasks:
            print(f"  {cat:24s}  (no tasks)")
            continue
        total_runs = sum(t["runs"] for t in tasks)
        total_pass = sum(t["pass_rate"] * t["runs"] for t in tasks)
        rate = total_pass / total_runs if total_runs else 0.0
        label = {
            "positive": "Recall (fire rate)",
            "obvious_negative": "Obvious-negative no-fire rate",
            "boundary_negative": "Boundary-negative no-fire rate",
        }[cat]
        print(f"  {cat:24s}  {rate:6.1%}  ({len(tasks)} tasks)   <- {label}")
    print()

    # --- Taxonomy distribution ---
    print("=" * 68)
    print("FAILURE TAXONOMY")
    print("=" * 68)
    tax: Counter[str] = Counter()
    for t in agg.values():
        tax.update(t["failure_categories"])
    if not tax:
        print("  (no failures)")
    else:
        total = sum(tax.values())
        for cat, n in tax.most_common():
            print(f"  {cat:28s}  {n:3d}  ({n / total:5.1%})")
    print()

    # --- Variance flag ---
    print("=" * 68)
    print("VARIANCE FLAGS (runs disagree on fire)")
    print("=" * 68)
    flaky = [t for t in agg.values() if 0 < t["fire_rate"] < 1]
    if not flaky:
        print("  (none; all tasks had consistent fire behavior across runs)")
    else:
        for t in sorted(flaky, key=lambda x: x["task_id"]):
            print(
                f"  {t['task_id']:14s}  fire_rate={t['fire_rate']:.2f}  "
                f"expected={t['expected_fire']}  [{t['category']}]"
            )
    print()

    # --- Failing tasks ---
    print("=" * 68)
    print("FAILING TASKS (any run failed)")
    print("=" * 68)
    failing = [t for t in agg.values() if t["pass_rate"] < 1.0]
    if not failing:
        print("  (none)")
    else:
        for t in sorted(failing, key=lambda x: (x["category"], x["task_id"])):
            cats = ", ".join(f"{k}={v}" for k, v in t["failure_categories"].items())
            print(
                f"  {t['task_id']:14s}  pass={t['pass_rate']:.2f}  "
                f"[{t['category']}]  {cats}"
            )
            if show_reasoning:
                seen_reasons = set()
                for r in t["run_details"]:
                    if r["verdict"] == "fail" and r["reasoning"] not in seen_reasons:
                        seen_reasons.add(r["reasoning"])
                        print(f"      user_message: {t['user_message']}")
                        print(f"      reasoning:    {r['reasoning']}")
                        print()
    print()


# --- Diff mode ----------------------------------------------------------------


def print_diff(before_data: dict[str, Any], after_data: dict[str, Any]) -> None:
    before = per_task_aggregate(before_data)
    after = per_task_aggregate(after_data)

    common = sorted(set(before) & set(after))
    only_before = sorted(set(before) - set(after))
    only_after = sorted(set(after) - set(before))

    improved: list[tuple[str, float, float]] = []
    regressed: list[tuple[str, float, float]] = []
    unchanged: list[str] = []

    for tid in common:
        b = before[tid]["pass_rate"]
        a = after[tid]["pass_rate"]
        if a > b:
            improved.append((tid, b, a))
        elif a < b:
            regressed.append((tid, b, a))
        else:
            unchanged.append(tid)

    print(f"Before: {before_data['skill_name']} ({len(before)} tasks)")
    print(f"After:  {after_data['skill_name']} ({len(after)} tasks)")
    print()

    print(f"IMPROVED  ({len(improved)}):")
    for tid, b, a in improved:
        print(f"  {tid:14s}  {b:.2f} -> {a:.2f}  [{after[tid]['category']}]")
    print()
    print(f"REGRESSED ({len(regressed)}):")
    for tid, b, a in regressed:
        print(f"  {tid:14s}  {b:.2f} -> {a:.2f}  [{after[tid]['category']}]")
    print(
        "  # Read the reasoning for each regressed task before celebrating average gains."
    )
    print()
    print(f"UNCHANGED ({len(unchanged)})")
    if only_before:
        print(f"\nOnly in before ({len(only_before)}): {', '.join(only_before)}")
    if only_after:
        print(f"\nOnly in after  ({len(only_after)}): {', '.join(only_after)}")


# --- CLI ----------------------------------------------------------------------


def main() -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--results", type=Path, help="Path to results.json")
    p.add_argument(
        "--show-reasoning",
        action="store_true",
        help="Print reasoning for failing tasks",
    )
    p.add_argument("--before", type=Path, help="Baseline results.json (for diff mode)")
    p.add_argument("--after", type=Path, help="New results.json (for diff mode)")
    args = p.parse_args()

    if args.before and args.after:
        print_diff(load(args.before), load(args.after))
        return 0

    if not args.results:
        p.error("Either --results, or both --before and --after, must be provided.")

    print_summary(load(args.results), show_reasoning=args.show_reasoning)
    return 0


if __name__ == "__main__":
    sys.exit(main())
