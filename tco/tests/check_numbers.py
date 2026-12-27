"""Recompute the derived figures from the prices in prices.md and compare them with the texts.

Run: python3 tco/tests/check_numbers.py
A figure passes if it equals the computed value rounded to the decimals it is written with.
Token counts are read from the scenario texts, so only the wording is fixed here.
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
failures = 0


def find(pattern, text):
    """Return the numbers at each NUM; stop if the wording no longer matches."""
    match = re.search(pattern.replace("NUM", NUM), text, re.MULTILINE)
    if not match:
        sys.exit(f"FAIL: text not found, update the pattern: {ascii(pattern)}")
    return [Decimal(g.replace(",", "")) for g in match.groups()]


def check(label, stated, computed):
    global failures
    expected = computed.quantize(stated, rounding=ROUND_HALF_UP)
    ok = stated == expected
    failures += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {label}: stated {stated}, computed {expected}")


def scenario(number):
    return SCENARIOS.split(f"\n## {number}. ", 1)[1].split("\n## ", 1)[0]


# USD per 1M tokens as (input, output), Claude table only
price = {t: find(rf"^\| {t} \| Claude [^|]*\| NUM \| NUM \|", PRICES)
         for t in ("low", "mid", "high")}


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
t_in, t_out, usd = find(r"~NUMk in / NUMk out\. Direct ≈ \$NUM even on mid", scenario(1))
check("scenario 1 direct", usd, cost("mid", t_in * 1000, t_out * 1000))

# Scenario 3
text = scenario(3)
t_in, t_out = (n * 1000 for n in find(r"~NUMk in / NUMk out", text))
part_in, part_out, usd = find(r"\(Sonnet\): NUM \+ NUM ≈ \$NUM", text)
direct = cost("mid", t_in, t_out)
check("scenario 3 direct input", part_in, cost("mid", t_in))
check("scenario 3 direct output", part_out, cost("mid", 0, t_out))
check("scenario 3 direct", usd, direct)
n, usd = find(r"NUM low-tier workers × \d+ files: workers ≈ \$NUM", text)
workers = cost("low", t_in, t_out)
check("scenario 3 workers", usd, workers)
n_dup, k_dup, p_low, usd = find(r"dup NUM×NUMk×NUM/1M ≈ \$NUM", text)
check("scenario 3 dup workers", n_dup, n)
check("scenario 3 dup tokens (k)", k_dup, dup / 1000)
check("scenario 3 dup price", p_low, price["low"][0])
check("scenario 3 dup", usd, n * cost("low", dup))
usd, total, percent = find(
    r"root return\+integration \(mid\) ≈ \$NUM → ≈ \$NUM, about NUM% lower", text)
split = workers + n * cost("low", dup) + n * overhead
saving = 100 * (1 - split / direct)
check("scenario 3 return+integration", usd, n * overhead)
check("scenario 3 decomposed", total, split)
check("scenario 3 saving %", percent, saving)

# README example, same case as scenario 3
usd, total, percent = find(
    r"TCO direct \(mid\) ≈ \$NUM, decomposed ≈ \$NUM \(about NUM% lower\)", README)
check("README direct", usd, direct)
check("README decomposed", total, split)
check("README saving %", percent, saving)

# Scenario 4
text = scenario(4)
t_in, t_out, usd = find(r"≈ NUMk in / NUMk out ≈ \$NUM", text)
direct = cost("mid", t_in * 1000, t_out * 1000)
check("scenario 4 direct", usd, direct)
split = Decimal(0)
for name, tier in (("analysis on low", "low"), ("implementation on mid", "mid"), ("tests on mid", "mid")):
    t_in, t_out, usd = find(rf"{name}[^(]*\(NUMk/NUMk ≈ \$NUM\)", text)
    part = cost(tier, t_in * 1000, t_out * 1000)
    check(f"scenario 4 {name}", usd, part)
    split += part + cost(tier, dup) + overhead
usd_dup, usd, total, percent = find(
    r"dup ≈ \$NUM, return\+integration ≈ \$NUM → ≈ \$NUM, about NUM% lower", text)
check("scenario 4 dup", usd_dup, cost("low", dup) + 2 * cost("mid", dup))
check("scenario 4 return+integration", usd, 3 * overhead)
check("scenario 4 decomposed", total, split)
check("scenario 4 saving %", percent, 100 * (1 - split / direct))

# Scenario 6
t_in, t_out, usd = find(r"~NUMk in / NUMk out ≈ \$NUM on mid", scenario(6))
check("scenario 6 direct", usd, cost("mid", t_in * 1000, t_out * 1000))

if failures:
    sys.exit(f"{failures} figure(s) do not match prices.md")
print("all figures match prices.md")
