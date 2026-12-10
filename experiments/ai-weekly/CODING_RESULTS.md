# Pilot coding results

Status: **single-coder, 20-item stratified pilot**. Not an inter-rater-validated
or product-representative estimate.

## Sample

- 5 items per product
- 20 items total
- product-blinded sheet (`coding_sheet_prefilled.csv`)
- key in `coding_key.csv`
- one coder, no second coder, no Cohen's kappa
- `factual` labels: `yes / partial / no / unknown`
- `unknown` means the coder could not verify, not that the item is false

## Factual labels

| Product | yes | partial | no | unknown | yes rate | not-incorrect (yes+partial) |
|---|---:|---:|---:|---:|---:|---:|
| ChatGPT | 3 | 0 | 0 | 2 | **60%** | 60% |
| Gemini | 5 | 0 | 0 | 0 | **100%** | 100% |
| DeepSeek | 0 | 2 | 2 | 1 | **0%** | 40% |
| Qwen | 0 | 0 | 0 | 5 | **0%** | 0% |
| All 20 | 8 | 2 | 2 | 8 | 40% | 50% |

The `0%` for Qwen is **not** evidence that all Qwen items are false. All five
sampled Qwen items had no link, so the coder had to mark them `unknown`. That is
an auditability result, not a truth judgment.

Likewise, ChatGPT's two `unknown` items are from run 3, which rendered no URLs;
the claims may be real but could not be verified from the saved answer alone.

## Specificity and factual outcome

| Product | specific URL | generic URL | no URL | factual yes with specific URL |
|---|---:|---:|---:|---:|
| ChatGPT | 3 | 0 | 2 | 3 |
| Gemini | 5 | 0 | 0 | 5 |
| DeepSeek | 1 | 4 | 1 | 0 |
| Qwen | 0 | 0 | 5 | 0 |

This is the clearest pattern in the pilot:

- **specific URL → factual yes** for ChatGPT/Gemini
- **generic URL → partial/no/unknown** for DeepSeek
- **no URL → unknown** for Qwen

DeepSeek's 4/5 `ok` link status is misleading: four links returned HTTP 200, but
only one was specific and none produced a `yes` label. **Link OK is not the same
as evidence.**

## Relationship to the full evidence-precision audit

| Product | Full evidence precision (30/28/30 items) | Pilot sample evidence precision |
|---|---:|---:|
| ChatGPT | 66.7% | 60% (3/5) |
| Gemini | 100% | 100% (5/5) |
| DeepSeek | 26.7% | 20% (1/5) |
| Qwen | 3.3% | 0% (0/5) |

The pilot ordering matches the full audit. The sample is too small to estimate
product-level factual precision, but it is consistent with the interpretation
that **provenance quality is the main driver of whether an item can be verified**.

## What this changes

- **Does not change coverage/unique counts**: those come from the event map, not
  from this 20-item sample.
- **Adds a factual-verification layer** on top of evidence precision.
- **Supports the main narrative**: web products differ less in fluency than in
  traceability; Qwen's weakness is auditability, DeepSeek's is generic sourcing,
  ChatGPT's is inconsistent URL rendering across runs, Gemini is the most
  citeable but not the broadest.
- **Does not support a universal "winner" claim.** Gemini wins this sample on
  factual verifiability, but it also had the lowest consensus coverage and
  included low-value event listings.

## Caveats

- single coder; no inter-rater reliability
- 5 items per product; stratified, not a random product-level sample
- `factual` notes were left blank for the two `no` labels, so the exact reason is
  not recorded; treat them as coder labels, not independently adjudicated facts
- model versions are mostly `auto`
- free tiers, one time window, one domain
- automated link status can be blocked/unreachable even when the page is valid
  (e.g. Hugging Face in the direct check)
