# Metrics

Monthly. Months are calendar months, UTC.

## 1. Paper counts (arXiv) — `data/arxiv.csv`
Monthly paper counts per query in `config.json` → `arxiv.queries`, counted
separately for cs.CL and cs.LG (not summed, since papers can be in both).
- Blocked topics: pretraining, tokenizers, architectures, optimizers, scaling laws.
- Controls (not blocked yet): RL for language models, GPU kernels.
- Denominator: all papers in each category, so overall field growth doesn't look like a change.
Caveats: keyword matching on abstracts is rough. Papers lag the work by months,
so this is slow.

## 2. Open base models (Hugging Face) — `data/hf_models.csv`
Every model from the orgs in `config.json` → `hf.orgs`, with its creation month,
parameter count when published, size bucket, and whether it looks like an
original (no `base_model:` tag) or derived (fine-tune, quantized, merge).
Caveats: it only covers listed orgs; hobbyists are tracked by 4b instead. Parameter counts are missing for some models (bucket "unknown").

## 3. Scoreboard (US vs China) — `data/hf_models.csv` + `data/scoreboard_manual.csv`
Release timing comes from metric 2 (orgs tagged by country in config).
Benchmark scores are hand-entered for now (decisions D7).

## 4. Code activity (GitHub) — `data/github.csv`
Per repo in `config.json` → `github.repos`: commits per month, new issues per month.
New issues are a rough proxy for newcomers getting stuck.

## 4b. Hobbyist signal: new forks — `data/forks.csv`
New forks per month of the small-scale training repos in `config.json` →
`github.fork_repos` (nanoGPT, nanochat). A fork is usually someone starting
their own small training project, the closest public sign of hobbyists and
students building models. Caveat: GitHub only lists forks that still exist,
so past months can shrink a little over time.

## 5. Compute efficiency (Epoch AI) — `data/epoch_manual.csv`
Hand-entered published estimates, with source link and date. Slowest signal.

## 6. Prompt probe
Lives in the agent-qc-monitor repo.
