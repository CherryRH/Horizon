#!/usr/bin/env python3
"""Build a product-blinded, pre-filled coding sheet for the 20-item pilot."""

from __future__ import annotations

import csv
import random
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"


def read(name: str) -> list[dict]:
    return list(csv.DictReader((RES / name).open(encoding="utf-8")))


def in_window(value: str) -> str:
    try:
        y, m, d = map(int, value.split("-")[:3])
        return "yes" if date(2026, 12, 3) <= date(y, m, d) <= date(2026, 12, 10) else "no"
    except (ValueError, AttributeError):
        return "unknown"


def main() -> int:
    items = read("chat_items.csv")
    links = {(r["product"], r["repeat"], r["rank"]): r for r in read("link_audit.csv")}
    events = {(r["product"], r["repeat"], r["rank"]): r for r in read("event_map.csv")}

    rows = []
    for item in items:
        key = (item["product"], item["repeat"], item["rank"])
        link = links.get(key, {})
        event = events.get(key, {})
        uid = f"{item['product'].lower()}-r{item['repeat']}-{int(item['rank']):02d}"
        rows.append(
            {
                "item_uid": uid,
                "title": item["title"],
                "url": item["primary_url"],
                "date": item["date"],
                "event_id": event.get("event_id", ""),
                "in_window": in_window(item["date"]),
                "specificity": link.get("specificity", "none"),
                "specific_url": "yes" if link.get("specificity") == "specific" else "no",
                "link_status": link.get("link_status", "no_link"),
                "factual": "",
                "notes": "",
                "_product": item["product"],
                "_repeat": item["repeat"],
                "_rank": item["rank"],
                "_raw": item["raw_file"],
            }
        )

    rng = random.Random(20261210)
    by_product: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_product[row["_product"]].append(row)
    sample = []
    for product in ["ChatGPT", "DeepSeek", "Gemini", "Qwen"]:
        pool = by_product[product]
        # Prefer a mix of specific and non-specific citations when possible.
        specific = [r for r in pool if r["specific_url"] == "specific"]
        non_specific = [r for r in pool if r["specific_url"] != "specific"]
        picked = []
        if specific:
            picked.append(rng.choice(specific))
        if non_specific:
            picked.append(rng.choice(non_specific))
        remaining = [r for r in pool if r not in picked]
        rng.shuffle(remaining)
        picked.extend(remaining[: max(0, 5 - len(picked))])
        sample.extend(picked[:5])
    rng.shuffle(sample)

    public_cols = ["item_uid", "title", "url", "date", "event_id", "in_window", "specificity", "specific_url", "link_status", "factual", "notes"]
    with (RES / "coding_sheet_prefilled.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=public_cols, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(sample)

    with (RES / "coding_key.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["item_uid", "product", "repeat", "rank", "raw_file"])
        writer.writeheader()
        for row in sample:
            writer.writerow(
                {
                    "item_uid": row["item_uid"],
                    "product": row["_product"],
                    "repeat": row["_repeat"],
                    "rank": row["_rank"],
                    "raw_file": row["_raw"],
                }
            )

    with (RES / "coding_sheet_all.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["item_uid", *public_cols, "product"], extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "product": row["_product"]})

    print(f"pilot rows={len(sample)} all rows={len(rows)}")
    print("wrote coding_sheet_prefilled.csv, coding_key.csv, coding_sheet_all.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
