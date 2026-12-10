# AI weekly source audit

- Generated: 2026-12-10T10:06:59.451853+00:00
- Window: last 168 hours (since 2026-12-03T10:06:51.491293+00:00)
- Probe only: this checks feed reachability and entry volume; the actual run report is authoritative.

| Source | Status | Entries | In window | Latest | Max content | Extractor |
|---|---:|---:|---:|---|---:|---|
| Simon Willison | 200 | 30 | 26 | 2026-12-10 | 9183 | - |
| OpenAI News | 200 | 1453 | 11 | 2026-12-09 | 683 | trafilatura |
| Google AI Blog | 200 | 20 | 8 | 2026-12-09 | 290 | trafilatura |
| Google DeepMind | 200 | 100 | 1 | 2026-12-08 | 210 | trafilatura |
| TechCrunch AI | 200 | 20 | 20 | 2026-12-10 | 331 | trafilatura |
| MIT Technology Review AI | 200 | 10 | 7 | 2026-12-09 | 18404 | - |
| 量子位 QbitAI | 200 | 20 | 20 | 2026-12-09 | 104182 | - |
| The Verge AI | 200 | 10 | 10 | 2026-12-09 | 1532 | trafilatura |

## How to read this

- A source with a 200 but few entries in the window is reachable but low-volume; it is not necessarily a failure.
- A non-200 or an extraction failure is a source-availability finding, not a Horizon scoring result.
- Chat products may have broader web access; this audit describes Horizon's configured source surface, not a claim that the sources are exhaustive.
