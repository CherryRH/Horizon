#!/usr/bin/env python3
"""Approximate event clustering and coverage for the AI weekly audit.

The mapping is keyword-based and is deliberately transparent. Unmatched items
become `unique:<normalized title>` keys; inspect `event_map.csv` before quoting
the counts. This is not a substitute for a manually adjudicated reference set.
"""

from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ITEMS = ROOT / "results" / "chat_items.csv"
OUT_MAP = ROOT / "results" / "event_map.csv"
OUT_METRICS = ROOT / "results" / "event_metrics.csv"

# Ordered: more specific events must come before broad ones.
EVENTS = [
    ("openai_vuln", r"codex.*(漏洞|vulnerab)|nemesiis|vulnerability response|漏洞响应|exchange.*sharepoint"),
    ("anthropic_policy", r"anthropic.*(使用政策|usage policy|禁止|限制).*密|密码分析.*限制|禁止.*破解"),
    ("crypto", r"密码学|加密|cryptograph|后量子|post-quantum|pqc"),
    ("qwen4", r"qwen4|qwen 4|qwen4-35b|通义千问.*(4|旗舰|开源)|qwen-4"),
    ("minimax", r"minimax|(^|\b)m4(\b|$)"),
    ("nano_banana", r"nano banana"),
    ("ms_safety", r"微软.*(安全|brad)|brad smith|ai\s*安全刻不容缓|五点.*安全|五点.*方案"),
    ("gemini_agent", r"gemini.*(企业|智能体|agent|工作|minis)|企业版\s*gemini|gemini\s*agent"),
    ("nvidia_fin", r"英伟达.*(10-q|内控|市值|推迟|跌|财务)|nvidia.*(10-q|filing|internal control|material weakness)"),
    ("us_policy", r"ndaa|国防授权|国会.*(法案|立法)|ai.*法案|监管法案|出口管制|芯片安全法案|monitor act|safe ai act|claim act"),
    ("openai_energy", r"能耗|水耗|water and electricity|inference water|用水.*电"),
    ("amd_robotec", r"amd.*robotec|robotec"),
    ("samsung_modexus", r"modexus|三星.*收购|三星.*并购"),
    ("ai2_vernier", r"vernier|weather downscal|天气预报.*100"),
    ("ai2_specter", r"specter"),
    ("fujitsu", r"fujitsu|富士通|photon|physical os"),
    ("meta_muse", r"meta.*muse|(^|\b)muse(\b|$)"),
    ("china_models", r"中国电信|xing4|小米|mimimo|百灵|ling-3\.2|infix|happywan"),
    ("caict", r"信通院|方升"),
    ("china_econ", r"中央经济工作会议|人工智能就业影响"),
    ("openai_update", r"更新感知|update-aware"),
    ("midjourney", r"midjourney"),
    ("doj", r"司法部|doj|超级智能工作组"),
    ("uk_cyber", r"英国.*网络安全|national cyber action plan|国家网络安全行动计划"),
    ("black_forest", r"black forest|mimic robotics"),
    ("cohere", r"cohere|transcribe|earshot"),
    ("nist", r"nist.*(框架|framework)|超级智能风险管理"),
    ("aws", r"aws.*(身份|agent)|agent.*identity|独立身份"),
    ("nscale", r"nscale|anyscale"),
    ("korea_data", r"韩国.*(出版|数据)|ai pubdata|训练数据授权"),
    ("deepseek_ipo", r"deepseek.*(ipo|估值|上市)"),
    ("nvidia_rtx", r"rtx spark|联发科.*英伟达|arm\+blackwell"),
    ("broadcom", r"博通|broadcom.*xpu"),
    ("lifei_amd", r"李飞飞.*amd|fei-fei.*amd"),
    ("kimi_eval", r"kimi.*(网络|cyber|攻击)|uk ai safety.*kimi"),
    ("fed_warsh", r"美联储.*(沃什|warsh)"),
    ("nvidia_invest", r"英伟达.*(110|投资承诺|新增投资)"),
    ("china_digital", r"数字贸易|数据规则|商务部.*(数字|ai)"),
    ("hawley", r"霍利|hawley.*数据中心"),
    ("nature_editorial", r"自然.*社论|nature.*editorial"),
    ("gemini_live", r"gemini 4 live|live translate"),
    ("bytedance", r"字节跳动|bytedance.*(组织|梁汝波)"),
    ("anthropic_math", r"数论|mathematic.*claude|八项.*数"),
    ("medgemma", r"medgemma"),
    ("youtube_music", r"youtube.*(分成|ai 音乐|音乐)"),
    ("intuit", r"intuit|quickbooks"),
    ("waic", r"waic"),
    ("aie_expo", r"aie expo|智能制造.*博览会"),
    ("spirit_ai", r"spirit ai|spirit v1\.8"),
    ("a_security", r"a security|kritt"),
    ("india_ai", r"印度.*(ai|人工智能).*(立法|监管|法案)"),
    ("cybercrime_bill", r"网络犯罪.*法案|黑客工具.*法案"),
    ("context_alliance", r"可互操作的上下文|context.*联盟|mcp.*agents|agent skills"),
    # Horizon-specific events
    ("datasette", r"datasette|llama-server|本地运行.*qwen"),
    ("jevons", r"jevons|token 支出|token spending"),
    ("ai2027", r"ai 2027|ai-2027|2027 报告"),
    ("evorepair", r"evorepair|补丁经验|修复率.*90"),
    ("nsa_pqc", r"nsa.*(后量子|post-quantum)|后量子加密迁移"),
    ("claude_model4", r"claude model 4|claude.*4.*(自造|推理)"),
    ("openai_stopping", r"stopping point|停止点|首席科学家"),
    ("alignment", r"alignment|对齐测量|如何测量"),
    ("risk_interventions", r"暴力风险|risk of violence|干预机制"),
]


def normalize(title: str) -> str:
    title = title.lower()
    title = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", title)
    return re.sub(r"\s+", " ", title).strip()


def match_event(title: str) -> str:
    text = title.lower()
    for event_id, pattern in EVENTS:
        if re.search(pattern, text, re.IGNORECASE):
            return event_id
    return "unique:" + normalize(title)[:80]


def main() -> int:
    rows = list(csv.DictReader(ITEMS.open(encoding="utf-8")))
    mapped = []
    for row in rows:
        event_id = match_event(row["title"])
        mapped.append({**row, "event_id": event_id})

    OUT_MAP.parent.mkdir(parents=True, exist_ok=True)
    with OUT_MAP.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(mapped[0]))
        writer.writeheader()
        writer.writerows(mapped)

    product_events: dict[str, set[str]] = defaultdict(set)
    for row in mapped:
        product_events[row["product"]].add(row["event_id"])
    event_products: dict[str, set[str]] = defaultdict(set)
    for product, events in product_events.items():
        for event in events:
            event_products[event].add(product)

    all_events = set(event_products)
    consensus = {event for event, products in event_products.items() if len(products) >= 2}
    unique = {event for event, products in event_products.items() if len(products) == 1}

    metrics = []
    for product in ["ChatGPT", "DeepSeek", "Gemini", "Qwen"]:
        events = product_events[product]
        metrics.append(
            {
                "product": product,
                "items": sum(1 for row in mapped if row["product"] == product),
                "known_events": len([e for e in events if not e.startswith("unique:")]),
                "unique_events": len([e for e in events if e in unique]),
                "consensus_events_covered": len([e for e in events if e in consensus]),
                "union_coverage": round(len(events) / len(all_events), 4) if all_events else 0,
                "consensus_coverage": round(len([e for e in events if e in consensus]) / len(consensus), 4) if consensus else 0,
            }
        )

    with OUT_METRICS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)

    print(f"items={len(mapped)} union_events={len(all_events)} consensus={len(consensus)} unique={len(unique)}")
    print(f"wrote {OUT_MAP} and {OUT_METRICS}")
    for metric in metrics:
        print(metric)
    print("unique events by product:")
    for event in sorted(unique):
        if event.startswith("unique:"):
            continue
        products = event_products[event]
        print(" ", event, next(iter(products)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
