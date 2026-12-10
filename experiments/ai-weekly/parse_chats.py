#!/usr/bin/env python3
"""Parse the collected web-chat raw answers into a common item CSV.

The raw files are intentionally kept verbatim. This parser is heuristic: it
extracts numbered items, dates, and URLs, without changing the source text.
Manual review is still required for event mapping and factual claims.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "results" / "raw_chat"
PRODUCT_PREFIX = {
    "chatgpt": "ChatGPT",
    "deepseek": "DeepSeek",
    "gemini": "Gemini",
    "qwen": "Qwen",
}


def split_items(text: str) -> list[tuple[int, str]]:
    patterns = [
        r"(?:^|\n)### \*\*(\d+)\.\s*",      # ChatGPT r1
        r"(?:^|\n)## \*\*(\d+)\.\s*",       # ChatGPT r2
        r"(?:^|\n)### (\d+)\.\s*",             # DeepSeek / Gemini
        r"(?:^|\n)\*\*(\d+)\.\s*",             # Qwen
        r"(?:^|\n)(\d+)\.\s+",                  # ChatGPT r3 plain numbered items
    ]
    for pattern in patterns:
        matches = list(re.finditer(pattern, text))
        if not matches:
            continue
        # Plain numbered lists can continue into notes; keep the first ten items.
        if pattern == patterns[-1]:
            matches = matches[:10]
        out = []
        for i, match in enumerate(matches):
            start = match.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            out.append((int(match.group(1)), text[start:end]))
        return out
    return []


def clean_url(url: str) -> str:
    url = url.replace("&amp;", "&").replace("\\&", "&").rstrip("\\")
    url = re.sub(r"[?&]utm_source=chatgpt\.com", "", url)
    return url


def extract_links(text: str) -> list[str]:
    links = []
    for match in re.finditer(r"\((https?://[^)\s]+)\)", text):
        links.append(clean_url(match.group(1)))
    for match in re.finditer(r"(?<!\()(https?://[^\s)）]+)", text):
        links.append(clean_url(match.group(1)))
    seen = set()
    unique = []
    for link in links:
        if link not in seen:
            seen.add(link)
            unique.append(link)
    return unique


def extract_date(text: str) -> str:
    iso_patterns = [
        r"发布日期[：:]\s*\*{0,2}\s*(\d{4}-\d{2}-\d{2})",
        r"日期[：:]\s*(\d{4}-\d{2}-\d{2})",
        r"(\d{4}-\d{2}-\d{2})",
    ]
    for pattern in iso_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    cn_patterns = [
        r"发布日期[：:]\s*\*{0,2}\s*(\d{4})年(\d{1,2})月(\d{1,2})日",
        r"日期[：:]\s*(\d{4})年(\d{1,2})月(\d{1,2})日",
        r"(\d{4})年(\d{1,2})月(\d{1,2})日",
    ]
    for pattern in cn_patterns:
        match = re.search(pattern, text)
        if match:
            return f"{int(match.group(1)):04d}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"
    return ""


def publisher(url: str) -> str:
    if not url:
        return ""
    try:
        host = urlsplit(url).hostname or ""
    except ValueError:
        return ""
    return host.removeprefix("www.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=RAW)
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "chat_items.csv")
    args = parser.parse_args()

    rows = []
    for path in sorted(args.raw_dir.glob("*.md")):
        stem = path.stem.lower()
        product = next((name for key, name in PRODUCT_PREFIX.items() if stem.startswith(key)), stem)
        repeat = re.search(r"-r(\d+)$", stem)
        repeat = int(repeat.group(1)) if repeat else 0
        text = path.read_text(encoding="utf-8")
        for rank, chunk in split_items(text):
            # Title: first non-empty line after the number.
            title = ""
            for line in chunk.splitlines():
                line = line.strip()
                if line:
                    title = line.strip("*# ").strip()
                    break
            title = title[:240]
            date = extract_date(chunk)
            links = extract_links(chunk)
            rows.append(
                {
                    "product": product,
                    "repeat": repeat,
                    "rank": rank,
                    "title": title,
                    "date": date,
                    "urls": " | ".join(links),
                    "primary_url": links[0] if links else "",
                    "publisher": publisher(links[0] if links else ""),
                    "raw_file": str(path.relative_to(ROOT)),
                }
            )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(f"wrote {args.out} ({len(rows)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
