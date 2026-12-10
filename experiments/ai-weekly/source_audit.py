#!/usr/bin/env python3
"""Probe the experiment's RSS feeds and report reachability and volume.

This is a pre-flight check, not the Horizon run itself. It uses the same feed
URLs as experiments/ai-weekly/config.json and records whether each feed is
reachable, how many entries fall inside the window, and the latest title/date.
"""

from __future__ import annotations

import argparse
import calendar
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import feedparser
import httpx

ROOT = Path(__file__).resolve().parent


def _entry_date(entry: dict) -> datetime | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        try:
            return datetime.fromtimestamp(calendar.timegm(parsed), tz=timezone.utc)
        except (TypeError, ValueError, OverflowError):
            return None
    for field in ("published", "updated"):
        raw = entry.get(field)
        if raw:
            try:
                value = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
                return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
            except ValueError:
                continue
    return None


def _content_length(entry: dict) -> int:
    values = []
    for part in entry.get("content", []) or []:
        if isinstance(part, dict) and isinstance(part.get("value"), str):
            values.append(len(part["value"]))
    values.append(len(str(entry.get("summary") or entry.get("description") or "")))
    return max(values)


def audit(config_path: Path, hours: int) -> dict[str, Any]:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    rows = []
    with httpx.Client(timeout=30.0, follow_redirects=True, trust_env=True) as client:
        for source in config.get("sources", {}).get("rss", []):
            name = source.get("name") or source.get("url")
            row: dict[str, Any] = {
                "name": name,
                "url": source.get("url"),
                "category": source.get("category"),
                "extractor": source.get("content_extractor"),
                "status": None,
                "entries": 0,
                "entries_in_window": 0,
                "latest": None,
                "latest_title": None,
                "max_content_chars": 0,
                "error": None,
            }
            try:
                response = client.get(source["url"])
                row["status"] = response.status_code
                response.raise_for_status()
                feed = feedparser.parse(response.content)
                row["entries"] = len(feed.entries)
                dates = []
                for entry in feed.entries:
                    date = _entry_date(entry)
                    if date is not None:
                        dates.append(date)
                        if date >= cutoff:
                            row["entries_in_window"] += 1
                if dates:
                    row["latest"] = max(dates).isoformat()
                if feed.entries:
                    row["latest_title"] = feed.entries[0].get("title")
                    row["max_content_chars"] = max(
                        (_content_length(entry) for entry in feed.entries), default=0
                    )
            except Exception as exc:  # noqa: BLE001 - the audit records failures
                row["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
            rows.append(row)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "window_hours": hours,
        "cutoff": cutoff.isoformat(),
        "sources": rows,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# AI weekly source audit",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Window: last {report['window_hours']} hours (since {report['cutoff']})",
        "- Probe only: this checks feed reachability and entry volume; the actual run report is authoritative.",
        "",
        "| Source | Status | Entries | In window | Latest | Max content | Extractor |",
        "|---|---:|---:|---:|---|---:|---|",
    ]
    for row in report["sources"]:
        status = row["status"] if row["status"] is not None else "ERR"
        latest = (row["latest"] or "")[:10]
        extractor = row["extractor"] or "-"
        lines.append(
            f"| {row['name']} | {status} | {row['entries']} | "
            f"{row['entries_in_window']} | {latest} | {row['max_content_chars']} | {extractor} |"
        )
    errors = [row for row in report["sources"] if row["error"]]
    if errors:
        lines += ["", "## Failures", ""]
        for row in errors:
            lines.append(f"- **{row['name']}**: `{row['error']}`")
    lines += [
        "",
        "## How to read this",
        "",
        "- A source with a 200 but few entries in the window is reachable but low-volume; it is not necessarily a failure.",
        "- A non-200 or an extraction failure is a source-availability finding, not a Horizon scoring result.",
        "- Chat products may have broader web access; this audit describes Horizon's configured source surface, not a claim that the sources are exhaustive.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--hours", type=int, default=168)
    parser.add_argument("--json-out", type=Path, default=ROOT / "source_audit.json")
    parser.add_argument("--md-out", type=Path, default=ROOT / "source_audit.md")
    args = parser.parse_args()
    report = audit(args.config, args.hours)
    args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.md_out.write_text(render_markdown(report), encoding="utf-8")
    print(f"wrote {args.json_out} and {args.md_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
