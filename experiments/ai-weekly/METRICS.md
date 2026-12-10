# Preliminary metrics

Status: **machine-assisted pilot metrics**. The event map is keyword-based; a
manual coding pass is still required before treating these as final research
numbers.

## Definitions

- **Specific primary URL**: the item's first URL points to an article/page, not
  a homepage, `/news`, `/blog`, `/search`, an organization root, or an empty
  placeholder.
- **Evidence precision**: items with both a specific primary URL and a date
  inside the 7-day window / all items. This is an auditability proxy, not a
  factual-accuracy score.
- **Link OK**: the primary URL returned HTTP 200–399 to an automated check.
  `blocked` (401/403/429) and `unreachable` are reported separately and are not
  treated as dead links.
- **Consensus event coverage**: distinct events from the 14-event cross-product
  consensus set covered by the product in any repeat / 14.
- **Unique events**: event clusters covered by only one product, using the
  keyword-assisted `event_map.csv`.
- **Union coverage**: product events / all 61 event clusters in the four-product
  union. This is inflated by each product's own unique events, so compare it
  alongside unique events, not alone.

## Table

| Product | Items | Specific primary URL | Link OK | Evidence precision | Consensus coverage | Unique events | Union coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | 30 | 20 | 16/30 | 20/30 = **66.7%** | 9/14 = **64.3%** | **13** | 36.1% |
| DeepSeek | 30 | 8 | 22/30 | 8/30 = **26.7%** | 12/14 = **85.7%** | **10** | 36.1% |
| Gemini | 28 | 28 | 21/28 | 28/28 = **100%** | 7/14 = **50.0%** | **14** | 34.4% |
| Qwen | 30 | 1 | 1/30 | 1/30 = **3.3%** | 11/14 = **78.6%** | **10** | 34.4% |
| Horizon | 30 | 30 | 29/30 unique URLs 200 (1 bot-blocked) | 30/30 = **100%** | 4/14 = **28.6%** | **9** (vs. chat products) | n/a |

Notes:

- Qwen's high consensus coverage is misleading in isolation: it often covers an
  event without giving a usable link. Coverage says "mentioned the event";
  evidence precision says "can you audit the claim".
- DeepSeek also covers many consensus events, but 20 of its 30 primary links are
  generic homepages or repost pages.
- Gemini has the cleanest primary citations but the lowest consensus coverage
  and the most one-off/policy/low-value events.
- ChatGPT has the best balance of specific citations and broad event coverage,
  but its third run rendered no URLs at all.
- Horizon has the strongest evidence trail but belongs to a different treatment:
  eight fixed sources, no open-web search. Its lower consensus coverage is the
  expected source-boundedness result, not a parser failure.

## The 14 consensus events (keyword-assisted)

`minimax`, `nano_banana`, `us_policy`, `crypto`, `gemini_agent`, `meta_muse`,
`ms_safety`, `qwen4`, `amd_robotec`, `anthropic_policy`, `china_models`,
`deepseek_ipo`, `nvidia_fin`, `openai_energy`.

`us_policy` and `china_models` are deliberately broad theme buckets and should
be split during manual coding. This is why the event numbers are marked as
preliminary.

## Link status detail

| Product | ok | blocked | dead | timeout/unreachable | no link |
|---|---:|---:|---:|---:|---:|
| ChatGPT | 16 | 3 | 0 | 1 | 10 |
| DeepSeek | 22 | 1 | 0 | 5 | 2 |
| Gemini | 21 | 2 | 0 | 5 | 0 |
| Qwen | 1 | 0 | 0 | 0 | 29 |
| Horizon | 14/15 unique URLs 200 | 1/15 unique URLs 403 | 0 | 0 | 0 |

Blocked/unreachable results are not proof that a page is invalid: several
official sites reject automated clients. They are still auditability friction.

## Source files

- `results/chat_items.csv` — 118 parsed chat items
- `results/link_audit.csv` — specificity and HTTP status per item
- `results/event_map.csv` — keyword-assisted event mapping
- `results/event_metrics.csv` — machine-readable metrics
- `results/horizon_items.csv` — 30 Horizon selected items (3 × 10)
