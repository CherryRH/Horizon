from __future__ import annotations

import importlib.util
import json
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "audit_run.py"
spec = importlib.util.spec_from_file_location("audit_run", MODULE_PATH)
audit_run = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(audit_run)


def _item(item_id: str, feed: str, category: str = "ai-news") -> dict:
    return {
        "id": item_id,
        "url": f"https://{feed.lower().replace(' ', '')}.example/{item_id}",
        "author": feed,
        "metadata": {"feed_name": feed, "category": category},
        "processing": {"classification": {"profile": "tech-news"}, "analysis": {"score": 7}},
    }


def test_summarize_run_and_aggregate(tmp_path: Path) -> None:
    run = tmp_path / "run-1"
    run.mkdir()
    (run / "meta.json").write_text(
        json.dumps(
            {
                "run_id": "run-1",
                "hours": 168,
                "fetch_status": "success",
                "raw_count": 3,
                "raw_count_before_merge": 3,
                "scored_count": 3,
                "filtered_count": 2,
                "enriched_count": 2,
                "topic_dedup_removed": 1,
                "balanced_digest_removed": 0,
                "fetch_report": {"sources": [{"source": "RSS", "failures": {}}]},
            }
        ),
        encoding="utf-8",
    )
    raw = [_item("a", "Feed A"), _item("b", "Feed B"), _item("c", "Feed A", "ai-tools")]
    filtered = raw[:2]
    for name, items in (("raw", raw), ("scored", raw), ("filtered", filtered), ("enriched", filtered)):
        (run / f"{name}_items.json").write_text(json.dumps(items), encoding="utf-8")

    summary = audit_run.summarize_run(run)
    assert summary["raw_count"] == 3
    assert summary["selected_count"] == 2
    assert summary["selected_by_feed"] == {"Feed A": 1, "Feed B": 1}
    assert summary["selected_by_category"] == {"ai-news": 2}
    assert summary["unique_domains"] == 2

    report = audit_run.aggregate([summary])
    assert report["stability"]["selected_common"] == 2
    assert report["stability"]["jaccard"] == 1.0
    assert report["feed_rows"][0]["feed"] == "Feed A"
