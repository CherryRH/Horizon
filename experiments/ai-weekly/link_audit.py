#!/usr/bin/env python3
"""Classify chat citations by specificity and HTTP reachability."""

from __future__ import annotations

import argparse
import asyncio
import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import httpx

ROOT = Path(__file__).resolve().parent
ITEMS = ROOT / "results" / "chat_items.csv"
OUT = ROOT / "results" / "link_audit.csv"
GENERIC_PATHS = {"", "/", "/news", "/blog", "/index", "/search", "/about", "/en"}
GENERIC_HOSTS = {
    "cdn.openai.com",
    "news.samsung.com",
    "www.163.com",
    "163.com",
    "www.sohu.com",
    "sohu.com",
    "www.toutiao.com",
    "toutiao.com",
    "news.cn",
    "www.news.cn",
    "ir.minimax.io",
}
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/135 Safari/537.36"


def specificity(url: str) -> str:
    if not url:
        return "none"
    try:
        parsed = urlsplit(url)
    except ValueError:
        return "generic"
    host = (parsed.hostname or "").removeprefix("www.")
    path = parsed.path.rstrip("/") or "/"
    if host in GENERIC_HOSTS:
        return "generic"
    if "google.com/search" in url or host == "search.yahoo.com":
        return "generic"
    if path in GENERIC_PATHS:
        return "generic"
    # Organization root pages with a single path segment, e.g. huggingface.co/Qwen.
    if host in {"huggingface.co", "github.com"} and path.count("/") == 1:
        return "generic"
    return "specific"


async def check(client: httpx.AsyncClient, url: str) -> str:
    try:
        response = await client.get(url, headers={"User-Agent": USER_AGENT})
        if response.status_code in (401, 403, 429):
            return "blocked"
        if response.status_code in (404, 410):
            return "dead"
        if response.status_code >= 500:
            return "server_error"
        if 200 <= response.status_code < 400:
            return "ok"
        return f"http_{response.status_code}"
    except httpx.TimeoutException:
        return "timeout"
    except Exception:  # noqa: BLE001 - link auditing records failures
        return "unreachable"


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--items", type=Path, default=ITEMS)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    rows = list(csv.DictReader(args.items.open(encoding="utf-8")))
    unique_urls = sorted({r["primary_url"] for r in rows if r["primary_url"]})
    statuses: dict[str, str] = {}
    limits = asyncio.Semaphore(8)
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True, trust_env=False) as client:
        async def one(url: str) -> None:
            async with limits:
                statuses[url] = await check(client, url)
        await asyncio.gather(*(one(url) for url in unique_urls))

    output = []
    for row in rows:
        url = row["primary_url"]
        output.append({**row, "specificity": specificity(url), "link_status": statuses.get(url, "no_link")})
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    print(f"checked {len(unique_urls)} unique primary URLs")
    for product in ["ChatGPT", "DeepSeek", "Gemini", "Qwen"]:
        items = [r for r in output if r["product"] == product]
        spec = Counter(r["specificity"] for r in items)
        status = Counter(r["link_status"] for r in items)
        print(product, "specificity", dict(spec), "status", dict(status))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
