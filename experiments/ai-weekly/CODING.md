# Manual coding protocol

The scripts are a screening layer. Final `coverage` and `precision` should come
from a small, blind, manually adjudicated coding pass.

## 1. Build the reference event list

Create `reference_events.csv` with 10–15 events:

```text
event_id,canonical_title,event_date,domain,definition,reference_url_1,reference_url_2
```

Rules:

- One row = one underlying announcement/transaction/study, not a theme.
- Do not merge related but distinct events (e.g. OpenAI/Anthropic's cryptography
  research and Microsoft's post-quantum migration post are different events).
- Prefer first-party URLs; add one independent source where possible.
- Keep the event set fixed before coding the outputs.

## 2. Prepare the coding sheet

`coding_sheet.csv` should have one row per returned item, in randomized order,
with the product name hidden:

```text
item_uid,title,url,date,event_id,in_window,specific_url,link_status,factual,notes
```

You can prefill `event_id`, `in_window`, `specific_url`, and `link_status` from
`event_map.csv` + `link_audit.csv`; the human should review and correct them.

## 3. Code each item

For each item:

1. **event_id**: map to a reference event; use `new:<id>` only for a real event
   missing from the reference list. Do not force a match.
2. **in_window**: `yes/no/unknown` based on the event date, not the article date.
3. **specific_url**: `yes/no` after opening the primary link.
4. **link_status**: `ok/blocked/dead/paywall/unreachable`.
5. **factual**: `yes/partial/no/unknown` after checking the claim against the
   primary source. Mark `unknown` instead of guessing.
6. **notes**: one line on why an item is partial/no or a near-duplicate.

## 4. Single-coder protocol (course fallback)

A second coder is useful but not required for this course pilot. If only one
person is available:

- Code the 20-item blinded sample in one pass.
- Wait at least 30 minutes, then re-code 5 randomly selected items without
  looking at the first labels; report the agreement informally.
- Record every `unknown` instead of guessing.
- State explicitly in the report: "single coder; no inter-rater kappa".
- Do not present the result as an inter-rater-validated study.

If a second coder becomes available later, use the same sheet and compute Cohen's
kappa for `event_id`, `in_window`, and `factual`.

## 5. Compute final metrics

- **Coverage** = covered reference events / reference events, per product.
- **Precision** = `factual == yes` items / all items, per product. Report
  `partial` and `unknown` separately.
- **Evidence precision** = specific_url == yes and in_window == yes / all items.
- **Unique events** = event IDs covered by exactly one product / all coded events.
- **Link validity** = `link_status == ok` / items with a link.

## 6. Scope for this course

A full 118-item double-code is expensive. A defensible pilot is:

- 10 reference events
- 5 items per product × 4 products = 20 items
- one coder (acceptable course fallback)
- optional 5-item re-check after a break
- report the resulting coverage/precision with explicit small-sample and
  single-coder caveats

The remaining items can be machine-prefilled and spot-checked. Do not present
the keyword metrics as final without this pass.
