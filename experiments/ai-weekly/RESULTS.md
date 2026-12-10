# AI weekly audit — preliminary Horizon results

Status: **preliminary**, before web-chat baselines are collected.

Language: the initial selection runs generated analysis-only English item text.
A post-hoc language-parity pass enriched the same filtered items in place and
regenerated Chinese summaries; the selected item sets are unchanged.
Window: 2026-12-03 17:58 — 2026-12-10 17:58 Asia/Shanghai (168 hours).

## Source audit

All eight configured AI feeds returned HTTP 200 during the pre-flight audit.
The probe found 112 entries in the window across the feeds; the actual Horizon
fetch returned 103 items for each of the three runs. No per-feed failures were
reported.

| Source | Entries in window | Selected mean (3 runs) |
|---|---:|---:|
| 量子位 QbitAI | 20 | 2.67 |
| Simon Willison | 26 | 2.00 |
| The Verge AI | 10 | 1.67 |
| Google AI Blog | 8 | 1.33 |
| MIT Technology Review AI | 7 | 1.00 |
| TechCrunch AI | 20 | 1.00 |
| OpenAI News | 11 | 0.33 |
| Google DeepMind | 1 | 0.00 |

## Three Horizon runs

| Run | Fetched | Scored | Selected | Distinct URL domains | Fetch status |
|---|---:|---:|---:|---:|---|
| `run-20261210T095842Z-8c94b0f4` | 103 | 103 | 10 | 6 | success |
| `run-20261210T100051Z-bd160049` | 103 | 103 | 10 | 7 | success |
| `run-20261210T100345Z-7e40e420` | 103 | 103 | 10 | 6 | success |

Selection mix was stable at **8 `ai-news` + 2 `ai-tools`** in every run.
Across the three runs, 5 selected items were common, 15 were in the union
(Jaccard 0.333). Topic dedup removed 2–4 items per run; the balance quota removed
19–21 items per run.

## What this already shows

- The eight-source setup is reachable and productive: 103 fetched, 10 selected,
  no feed failures.
- The output is not a single-source feed: every run used 6–7 distinct URL
  domains, and the split quota prevented Simon Willison from taking most slots.
- The split quota was necessary. In the two pilot runs with a combined
  `ai-news`/`ai-tools` quota, 6–7 of 10 selected items came from Simon Willison.
  Those pilot runs are under `pilot/` and are not part of the three formal
  repeats.
- Google DeepMind contributed 1 item and OpenAI contributed 0–1 items per run;
  low selected counts do not mean they were unreachable. Their raw items are in
  the run artifacts for recall analysis.

## Language parity pass

All three runs were enriched in place after selection: 10/10 items enriched,
Chinese titles and background sections generated, no re-fetch and no re-score.
The summaries in `results/horizon-summary-r*.md` are the Chinese versions. Some
`web_search` calls timed out; those sections fall back to source-backed
background rather than failing the item.

## What is not measured yet

- Web-chat baselines (ChatGPT, DeepSeek, optional Kimi/Qwen)
- Reference-event coverage and factual accuracy
- Link validity and publisher diversity for the chat outputs
- Human quality ratings and inter-rater agreement
- Token/cost comparison (Horizon token usage is not yet persisted in the run
  report; that is a follow-up code contribution)

## Next step for the presentation

1. Open `prompts/ai_actual.md`.
2. Collect ChatGPT and DeepSeek (and optionally Kimi/Qwen) with the protocol in
   `README.md`; use three fresh sessions per product.
3. Save raw answers under `results/raw-chat/` and fill `coding_sheet.csv`.
4. Build `reference_events.csv` from independent sources (5–10 events is enough
   for the preliminary comparison).
5. Compare coverage, precision, source diversity, link validity, and
   auditability. Report this Horizon side as preliminary evidence, not as a
   final benchmark.
