"""Recompute the derived figures from the prices in prices.md and compare them with the texts.

Run: python3 tco/tests/check_numbers.py
USD amounts require at least two decimal places. Derived figures are rounded to the
stated precision, and token counts in the README's "Decompose" example must match
scenario 3 exactly.
"""
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRICES = (ROOT / "tco/prices.md").read_text(encoding="utf-8")
SCENARIOS = (ROOT / "tco/tests/scenarios.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")

NUM = r"(\d+(?:,\d{3})*(?:\.\d+)?)"
USD = r"(\d+(?:,\d{3})*\.\d{2,})(?![.,]?\w)"
failures = 0


def find(pattern, text):
    """Return numbers at NUM and USD placeholders, or stop on a format mismatch."""
    match = re.search(pattern.replace("NUM", NUM).replace("USD", USD), text, re.MULTILINE)
    if not match:
        sys.exit(f"FAIL: text or number format does not match: {ascii(pattern)} "
                 "(USD requires at least two decimal places)")
    return [Decimal(g.replace(",", "")) for g in match.groups()]


def check(label, stated, computed, *, exact=False):
    global failures
    expected = computed if exact else computed.quantize(stated, rounding=ROUND_HALF_UP)
    ok = stated == expected
    failures += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {label}: stated {stated}, computed {expected}")


def scenario(number):
    return SCENARIOS.split(f"\n## {number}. ", 1)[1].split("\n## ", 1)[0]


# USD per 1M tokens as (input, output), Claude table only
price = {t: find(rf"^\| {t} \| Claude [^|]*\| USD \| USD \|", PRICES)
         for t in ("mid", "high")}
base_in, base_out, long_in, long_out = find(
    r"^\| low \| Claude Haiku [^|\n]*\| USD \| USD \| "
    r"[^|\n]*\(over 100k tokens: USD / USD\) \|", PRICES)
price["low"] = (base_in, base_out)

long_rates_ok = (long_in >= base_in and long_out >= base_out
                 and long_in * base_out == long_out * base_in)
failures += not long_rates_ok
print(f"{'ok  ' if long_rates_ok else 'FAIL'} Haiku over 100k rates: "
      f"{long_in} / {long_out} vs base {base_in} / {base_out} "
      "(each rate must be at least its base rate and use the same multiplier)")


def cost(tier, tokens_in, tokens_out=0):
    p_in, p_out = price[tier]
    return (tokens_in * p_in + tokens_out * p_out) / 1_000_000


# Fallback factors
mix_in, mix_out = find(r"at a NUM:NUM input:output mix", PRICES)
mid_factor, high_factor = find(r"low tier = 1: mid ≈ NUM, high ≈ NUM", PRICES)
check("factor mid", mid_factor, cost("mid", mix_in, mix_out) / cost("low", mix_in, mix_out))
check("factor high", high_factor, cost("high", mix_in, mix_out) / cost("low", mix_in, mix_out))

# Overhead constants
dup, = find(r"^- context_dup: .*Default NUM", PRICES)
flow, = find(r"^- return_flow: ~NUM tokens", PRICES)
int_in, int_out = find(r"^- integration: .*~NUM input \+ NUM output", PRICES)
overhead = cost("mid", flow + int_in, int_out)  # per subagent, root on mid

# Scenario 1
t_in, t_out, usd = find(r"~NUMk in / NUMk out\. Direct ≈ \$USD even on mid", scenario(1))
check("scenario 1 direct", usd, cost("mid", t_in * 1000, t_out * 1000))

# Scenario 3
text = scenario(3)
t_in, t_out = (n * 1000 for n in find(r"~NUMk in / NUMk out", text))
part_in, part_out, usd = find(r"\(Sonnet\): USD \+ USD ≈ \$USD", text)
direct = cost("mid", t_in, t_out)
check("scenario 3 direct input", part_in, cost("mid", t_in))
check("scenario 3 direct output", part_out, cost("mid", 0, t_out))
check("scenario 3 direct", usd, direct)
n, usd = find(r"NUM low-tier workers × \d+ files: workers ≈ \$USD", text)
workers = cost("low", t_in, t_out)
check("scenario 3 workers", usd, workers)
n_dup, k_dup, p_low, usd = find(r"dup NUM×NUMk×USD/1M ≈ \$USD", text)
check("scenario 3 dup workers", n_dup, n)
check("scenario 3 dup tokens (k)", k_dup, dup / 1000)
check("scenario 3 dup price", p_low, price["low"][0])
check("scenario 3 dup", usd, n * cost("low", dup))
usd, total, percent = find(
    r"root return\+integration \(mid\) ≈ \$USD → ≈ \$USD, about NUM% lower", text)
split = workers + n * cost("low", dup) + n * overhead
saving = 100 * (1 - split / direct)
check("scenario 3 return+integration", usd, n * overhead)
check("scenario 3 decomposed", total, split)
check("scenario 3 saving %", percent, saving)

# README example "Do not decompose"
readme_in, readme_out, usd = find(r"~NUMk in / NUMk out, direct ≈ \$USD", README)
check("README single fix direct", usd, cost("mid", readme_in * 1000, readme_out * 1000))

# README example "Decompose", same case as scenario 3
usd, total, percent, readme_in, readme_out, readme_dup = find(
    r"TCO direct \(mid\) ≈ \$USD, decomposed ≈ \$USD \(about NUM% lower\)\.\s+"
    r"Assumptions: NUMk in / NUMk out; context_dup NUMk per worker", README)
check("README input tokens (k)", readme_in, t_in / 1000, exact=True)
check("README output tokens (k)", readme_out, t_out / 1000, exact=True)
check("README dup tokens (k)", readme_dup, k_dup, exact=True)
check("README direct", usd, direct)
check("README decomposed", total, split)
check("README saving %", percent, saving)

# Scenario 4
text = scenario(4)
t_in, t_out, usd = find(r"≈ NUMk in / NUMk out ≈ \$USD", text)
direct = cost("mid", t_in * 1000, t_out * 1000)
check("scenario 4 direct", usd, direct)
split = Decimal(0)
for name, tier in (("analysis on low", "low"), ("implementation on mid", "mid"), ("tests on mid", "mid")):
    t_in, t_out, usd = find(rf"{name}[^(]*\(NUMk/NUMk ≈ \$USD\)", text)
    part = cost(tier, t_in * 1000, t_out * 1000)
    check(f"scenario 4 {name}", usd, part)
    split += part + cost(tier, dup) + overhead
usd_dup, usd, total, percent = find(
    r"dup ≈ \$USD, return\+integration ≈ \$USD → ≈ \$USD, about NUM% lower", text)
check("scenario 4 dup", usd_dup, cost("low", dup) + 2 * cost("mid", dup))
check("scenario 4 return+integration", usd, 3 * overhead)
check("scenario 4 decomposed", total, split)
check("scenario 4 saving %", percent, 100 * (1 - split / direct))

# Scenario 6
t_in, t_out, usd = find(r"~NUMk in / NUMk out ≈ \$USD on mid", scenario(6))
check("scenario 6 direct", usd, cost("mid", t_in * 1000, t_out * 1000))

if failures:
    sys.exit(f"{failures} number check(s) failed")
print("all number checks passed")
