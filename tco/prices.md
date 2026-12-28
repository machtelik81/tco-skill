# prices.md — editable price table for the tco skill

last_updated: 2026-12-28
confirm_threshold: 2.00   # USD. Ask the user before executing a plan whose estimated total exceeds this. Edit freely.

All prices: USD per 1M tokens, standard tier. Cache-read prices and the batch discount are listed separately below; the Input/Output columns are the uncached standard rates.

## Claude (source: https://platform.claude.com/docs/en/about-claude/pricing, fetched 2026-12-28)

| Tier | Model | Input | Output | Status |
|---|---|---|---|---|
| low | Claude Haiku 5.5 (prompts ≤100k) | 0.10 | 0.50 | verified (over 100k tokens: 0.50 / 2.50) |
| mid | Claude Sonnet 5.6 | 2.00 | 10.00 | verified |
| high | Claude Opus 5.6 | 4.00 | 20.00 | verified |
| (unmapped) | Claude Fable 5.2 | 8.00 | 40.00 | verified; not used by this skill |

### Claude cache and batch

| Model | Cache read (per 1M) | Note |
|---|---|---|
| Haiku 5.5 (≤100k) | 0.01 | 0.1× base input (over 100k tokens: 0.05) |
| Sonnet 5.6 | 0.10 | 0.05× base input |
| Opus 5.6 | 0.20 | 0.05× base input |
| Fable 5.2 | 0.20 | 0.025× base input |

Cache write: 1.25× base input (5-minute TTL) or 2× (1-hour TTL). Message Batches API: 50% off, stacks with caching; only for the API, not for CLI sessions. Prompts below the model's minimum cacheable length are not cached.

## GPT / Codex (source: https://developers.openai.com/api/docs/pricing, fetched 2026-12-28, standard tier, ≤272K input)

| Tier | Model | Input | Output | Cache read | Status |
|---|---|---|---|---|---|
| low | gpt-6-luna | 0.10 | 0.50 | 0.01 | verified |
| mid | gpt-6.1-terra | 1.00 | 5.00 | 0.05 | verified |
| high | gpt-6.2-sol | 2.00 | 10.00 | 0.10 | verified |
| (unmapped) | gpt-6.3-astra | 8.00 | 40.00 | 0.40 | verified; not used by this skill |

Reasoning effort (low/medium/high) changes billed output tokens, not the per-token price. Effort-to-token multipliers: UNVERIFIED. Fallback relative output-volume factors (heuristic, not measured): low 1.0 / medium 1.5 / high 2.5.
Above 272K input tokens the whole request costs 2× input, 2× cache read and 1.5× output.

## Fallback relative cost factors (use only if a price above is UNVERIFIED or stale)

Blended cost per task, low tier = 1: mid ≈ 20, high ≈ 40 (Claude, derived from the table above at a 4:1 input:output mix). Heuristic.

## Overhead constants (heuristics, UNVERIFIED — tune from experience)

- context_dup: tokens each subagent re-reads (instructions + shared files). Default 5,000.
- return_flow: ~300 tokens per subagent result, read by the root at root input price.
- integration: per subagent, root spends ~2,000 input + 1,000 output tokens at root-tier price.
- rework_risk: expected redo cost = P(fail) × cost of subtask. Default P: 5% when tier fits difficulty, 30% if one tier too low, 60% if two tiers too low.
- calls_per_agent_run: number of model calls an agentic job makes. No safe default: measure it from past runs of the same kind (session records, usage reports). Observed in one project: 24 to 180 calls per run, with 50k to 150k context re-read on each call; do not reuse these numbers elsewhere.
