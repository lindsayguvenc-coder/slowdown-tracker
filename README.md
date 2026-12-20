# slowdown-tracker

Does Anthropic's pretraining-research block (announced Dec 18, 2026) actually
slow anyone down? Anthropic named no measure, no target and no end date, so this
repo collects public numbers before and after, and watches for a pattern.

- Read first: [CLAUDE.md](CLAUDE.md)
- What's measured and why: [docs/metrics.md](docs/metrics.md)
- Decisions: [docs/decisions.md](docs/decisions.md)

Runs by itself on the 1st of each month (backup run on the 8th). Data lands in
`data/`. A failed run sends a phone push.
