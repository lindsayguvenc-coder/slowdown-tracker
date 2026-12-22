# Decisions

**D1 (Dec 20, 2026): What this is for.**
Anthropic's Dec 18 post blocks Claude help with LLM pretraining (data, tokenizers,
architectures, optimizers, scaling) at all model sizes, starting with the next
Opus. Its own research models are exempt. It gives no measure of success, no
target, and no end date. This repo watches public data for a pattern after the
block starts. What would count as evidence: a bend in the blocked-topic curves
that the unblocked control curves don't show.

**D2 (Dec 20, 2026): Public data only.** arXiv, Hugging Face, GitHub, published
estimates (Epoch AI). Nothing private.

**D3 (Dec 20, 2026): Freeze a baseline.** The "before" has to be captured
before the next Opus ships, or it's gone. The first pull backfills 24 months.
When the next Opus ships, set `block_start` in `tracker/config.json`; the next
run copies everything into `data/baseline/`, and code refuses to write there
afterward.

**D4 (Dec 20, 2026): No control group, so no proof.** Nobody else is blocking
anything, so any bend could have other causes. Built-in comparisons instead:
unblocked topics (RL, GPU kernels) and the overall cs.CL total.

**D5 (Dec 20, 2026): Kill rule.** About 3 monthly pulls of pure noise and a
metric goes to `docs/garbage.md`. Unhelpful or uninteresting is a fine reason.

**D6 (Dec 20, 2026; changed same day): Alerts.** A failed run sends one
Pushover push (secrets `PUSHOVER_APP_TOKEN`, `PUSHOVER_USER_KEY`). Not ntfy:
she moved her alarms to Pushover on Dec 15 and wants one problem = one alarm.
No email. Contingency: the job runs on the 1st and again on the 8th; the 8th run
only does work if the 1st didn't finish. No second alarm road: this is a
monthly, low-risk job, and a missed alert still leaves a red X on the run.

**D7 (Dec 20, 2026): Manual pieces for now.** Benchmark scores (metric 3) and
Epoch efficiency estimates (metric 5) have no stable free feed, so they're
hand-entered CSVs until a feed turns up.

**D8 (Dec 20, 2026): Flat arXiv queries.** The first real run got server
errors from arXiv on nested queries (brackets and ORs). Queries are now plain
terms joined with AND, run once per category. Each run sends one simple test
query first, so the log shows whether arXiv is down or a query is bad. A
failed query keeps its old value instead of losing it. Also added a "rerun
just one source" option to the workflow.

**D9 (Dec 20, 2026): Ask arXiv for 1 result, not 0.** Even the simple test
query got a server error with max_results=0. arXiv's API forum has a report
of size-dependent server errors on its newer API, so the count query now asks
for 1 result (we still read only the total).

**D10 (Dec 20, 2026): Wait longer when rate-limited.** Run 5 saved 392 of
400 arXiv counts; the other 8 got "too many requests" (HTTP 429). A 429 now
waits for the server's Retry-After time, or at least a minute (longer on each
retry), instead of 10 seconds. The missing 8 get filled by the next run,
because a run only re-pulls months it doesn't have plus the newest two.

**D11 (Dec 20, 2026): Hobbyist signal = forks.** Nothing counted hobbyists
directly, and the block hits all model sizes, so students and hobbyists may
feel it first. Lindsay chose monthly new-fork counts for nanoGPT and nanochat
over counting every small Hugging Face upload (millions, mostly noise).

**D12 (Dec 21, 2026): A watcher for the next Opus.** Lindsay's call: a
Parking Lot row alone would be forgotten, since it waits on Anthropic, not a
date. `opus-watch.yml` runs daily, reads Anthropic's public models page
(platform.claude.com/docs/en/models/overview.md, no key, no AI) and compares
its Opus names with `config.json` → `opus_watch.known`. A new one sends a
Pushover push linking the Parking Lot row (Later tab, row 19), daily, until
`block_start` is set. Can't read the page (or no Opus names on it) 3 days
running: a push says so. The two jobs watch each other: the watcher pushes if
the monthly pull has no good run in 40 days, the monthly pull pushes if the
watcher has none in 3. One problem, one push. When the next Opus ships, add it
to `known` in the same PR that sets `block_start`. Caveat: the name must
start with "Opus"; a differently named model wouldn't be caught.

**D13 (Dec 22, 2026): The block starts Dec 21, 2026.** Claude Opus 5.6 came
out that day (Anthropic's Platform release notes, December 21, 2026), with the
pretraining block in it, so `block_start` is 2026-12-21 and `opus-5-6` joins
`known`. The "before" is what was pulled from Dec 21, 00:03 to 16:33 UTC: 400
arXiv counts, 4,933 Hugging Face models, 150 GitHub rows, 50 fork counts.
Caveat: December 2026 has days from both sides of the block, so it isn't a
clean "before" month or a clean "after" month.
