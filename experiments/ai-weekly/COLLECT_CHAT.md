# Collect web-chat baselines

Horizon runs are ready. Use `prompts/ai_actual.md` unchanged for every product
and repeat.

## Products and repetitions

- ChatGPT (web, browsing on)
- DeepSeek (web, search on)
- Optional: Kimi, Qwen

Three fresh sessions per product. Do not reuse a conversation for a second
repeat.

## Per session

1. Open a new/incognito chat and disable memory/personalization.
2. Confirm the search toggle is on; record it.
3. Paste the whole prompt once. Do not add follow-ups or hints.
4. Save the raw answer to:
   `results/raw_chat/<product>-r<repeat>.md`
5. Take a screenshot.
6. Fill the matching row in `chat_runs.csv` (recommended), or copy
   `chat_run_template.md` to `results/raw_chat/<product>-r<repeat>.run.md`.
7. Record the model/version shown in the UI. If the product does not show a
   version, write `unknown`.
8. If the product refuses or cannot browse, save that response anyway and mark it.

## After collection

- Fill `coding_sheet.csv` for every returned item.
- Build `reference_events.csv` from independent sources (5–10 AI events is enough
  for the preliminary comparison).
- Verify every link; mark dead/paywalled/redirected links.
- Keep the raw chat files out of git (they are in `.gitignore`); commit only the
  coded sheets and aggregate metrics if you want to share them.
