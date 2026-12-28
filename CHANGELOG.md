# Changelog

## v0.3.0 - 2026-12-28

- `prices.md`: all prices re-verified on the provider pages (`last_updated: 2026-12-28`). Claude Sonnet 5.6 and Opus 5.6 replace 5.5 at unchanged prices; Fable 5.2 replaces 5.1.
- Codex tiers now map to gpt-6-luna / gpt-6.1-terra / gpt-6.2-sol instead of the gpt-5.6 models, in `SKILL.md` and `prices.md`, with verified cache-read prices. gpt-6.1-terra requires Codex CLI 0.159.0 or later.
- `prices.md`: corrected the fallback relative cost factors to mid ≈ 20 and high ≈ 40 (were 12 and 25), as derived from the Claude table at a 4:1 mix.
- Scenarios 3, 4 and 6 and the README example: corrected amounts and savings; no expected decision changes.
- New `tco/tests/check_numbers.py` (standard library only): recomputes the factors and the amounts of scenarios 1, 3, 4 and 6 from `prices.md`.
- The number checker requires at least two decimal places for parsed USD amounts, matches README token counts against scenario 3, recomputes the amount in the README's first example, and checks that Haiku rates over 100k tokens use a consistent multiplier of at least one.

## v0.2.0 - 2026-10-11

- Billing mode: ask API vs subscription once; on a subscription report tokens first, USD as notional.
- Gate uses measured usage records before estimating, and prices agent runs by calls × context (cache reads) instead of the first prompt only.
- Borderline rule: decomposition 15-30% cheaper with a real isolation benefit is shown to the user, not decided silently.
- Step 3 compares actual usage (when reported by the tool) with the estimate and names the cause of deviations above 2x.
- `prices.md`: Claude cache-read prices, cache-write factors and the 50% batch discount (partial read, re-verify); new constant `calls_per_agent_run`.
- Two new scenarios (8: model choice from measured data, 9: borderline decomposition).

## v0.1.0 - 2026-10-09

First public release.

- TCO gate: compares total cost of a direct run against a decomposed run and decomposes only when it is clearly cheaper (rule of thumb: at least 30% lower), quality risk is not higher, and at least two subtasks are independent.
- Two-phase gate for plan-only requests (Step 1b).
- Tier table (low / mid / high) with subagent rules; root is the sole integrator.
- Platform mapping for Claude Code (haiku / sonnet / opus) and Codex CLI 0.153.4.
- `prices.md` with a price snapshot (last_updated: 2026-10-08), overhead constants and a staleness warning after 90 days.
- 7 test scenarios in `tco/tests/scenarios.md`.
- Known gaps: the Codex `spawn_agent` model override is derived from binary strings and not verified in a live run [uncertain]; overhead constants and effort multipliers are UNVERIFIED heuristics.
