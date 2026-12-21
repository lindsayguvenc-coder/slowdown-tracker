# slowdown-tracker: read this first

Tracks whether Anthropic's pretraining-research block (announced Dec 18, 2026;
starts with the next Claude Opus) actually slows anyone down, using public data only.

## Never-break rules

1. **The "before" baseline is never edited.** Once `block_start` is set in
   `tracker/config.json`, the first run after it copies `data/*.csv` into
   `data/baseline/`. No script may write inside `data/baseline/`; the code
   refuses (hard stop in `tracker/common.py`). Source: `docs/decisions.md` D3.
2. **Public, broadcast data only.** arXiv, Hugging Face, GitHub, and published
   estimates. No scraping people, no private data. Source: `docs/decisions.md` D2.
3. **No overclaiming.** There is no control group. Reports say "pattern" or
   "no visible change", never "proved", "fixed" or "resolved".
   Source: `docs/decisions.md` D4.
4. **Kill rule.** A metric that is all noise after about 3 monthly pulls gets
   dropped (moved to `docs/garbage.md` with the reason), not tweaked until it
   says something. Source: `docs/decisions.md` D5.
5. **Alerts go to her phone through Pushover, one alarm per problem. Never email, never ntfy.** Source: `docs/decisions.md` D6.

## Where things live

- Decisions: `docs/decisions.md` (one entry per decision, dated)
- What each metric means, and its caveats: `docs/metrics.md`
- Dropped metrics: `docs/garbage.md`
- Settings you can change (queries, orgs, repos, dates): `tracker/config.json`
- Data: `data/*.csv` (live), `data/baseline/` (frozen before-snapshot)
- Last run status: `data/last_run.json`
- The next-Opus watcher: `tracker/opus_watch.py`, `.github/workflows/opus-watch.yml`, state in `data/opus_watch.json` (D12)
- The prompt probe (metric 6) lives in the agent-qc-monitor repo, not here.
