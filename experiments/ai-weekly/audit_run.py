#!/usr/bin/env python3
"""Summarize Horizon run artifacts for the AI weekly audit.

Reads one or more run directories produced by HorizonPipelineService and emits
a human-readable Markdown report plus a machine-readable JSON report. The
script intentionally uses only the standard library so it can be run from any
Horizon checkout.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def load_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise SystemExit(f"invalid JSON in {path}: {exc}") from exc


def source_key(item: dict[str, Any]) -> str:
    meta = item.get("metadata") or {}
    for key in ("feed_name", "subreddit", "group", "channel", "source_name", "repo", "watchlist"):
        value = meta.get(key)
        if value:
            return str(value)
    return str(item.get("author") or item.get("source_type") or "unknown")


def item_domain(item: dict[str, Any]) -> str:
    try:
        host = urlsplit(str(item.get("url") or "")).hostname or ""
    except ValueError:
        return ""
    return host.removeprefix("www.")


def load_items(run_dir: Path, stage: str) -> list[dict[str, Any]]:
    return load_json(run_dir / f"{stage}_items.json", []) or []


def count_by(items: Iterable[dict[str, Any]], key_fn) -> dict[str, int]:
    return dict(Counter(key_fn(item) for item in items).most_common())


def summarize_run(run_dir: Path) -> dict[str, Any]:
    meta = load_json(run_dir / "meta.json", {}) or {}
    raw = load_items(run_dir, "raw")
    scored = load_items(run_dir, "scored")
    filtered = load_items(run_dir, "filtered")
    enriched = load_items(run_dir, "enriched")
    selected = enriched or filtered

    fetch_report = meta.get("fetch_report") or {}
    failures: dict[str, str] = {}
    for source in fetch_report.get("sources", []) or []:
        failures.update(source.get("failures") or {})

    domains = Counter(filter(None, (item_domain(item) for item in selected)))
    selected_by_feed = count_by(selected, source_key)
    raw_by_feed = count_by(raw, source_key)
    categories = count_by(selected, lambda item: str((item.get("metadata") or {}).get("category") or "unknown"))
    profiles = count_by(
        selected,
        lambda item: str(((item.get("processing") or {}).get("classification") or {}).get("profile") or item.get("profile") or "unknown"),
    )

    return {
        "run_id": meta.get("run_id") or run_dir.name,
        "created_at": meta.get("created_at"),
        "hours": meta.get("hours"),
        "since": meta.get("since"),
        "fetch_status": meta.get("fetch_status") or fetch_report.get("status"),
        "raw_count": len(raw) or meta.get("raw_count"),
        "scored_count": len(scored) or meta.get("scored_count"),
        "filtered_count": len(filtered) or meta.get("filtered_count"),
        "enriched_count": len(enriched) or meta.get("enriched_count"),
        "selected_count": len(selected),
        "raw_before_merge": meta.get("raw_count_before_merge"),
        "raw_after_merge": meta.get("raw_count"),
        "topic_dedup_removed": meta.get("topic_dedup_removed"),
        "balanced_digest_removed": meta.get("balanced_digest_removed"),
        "raw_by_feed": raw_by_feed,
        "selected_by_feed": selected_by_feed,
        "selected_by_category": categories,
        "selected_by_profile": profiles,
        "unique_domains": len(domains),
        "top_domains": dict(domains.most_common(10)),
        "fetch_failures": failures,
        "selected_ids": [str(item.get("id")) for item in selected],
    }


def aggregate(runs: list[dict[str, Any]]) -> dict[str, Any]:
    feeds = sorted({feed for run in runs for feed in run["raw_by_feed"]})
    feed_rows = []
    for feed in feeds:
        raw_values = [run["raw_by_feed"].get(feed, 0) for run in runs]
        selected_values = [run["selected_by_feed"].get(feed, 0) for run in runs]
        feed_rows.append(
            {
                "feed": feed,
                "raw_mean": round(statistics.mean(raw_values), 2),
                "raw_values": raw_values,
                "selected_mean": round(statistics.mean(selected_values), 2),
                "selected_values": selected_values,
            }
        )

    selected_sets = [set(run["selected_ids"]) for run in runs]
    common = set.intersection(*selected_sets) if selected_sets else set()
    union = set.union(*selected_sets) if selected_sets else set()
    jaccard = (len(common) / len(union)) if union else 0.0

    return {
        "runs": runs,
        "feed_rows": feed_rows,
        "stability": {
            "selected_counts": [run["selected_count"] for run in runs],
            "selected_common": len(common),
            "selected_union": len(union),
            "jaccard": round(jaccard, 4),
        },
        "all_failures": {
            feed: sorted({run["fetch_failures"].get(feed) for run in runs if feed in run["fetch_failures"]})
            for feed in sorted({feed for run in runs for feed in run["fetch_failures"]})
        },
    }


def render_markdown(report: dict[str, Any], runs_root: Path) -> str:
    runs = report["runs"]
    lines = [
        "# Horizon AI weekly audit",
        "",
        f"- Runs root: `{runs_root}`",
        f"- Runs: {len(runs)}",
        "- Window: 7 days (168 hours) per run; actual timestamps are in the table below.",
        "- This report is generated from Horizon run artifacts, not from the web-chat baselines.",
        "",
        "## Run overview",
        "",
        "| Run | Fetched | Merged | Scored | Selected | Fetch status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for run in runs:
        lines.append(
            f"| `{run['run_id']}` | {run['raw_count']} | {run['raw_after_merge']} | "
            f"{run['scored_count']} | {run['selected_count']} | {run['fetch_status']} |"
        )

    lines += [
        "",
        "## Source contribution",
        "",
        "Fetched is the raw count; selected is the final filtered/list output before enrichment.",
        "",
        "| Source | Fetched mean | Selected mean | Selected per run |",
        "|---|---:|---:|---|",
    ]
    for row in report["feed_rows"]:
        lines.append(
            f"| {row['feed']} | {row['raw_mean']} | {row['selected_mean']} | {row['selected_values']} |"
        )

    lines += [
        "",
        "## Selection mix",
        "",
        "| Run | Categories | Profiles | Unique URL domains |",
        "|---|---|---|---:|",
    ]
    for run in runs:
        lines.append(
            f"| `{run['run_id']}` | {run['selected_by_category']} | "
            f"{run['selected_by_profile']} | {run['unique_domains']} |"
        )

    stability = report["stability"]
    lines += [
        "",
        "## Run stability",
        "",
        f"- Selected counts: {stability['selected_counts']}",
        f"- Selected item overlap: {stability['selected_common']} common, "
        f"{stability['selected_union']} union, Jaccard {stability['jaccard']}",
        "",
        "## Fetch failures and dedup",
        "",
    ]
    if report["all_failures"]:
        for feed, errors in report["all_failures"].items():
            lines.append(f"- **{feed}**: {'; '.join(errors)}")
    else:
        lines.append("- No per-feed failures reported.")
    for run in runs:
        lines.append(
            f"- `{run['run_id']}`: topic dedup removed {run['topic_dedup_removed']}, "
            f"balanced digest removed {run['balanced_digest_removed']}"
        )

    lines += [
        "",
        "## Interpretation notes",
        "",
        "- A high fetched count with a low selected count is not a failure: the score threshold and digest quota are doing their job.",
        "- A feed with zero selected items can still be useful for recall; inspect its raw items before removing it.",
        "- The three runs are not independent random samples: the AI model may return similar scores and the same feed window overlaps.",
        "- Web chat products have different search/tooling and cannot be compared on raw source count alone; compare verified event coverage and provenance.",
    ]
    return "\n".join(lines) + "\n"


def find_run_dirs(runs_root: Path) -> list[Path]:
    if not runs_root.exists():
        return []
    dirs = [
        path for path in runs_root.iterdir()
        if path.is_dir() and (path / "meta.json").is_file()
    ]
    return sorted(dirs, key=lambda path: (path / "meta.json").stat().st_mtime)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, default=ROOT / "runs")
    parser.add_argument("--md-out", type=Path, default=ROOT / "audit.md")
    parser.add_argument("--json-out", type=Path, default=ROOT / "audit.json")
    args = parser.parse_args()

    run_dirs = find_run_dirs(args.runs_root)
    if not run_dirs:
        raise SystemExit(f"no run directories found under {args.runs_root}")
    runs = [summarize_run(path) for path in run_dirs]
    report = aggregate(runs)
    args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.md_out.write_text(render_markdown(report, args.runs_root), encoding="utf-8")
    print(f"wrote {args.md_out} and {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
