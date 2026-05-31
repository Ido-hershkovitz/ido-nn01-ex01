"""Batch scorer + report generator for broken-telephone runs.

The translation hops are produced by the Claude Code skills/agents (the LLM
does the actual translating). Those hops are recorded as a JSON "run file"
with this shape::

    {
      "model": "<optional override>",
      "runs": [
        {
          "id": "musketeers",
          "stages": [
            {"lang": "en", "role": "original", "text": "..."},
            {"lang": "fr", "role": "en->fr",   "text": "..."},
            {"lang": "he", "role": "fr->he",   "text": "..."},
            {"lang": "en", "role": "he->en",   "text": "..."}
          ]
        }
      ]
    }

This module fills in the vector distances (via :mod:`measure_distance`),
writes an enriched JSON result, and prints a Markdown report.

    python src/broken_telephone/run_chain.py \
        --in results/run_input.json \
        --json-out results/run_example.json \
        --md-out results/REPORT.md
"""

from __future__ import annotations

import argparse
import json
import sys
from statistics import mean
from typing import Dict, List, Optional, Sequence

from measure_distance import DEFAULT_MODEL, measure_chain, quality_label


def score_run_file(payload: Dict[str, object]) -> Dict[str, object]:
    """Return an enriched copy of ``payload`` with distances + aggregates."""
    model = str(payload.get("model") or DEFAULT_MODEL)
    runs_in = payload.get("runs", [])
    if not isinstance(runs_in, list) or not runs_in:
        raise ValueError("run file must contain a non-empty 'runs' list")

    scored_runs: List[Dict[str, object]] = []
    for run in runs_in:
        stages = run["stages"]
        result = measure_chain(stages, model_name=model)
        scored_runs.append(
            {
                "id": run.get("id", f"run-{len(scored_runs) + 1}"),
                "round_trip_distance": result["round_trip_distance"],
                "round_trip_similarity": result["round_trip_similarity"],
                "round_trip_quality": result["round_trip_quality"],
                "stages": result["stages"],
            }
        )

    distances = [float(r["round_trip_distance"]) for r in scored_runs]
    avg = round(mean(distances), 6)
    summary = {
        "runs_count": len(scored_runs),
        "mean_round_trip_distance": avg,
        "mean_round_trip_quality": quality_label(avg),
        "best": min(scored_runs, key=lambda r: r["round_trip_distance"])["id"],
        "worst": max(scored_runs, key=lambda r: r["round_trip_distance"])["id"],
    }
    return {"model": model, "summary": summary, "runs": scored_runs}


def _fmt(value: float) -> str:
    return f"{float(value):.4f}"


def render_markdown(scored: Dict[str, object]) -> str:
    """Render a human-readable Markdown report from a scored result."""
    summary = scored["summary"]
    lines: List[str] = []
    lines.append("# Broken-Telephone Run Report")
    lines.append("")
    lines.append(f"- **Model:** `{scored['model']}`")
    lines.append(f"- **Sentences:** {summary['runs_count']}")
    lines.append(
        f"- **Mean round-trip distance:** {_fmt(summary['mean_round_trip_distance'])} "
        f"({summary['mean_round_trip_quality']})"
    )
    lines.append(f"- **Best preserved:** `{summary['best']}`")
    lines.append(f"- **Most distorted:** `{summary['worst']}`")
    lines.append("")
    lines.append("## Round-trip summary")
    lines.append("")
    lines.append("| Sentence | Round-trip distance | Similarity | Quality |")
    lines.append("| --- | --- | --- | --- |")
    for run in scored["runs"]:
        lines.append(
            f"| `{run['id']}` | {_fmt(run['round_trip_distance'])} "
            f"| {_fmt(run['round_trip_similarity'])} | {run['round_trip_quality']} |"
        )
    lines.append("")
    lines.append("## Per-stage drift from the original")
    lines.append("")
    for run in scored["runs"]:
        lines.append(f"### `{run['id']}`")
        lines.append("")
        lines.append("| Step | Lang | Hop | Distance from original | Text |")
        lines.append("| --- | --- | --- | --- | --- |")
        for stage in run["stages"]:
            text = str(stage["text"]).replace("|", "\\|")
            lines.append(
                f"| {stage['step']} | {stage['lang']} | {stage['role']} "
                f"| {_fmt(stage['distance_from_original'])} | {text} |"
            )
        lines.append("")
    return "\n".join(lines)


def _parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Score a broken-telephone run file.")
    parser.add_argument("--in", dest="in_path", required=True, help="Input run JSON.")
    parser.add_argument("--json-out", help="Where to write the enriched JSON result.")
    parser.add_argument("--md-out", help="Where to write the Markdown report.")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parse_args(argv)
    with open(args.in_path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    scored = score_run_file(payload)

    json_text = json.dumps(scored, ensure_ascii=False, indent=2)
    md_text = render_markdown(scored)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as handle:
            handle.write(json_text + "\n")
    if args.md_out:
        with open(args.md_out, "w", encoding="utf-8") as handle:
            handle.write(md_text + "\n")

    if not args.json_out and not args.md_out:
        print(json_text)
    else:
        print(md_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
