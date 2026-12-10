#!/usr/bin/env python3
"""Render the chat baseline prompt with the actual Horizon run window."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Asia/Shanghai")


def latest_meta(runs_root: Path) -> dict:
    dirs = sorted(
        (path for path in runs_root.iterdir() if (path / "meta.json").is_file()),
        key=lambda path: (path / "meta.json").stat().st_mtime,
    )
    if not dirs:
        raise SystemExit(f"no run metadata found under {runs_root}")
    return json.loads((dirs[0] / "meta.json").read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, default=ROOT / "runs")
    parser.add_argument("--template", type=Path, default=ROOT / "prompts" / "ai_template.md")
    parser.add_argument("--out", type=Path, default=ROOT / "prompts" / "ai_actual.md")
    args = parser.parse_args()

    meta = latest_meta(args.runs_root)
    since = datetime.fromisoformat(meta["since"]).astimezone(TZ)
    end = since + timedelta(hours=int(meta.get("hours") or 168))
    start_text = since.strftime("%Y-%m-%d %H:%M")
    end_text = end.strftime("%Y-%m-%d %H:%M")
    text = args.template.read_text(encoding="utf-8")
    text = text.replace("{{START}}", start_text).replace("{{END}}", end_text)
    args.out.write_text(text, encoding="utf-8")
    print(f"wrote {args.out} ({start_text} -> {end_text})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
