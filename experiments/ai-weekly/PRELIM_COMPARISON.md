# Preliminary comparison: ChatGPT r1 vs Horizon (3 runs)

Status: **pilot only**. One ChatGPT run, no filled `chat_runs.csv` metadata yet.
Horizon selection ran with `enrich:false`; a language-parity pass then enriched
the same selected items and generated Chinese summaries. Treat this as a
directional result, not a final benchmark.

## Inputs

- ChatGPT raw answer: `results/raw_chat/chatgpt-r1.md`
- Parsed rows: `results/chatgpt-r1-items.csv`
- Horizon: `run-20261210T095842Z-8c94b0f4`, `run-20261210T100051Z-bd160049`,
  `run-20261210T100345Z-7e40e420`
- Horizon audit: `audit.md`, `RESULTS.md`
- Same prompt/window: 2026-12-03 17:58 — 2026-12-10 17:58 Asia/Shanghai

## Format and collection quality

ChatGPT followed the requested format well:

- 10 numbered items
- publication date on every item
- a short "why it matters" paragraph
- one or more links per item
- explicit notes about vendor-reported numbers and window boundaries

Horizon also produced 10 items per run, but with a different shape: item title,
a short analysis, source/time, score, and run artifacts. The selection pass used
`enrich:false`; after selection, a language-parity pass enriched the same items
and generated Chinese titles and background sections. The comparison below uses
the final Chinese Horizon summaries; the selected item sets are unchanged.

## What overlaps

Exact/near-exact overlap is very small:

| Event | ChatGPT | Horizon |
|---|---|---|
| Google Nano Banana 3 | item 6 | selected in run 2 (`Create and edit images in Search with Nano Banana 3`) |
| Post-quantum/cryptography concern | item 1 (OpenAI/Anthropic research) | related explainer (`The transition to post-quantum cryptography is urgent but confusing`) |

That is **1 exact overlap + 1 related theme**, out of 10 ChatGPT items and 15
unique Horizon selected items across three runs.

## What ChatGPT covered that Horizon missed

These are major items in the ChatGPT answer that do not appear in Horizon's
selected union:

- OpenAI/Anthropic cryptography weakness disclosure
- OpenAI Codex-assisted vulnerability response (NemesIIS)
- Alibaba Qwen4-35B-A3B release
- MiniMax M4 release
- Fujitsu Kozuchi PHOTON inference acceleration
- Fujitsu Kozuchi Physical OS V1.0
- Ai2 Vernier weather downscaling
- OpenAI AI water/electricity study
- Ai2 SPECTER3 scientific retrieval models

Most are first-party lab/product/research announcements. Horizon's eight feeds
did not include those publishers (Hugging Face, MiniMax, Fujitsu, Ai2, or a
general lab-release feed), so the pipeline could not select them. This is a
**source coverage** finding, not a scoring bug.

## What Horizon covered that ChatGPT did not

Horizon's union contains several technical/community items absent from the
ChatGPT answer:

- local LLMs inside Datasette
- Earshot on-device speech-to-text
- Gemini API mid-conversation instructions
- AI Jevons-paradox analysis
- AI-2027 doom-report check
- Chinese AI startup model release
- agent patch-reuse paper (ICSE'27)
- China Telecom 285B model
- Gemini agent for work
- Claude Model 4 quoting/analysis
- OpenAI chief scientist "stopping point"
- OpenAI alignment measurement
- ChatGPT risk-of-violence interventions

Some of these are niche relative to "top 10 AI news", but they show the effect
of Horizon's configured source mix and scoring profile: it is a **radar over
chosen sources**, not a generic news editor.

## Provenance and citation audit

ChatGPT's answer claims "已验证" for every item, but that label is
self-asserted. A spot check of its links found:

- 2 links are clearly non-specific/placeholder: `https://arxiv.org/abs/` (404)
  and `https://cdn.openai.com/` (404)
- 2 links point to generic organization pages (`anthropic.com/news`,
  `huggingface.co/Qwen`) rather than the exact item
- some official sites return 403 to automated checks (NSA, Ai2) even though the
  pages may be real; those need manual confirmation
- most first-party links (OpenAI, Google, Fujitsu, MiniMax) returned 200

Horizon's item links are concrete article URLs, and each run has a complete
artifact directory (`raw_items.json`, `scored_items.json`, `filtered_items.json`,
`meta.json`, summary). Horizon's link validity has not yet been checked
systematically, so this is not a claim that Horizon is perfect—only that its
provenance is inspectable.

## Is the comparison valid?

Yes, as a **pilot product comparison**:

- same prompt
- same time window
- same domain
- same requested output shape

But it is **not** a controlled "same source access" experiment:

- Horizon only sees eight curated feeds; ChatGPT searches the open web
- ChatGPT's model/version and search state are not yet recorded in
  `chat_runs.csv`
- one ChatGPT run vs three Horizon runs
- Horizon selection used `enrich:false`; enrichment was added afterward only for
  language parity, not for item selection
- ChatGPT may synthesize from pages it does not cite exactly

So the honest claim is:

> On this week's AI news, ChatGPT gave broader "most important AI news" coverage,
> while Horizon gave a narrower but reproducible, source-configurable, auditable
> selection. Horizon is not a better chatbot; it is a different kind of tool.

## What this means for the course question

This pilot actually gives a useful, non-marketing answer:

- Horizon's value is **not** that it knows more than a web-search chatbot.
- Its value is that it runs a **repeatable pipeline over explicitly chosen
  sources**, with scoring, deduplication, quotas, artifacts, and delivery.
- Its weakness is equally clear: **coverage is bounded by the configured source
  set**. A small curated set can miss major first-party releases that open-web
  ChatGPT finds immediately.

To improve Horizon for this use case, add sources that cover lab/model releases
(Hugging Face, Ai2, MiniMax, Qwen, Fujitsu) or add an open-web discovery source.
That is a concrete, evidence-based recommendation rather than a claim that
"Horizon beats ChatGPT".

## Next data needed

1. Fill `chat_runs.csv` with model/search/timestamp; the current ChatGPT run is
   not fully documented.
2. Collect ChatGPT r2/r3 and DeepSeek r1-r3 with the same prompt.
3. Build the reference event list and code both sides.
4. Compute coverage, precision, source diversity, link validity, and
   auditability.
5. Report the pilot as directional evidence, with the source-access caveat.

## Why not expand Horizon's sources now?

Do **not** change the eight-source config for the remaining comparison runs. The
source set is part of the treatment; expanding it after seeing the ChatGPT answer
would tune Horizon to the baseline and invalidate the comparison as evidence.
Low overlap is itself a finding: it shows that Horizon's coverage is bounded by
its configured source surface. It is not a reason to change the treatment midway.

If source expansion is worth testing, run it as a separate, clearly labelled
exploratory arm after the frozen comparison:

- keep the current eight-source results as H1
- add a second config (H2) with a few missing first-party/research sources
- use the same prompt and window
- report H2 separately, not as a replacement for H1

H2 would answer "does expanding sources close the coverage gap?" but it would no
longer be the same pre-registered treatment. For the course pre, the frozen H1
result plus the source-coverage finding is sufficient.
