# AI weekly audit experiment

Status: **independent course prototype**, not an upstream Horizon contribution yet.

This experiment asks a narrow, testable question:

> For the same seven-day window and the same AI-domain information need, what
> does a configured Horizon pipeline provide that a single web-chat answer does
> not?

It is deliberately **AI-only** and **small**: eight configured sources and three
Horizon repeats. It is not a comprehensive benchmark and it does not prove why
Horizon has 10k+ stars.

## Source set and why it is reasonable

| Source | Role |
|---|---|
| Simon Willison | independent technical blog, tools and experiments |
| OpenAI News | first-party lab announcements |
| Google AI Blog | first-party product/research announcements |
| Google DeepMind | first-party research announcements |
| TechCrunch AI | industry news |
| MIT Technology Review AI | analysis and context |
| 量子位 QbitAI | Chinese-language AI news |
| The Verge AI | consumer/industry coverage |

This is a moderate set: first-party labs, industry, analysis, technical blogging,
and Chinese coverage. It is not exhaustive. It deliberately excludes high-volume
feeds (e.g. Hugging Face) that would flood the selection and distort the small
weekly digest. Chat products can search the wider web; that difference is part of
what the experiment measures.

The pre-flight probe is in `source_audit.md` / `source_audit.json` (8/8 feeds
reachable at the time of the audit). The three formal runs used a direct
connection after the local proxy became unreliable; no feed failures were
reported. The actual Horizon run report is authoritative for fetch success and
item counts.

### Pilot finding that shaped the final config

The first two pilot runs used one combined `ai-news`/`ai-tools` quota. They
selected 6-7 of 10 items from Simon Willison, even though seven other feeds
produced items. That is a real source-concentration finding, not a crawler
failure. The final config therefore splits the quota:

- `ai-news`: limit 8
- `ai-tools`: limit 2

The pilot artifacts are under `pilot/` and are not used as the three formal
repeats. The final three runs use the split quota.

## Horizon runs

Three independent runs, same config, same 168-hour window:

```bash
for i in 1 2 3; do
  NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost \
      ~/miniconda3/envs/horizon/bin/python skills/horizon/scripts/horizon_ops.py \
      run_pipeline \
      --params '{"hours":168,"languages":["zh"],"config_path":"experiments/ai-weekly/config.json","enrich":false}' \
      --runs-root experiments/ai-weekly/runs \
      --horizon-path /home/crh/Projects/Horizon \
      > experiments/ai-weekly/results/run-$i.json \
      2> experiments/ai-weekly/results/run-$i.log
done
```

### Language parity pass

The initial selection runs used `enrich:false` to keep the comparison focused on
collection/scoring/selection. After the winning items were fixed, the same three
runs were enriched in place (no re-fetch, no re-score) to generate `zh` artifacts
and Chinese summaries. The selected item sets are unchanged.

```bash
for rid in <run-id-1> <run-id-2> <run-id-3>; do
  uv run python skills/horizon/scripts/horizon_ops.py enrich_items \
    --params "{\"run_id\":\"$rid\",\"config_path\":\"experiments/ai-weekly/config.json\"}" \
    --runs-root experiments/ai-weekly/runs --horizon-path /home/crh/Projects/Horizon
  uv run python skills/horizon/scripts/horizon_ops.py generate_summary \
    --params "{\"run_id\":\"$rid\",\"language\":\"zh\",\"source_stage\":\"enriched\",\"config_path\":\"experiments/ai-weekly/config.json\"}" \
    --runs-root experiments/ai-weekly/runs --horizon-path /home/crh/Projects/Horizon
done
```

Artifacts:

- `runs/<run_id>/` — raw/scored/filtered/enriched items, meta, summary
- `results/run-*.json` — helper response
- `results/horizon-summary-r*.md` — the three Horizon digests
- `audit.md` / `audit.json` — generated per-run and stability report
- `pilot/` — two early combined-quota runs used only to document source concentration
- `source_audit.md` — feed reachability/volume pre-flight


### Frozen treatment

The eight-source config is frozen for all three formal runs. Do not add or remove
sources between repeats or after seeing a web-chat answer. A low overlap with
ChatGPT is a result about source coverage, not a reason to change the treatment
mid-experiment. A broader-source variant, if time permits, must be a separate
exploratory arm with its own runs and a clear label.


### Why not use the wizard's default AI preset?

The local preset catalog's `AI` match has eight entries:

- r/MachineLearning
- r/LocalLLaMA
- Simon Willison
- Karpathy GitHub user events
- vLLM GitHub releases
- 量子位
- 新智元
- AIHOT Daily

Only Simon Willison and 量子位 overlap with this experiment's eight sources. The
default is not a superset: it adds Reddit, GitHub, and two Chinese feeds, but
removes OpenAI, Google AI, Google DeepMind, TechCrunch, MIT Technology Review,
and The Verge. It is a different treatment, not a more comprehensive one.
Reddit was also unreachable in this environment, and GitHub without a token can
be rate-limited, so switching now would both invalidate the frozen H1 runs and
make the run less reliable. A wizard-default arm can be a separate H2 later.

## Web-chat baselines

Collect at least ChatGPT and DeepSeek; Kimi and Qwen are optional if time permits.
Use **fresh sessions**, disable memory/personalization, and record the model
version and search state.

For each product and repeat:

1. Copy the prompt from `prompts/` (the actual dates are generated after the first
   Horizon run; do not change the window per product).
2. Paste it once, with web search on.
3. Do not ask follow-up questions.
4. Save the raw answer as `results/raw_chat/<product>-r<repeat>.md`.
5. Fill the matching row in `chat_runs.csv` (or use `chat_run_template.md`) and
   take a screenshot.
6. Verify every URL; mark dead/redirected links in the coding sheet.

Do not automate scraping the web products; manual collection respects their terms
and keeps the comparison honest.

## Coding

Use `coding_sheet.csv` for item-level coding and `reference_events.csv` for the
reference event list.

Reference events:

1. Build 5-10 events for the AI week from independent, authoritative sources.
2. Two reviewers merge duplicates and verify dates/URLs.
3. Do not use Horizon's score to decide whether an event is real.

Item coding:

- `event_id`: map to the reference event, or write `new:<short-id>` for a
  plausible event not in the reference set.
- `in_window`: `yes/no/unknown`.
- `link_ok`: `yes/no/paywall`.
- `factual`: `yes/partial/no` after opening the source.
- Human quality ratings (1-5) can be added as extra columns.

## Metrics

- Reference-event coverage: covered events / reference events.
- Precision: items that are real, in-window, and correctly linked / all items.
- Source diversity: distinct publishers/domains per output.
- Duplication: within-output duplicate events / items.
- Novelty: events covered by one system but not the others.
- Link validity: valid links / all links.
- Auditability: run artifacts, source URL, score reason, replayable (0-3 rubric).
- Cost: Horizon token usage from run metadata (if exposed); chat latency and
  human verification time.

## Analysis and limitations

Report descriptive statistics and confidence intervals. With this sample size,
do not claim universal superiority. Record:

- chat model/version, search availability, region, account tier;
- Horizon commit, config, model, and run IDs;
- prompt wording and any refusals;
- reference-event selection bias;
- the fact that Horizon's source set is curated while chat products search the
  open web.

The expected result may be mixed: Horizon should be stronger on source diversity,
deduplication, provenance, and reproducibility; chat products may be faster and
more conversational for a single question. That mixed result is more credible
than "Horizon wins everywhere".

## Files

- `config.json` — AI-only Horizon experiment config
- `source_audit.py` — feed reachability/volume probe
- `audit_run.py` — Horizon run-artifact report
- `prompts/ai_template.md` — baseline prompt with date placeholders
- `prompts/ai_actual.md` — generated prompt with the actual run window
- `chat_run_template.md` — per-chat record card
- `coding_sheet.csv` — item-level coding sheet
- `reference_events.csv` — reference event list
- `results/` — generated reports and raw chat answers (raw chat is gitignored)
