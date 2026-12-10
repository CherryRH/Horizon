# Horizon AI weekly audit

- Runs root: `experiments/ai-weekly/runs`
- Runs: 3
- Window: 7 days (168 hours) per run; actual timestamps are in the table below.
- This report is generated from Horizon run artifacts, not from the web-chat baselines.

## Run overview

| Run | Fetched | Merged | Scored | Selected | Fetch status |
|---|---:|---:|---:|---:|---|
| `run-20261210T095842Z-8c94b0f4` | 103 | 103 | 103 | 10 | success |
| `run-20261210T100051Z-bd160049` | 103 | 103 | 103 | 10 | success |
| `run-20261210T100345Z-7e40e420` | 103 | 103 | 103 | 10 | success |

## Source contribution

Fetched is the raw count; selected is the final filtered/list output before enrichment.

| Source | Fetched mean | Selected mean | Selected per run |
|---|---:|---:|---|
| Google AI Blog | 8 | 1.33 | [1, 2, 1] |
| Google DeepMind | 1 | 0 | [0, 0, 0] |
| MIT Technology Review AI | 7 | 1 | [1, 1, 1] |
| OpenAI News | 11 | 0.33 | [0, 1, 0] |
| Simon Willison | 26 | 2 | [2, 2, 2] |
| TechCrunch AI | 20 | 1 | [1, 1, 1] |
| The Verge AI | 10 | 1.67 | [2, 1, 2] |
| 量子位 QbitAI | 20 | 2.67 | [3, 2, 3] |

## Selection mix

| Run | Categories | Profiles | Unique URL domains |
|---|---|---|---:|
| `run-20261210T095842Z-8c94b0f4` | {'ai-news': 8, 'ai-tools': 2} | {'tech-news': 10} | 6 |
| `run-20261210T100051Z-bd160049` | {'ai-news': 8, 'ai-tools': 2} | {'tech-news': 10} | 7 |
| `run-20261210T100345Z-7e40e420` | {'ai-news': 8, 'ai-tools': 2} | {'tech-news': 10} | 6 |

## Run stability

- Selected counts: [10, 10, 10]
- Selected item overlap: 5 common, 15 union, Jaccard 0.3333

## Fetch failures and dedup

- No per-feed failures reported.
- `run-20261210T095842Z-8c94b0f4`: topic dedup removed 4, balanced digest removed 20
- `run-20261210T100051Z-bd160049`: topic dedup removed 2, balanced digest removed 21
- `run-20261210T100345Z-7e40e420`: topic dedup removed 3, balanced digest removed 19

## Interpretation notes

- A high fetched count with a low selected count is not a failure: the score threshold and digest quota are doing their job.
- A feed with zero selected items can still be useful for recall; inspect its raw items before removing it.
- The three runs are not independent random samples: the AI model may return similar scores and the same feed window overlaps.
- Web chat products have different search/tooling and cannot be compared on raw source count alone; compare verified event coverage and provenance.
