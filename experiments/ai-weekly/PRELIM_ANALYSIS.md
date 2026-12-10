# Preliminary multi-product analysis

Status: **pilot**, after collection of 12 web-chat sessions.
Kimi was not collected because the free web queue was unusable.

## Collection

| Product | Runs | Model recorded | Search | Account | Region |
|---|---:|---|---|---|---|
| ChatGPT | 3 | auto | on | free | USA |
| Gemini | 3 | auto | on | free | USA |
| DeepSeek | 3 | deepseek-4.1-flash (深度思考) | on | free | China |
| Qwen | 3 | auto (思考研究) | on | free | China |
| Horizon | 3 | deepseek-flash | n/a | local | local |

All web products were collected on 2026-12-10 between 19:20 and 21:12
Asia/Shanghai. The prompt and 7-day window are in `prompts/ai_actual.md`.

## Parsed output

`parse_chats.py` produced `results/chat_items.csv` with 118 numbered items:

- ChatGPT: 30 (10/10/10)
- DeepSeek: 30 (10/10/10)
- Gemini: 28 (8/10/10; run 1 explicitly returned only 8 verified items)
- Qwen: 30 (10/10/10)
- Horizon: 10 selected per run, 15 unique across three runs

This is not a like-for-like quality score: Gemini's 8-item run is an honest
"only 8 verified" answer, while Qwen's 10-item runs often have no source links.

## Citation and auditability audit

| Product | Items with primary URL | Generic/homepage primary URL | Distinct primary domains | Main pattern |
|---|---:|---:|---:|---|
| ChatGPT | 20/30 | 0/20 | 14 | Strong first-party links in r1/r2; r3 has no rendered URLs |
| DeepSeek | 28/30 | 16/28 | 25 | Many links are homepages or Chinese reposts (`news.samsung.com`, `news.cn`, `sohu.com`, `163.com`, `toutiao.com`) |
| Gemini | 28/28 | 0/28 | 23 | Specific links, often legal/regulatory and corporate sources; some "未验证" labels |
| Qwen | 1/30 | 0/1 | 1 | Almost no links; the answer explicitly says first-party links were not retrieved |
| Horizon | 10/10 per run | 0 | 7 (union) | Concrete item URLs plus run artifacts, scores, dedup and source metadata |

This is the sharpest difference in the study. More fluent prose does **not** mean
better provenance. Qwen is the least auditable; DeepSeek's citations often point
at homepages; ChatGPT r3 has no rendered URLs at all.

I spot-checked several suspicious DeepSeek claims (Samsung/Modexus, Nvidia 10-Q,
Li Fei-Fei at AMD, DeepSeek IPO). Supporting sources exist for those examples.
So weak citation quality is an **auditability** problem, not proof of fabrication.
Do not label claims false without checking.

## Editorial profile (qualitative)

- **ChatGPT**: first-party lab/model releases, security, science, and some
  policy. Broadest "important AI news" feel in this pilot. r1/r2 are detailed;
  r3 is shorter and lacks URLs.
- **DeepSeek**: China-heavy models, policy, finance, and infrastructure. Bold
  claims and many repeated/adjacent items across runs; source URLs often generic.
- **Gemini**: policy, law, security, enterprise deployments. Some answers include
  low-value event listings (WAIC Hong Kong, AIE Expo, a Dubai MoU), which look
  like search-result noise rather than "top 10 AI news".
- **Qwen**: China policy, domestic models, benchmarks, and industry. No usable
  source links in practice; explicitly labels many claims unverified.
- **Horizon**: niche technical/community items from eight fixed sources;
  reproducible selection but narrow coverage. Chinese titles/background after
  the language-parity pass.

## Consensus vs long tail

Only a small set of events appears across most products. Approximate examples:

| Event | ChatGPT | DeepSeek | Gemini | Qwen | Horizon |
|---|---|---|---|---|---|
| OpenAI/Anthropic cryptography weakness | ✓ | ✓ | ✓ | ✓ | related |
| MiniMax M4 | ✓ | ✓ | ✓ | ✓ | — |
| Qwen4-35B-A3B | ✓ | ✓ | ✓ | — | — |
| Google Nano Banana 3 | ✓ | ✓ | ✓ | ✓ | ✓ |
| Microsoft AI safety plan | — | ✓ | ✓ | ✓ | — |
| Google Gemini enterprise agent | ✓ | ✓ | — | ✓ | ✓ |
| Nvidia financial/security crisis | — | ✓ | — | ✓ | — |
| US AI legislation / NDAA | — | ✓ | ✓ | ✓ | — |
| Samsung/Modexus | — | ✓ | — | — | — |
| OpenAI energy/water | ✓ | — | — | ✓ | — |
| Ai2 research | ✓ | — | — | — | — |
| Fujitsu PHOTON / Physical OS | ✓ | — | — | — | — |
| AMD/Robotec | — | ✓ | ✓ | — | — |
| Meta Muse | — | ✓ | — | ✓ | — |
| China Telecom / Xiaomi / Ling | — | ✓ | — | — | ✓ |
| CAICT benchmark | — | — | — | ✓ | — |
| China economic work conference | — | — | — | ✓ | — |
| Anthropic crypto usage policy | — | ✓ | — | ✓ | — |
| Midjourney V9 | — | — | — | ✓ | — |
| DOJ superintelligence guidance | — | — | ✓ | — | — |
| UK cyber action plan | — | — | ✓ | — | — |
| Black Forest Labs/mimic | — | — | ✓ | — | — |
| Cohere Transcribe / Earshot | — | — | ✓ | — | ✓ (Earshot) |

The table is approximate and uses any repeat, not per-run counts. The key point:
**there is a small consensus core and a very long product-specific tail.** No
single output is the "true" top 10.

## Horizon vs web products

- Horizon's unique selected union is 15 items from 7 domains; web products each
  produce 8–10 items per run from a much broader set of publishers.
- Exact overlap with ChatGPT r1 is 1 item (Nano Banana 3) plus one related
  post-quantum theme. This is not a failure of the pipeline; it is the expected
  effect of a fixed eight-source surface versus open-web search.
- Horizon wins on reproducibility and provenance; it loses on breadth.
- ChatGPT/Gemini have more polished synthesis; Qwen has the weakest provenance;
  DeepSeek has the strongest China/infrastructure tilt and mixed citation
  quality.

## Preliminary conclusions for the presentation

1. **"Top 10 AI news" is not a stable object.** Different products select
   different event sets; the overlap is a small consensus core, not a shared
   ranking.
2. **Provenance quality varies more than prose quality.** Qwen is fluent but
   almost unciteable; DeepSeek often cites homepages; ChatGPT r3 drops URLs;
   Horizon has the strongest artifact trail but the narrowest source surface.
3. **Search/ranking policy is the product.** The differences track each
   product's retrieval surface and editorial policy, not just model quality.
4. **Horizon's value is workflow, not omniscience.** It is a configurable,
   repeatable radar with auditable selection. Its coverage is bounded by its
   source list; expanding sources is a separate H2 experiment.
5. **Do not declare a winner.** The defensible claim is a tradeoff: web products
   win on breadth/synthesis; Horizon wins on reproducibility/auditability and
   source control.

## Limits

- model versions are `auto` for ChatGPT/Gemini/Qwen; only DeepSeek is named
- free tiers, one region each, one time of day
- no Kimi
- one week, one domain (AI)
- event matrix is manually approximated; reference-event coding is still needed
- link checks were sampled, not exhaustive
- Horizon's selection pass used `enrich:false`; the language-parity pass added
  Chinese artifacts afterward without changing the selected set
