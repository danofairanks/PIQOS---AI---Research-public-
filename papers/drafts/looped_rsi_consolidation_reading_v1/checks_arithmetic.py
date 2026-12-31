"""Arithmetic checks on printed numbers in arXiv:2612.47265v1 ("Looped-RSI").
Standard library only. Every input number here is copied from the paper's own
text/tables (quoted in the reading); this script only recomputes ratios/sums
from them, plus one factual author-list overlap check against a companion
paper cited in the same paper's own Related Work section.
"""

def check(label, computed, printed, tol_rel=0.02):
    diff = abs(computed - printed) / abs(printed)
    status = "PASS" if diff <= tol_rel else "FAIL"
    print(f"[{status}] {label}: computed={computed:.4f} printed={printed} rel_diff={diff:.4%}")
    return status == "PASS"

results = []

# --- Headline ratio claims (Fig. 2, abstract "up to 9.9x") ---
babyai_rsi, babyai_hyper = 100.0, 84.0
crafter_qwen_rsi, crafter_qwen_hyper = 9.09, 5.45
crafter_gemini_rsi, crafter_gemini_hyper = 49.1, 9.8
minihack_gemini_rsi, minihack_gemini_hyper = 41.7, 4.2

ratios = {
    "BabyAI/Qwen ratio": (babyai_rsi / babyai_hyper, None),
    "Crafter/Qwen ratio": (crafter_qwen_rsi / crafter_qwen_hyper, None),
    "Crafter/Gemini ratio (paper states 5.0x)": (crafter_gemini_rsi / crafter_gemini_hyper, 5.0),
    "MiniHack/Gemini ratio (paper states 9.9x, abstract 'up to 9.9x')": (minihack_gemini_rsi / minihack_gemini_hyper, 9.9),
}
computed_ratios = []
for name, (computed, printed) in ratios.items():
    computed_ratios.append(computed)
    if printed is not None:
        results.append(check(name, computed, printed, tol_rel=0.01))
    else:
        print(f"[INFO] {name}: computed={computed:.4f} (paper states absolute scores only, no ratio printed)")

print(f"[INFO] Spread of all 4 ratios: {min(computed_ratios):.2f}x - {max(computed_ratios):.2f}x "
      f"(abstract headlines the maximum, 'up to 9.9x')")

# --- Table 10 compute accounting (BabyAI, Qwen) ---
babyai_total_calls = 25800  # "~25.8K" in text/table
consolidation_breakdown = {
    "synthesis (task+improver)": 211,
    "acceptance evaluation": 1477,
    "improver probing": 845,
    "probe-children evaluation": 3462,
}
synthesis_pct = consolidation_breakdown["synthesis (task+improver)"] / babyai_total_calls * 100
results.append(check("synthesis calls as % of BabyAI total (paper states 'approximately 0.8%')",
                      synthesis_pct, 0.8, tol_rel=0.05))

# --- Table 12 (Paper Review LLM-call accounting) ---
rsi_meta, rsi_eval, rsi_consolidation = 1278, 10435, 1936
rsi_total_printed = 13649
rsi_total_computed = rsi_meta + rsi_eval + rsi_consolidation
results.append(check("Looped-RSI Paper-Review total calls (sum of 3 line items)",
                      rsi_total_computed, rsi_total_printed, tol_rel=0.001))

hyper_meta, hyper_eval = 2246, 127336
hyper_total_printed = 129582
hyper_total_computed = hyper_meta + hyper_eval
results.append(check("HyperAgent Paper-Review total calls (sum of 2 line items)",
                      hyper_total_computed, hyper_total_printed, tol_rel=0.001))

call_reduction_ratio = hyper_total_printed / rsi_total_printed
results.append(check("Paper-Review call-reduction ratio (paper states 'approximately 9.5x fewer')",
                      call_reduction_ratio, 9.5, tol_rel=0.01))

# --- Table 13 (Paper Review final evaluation, 5 independent runs) ---
import statistics

rsi_runs = [0.88, 0.86, 0.88, 0.92, 0.88]
hyper_runs = [0.80, 0.80, 0.79, 0.81, 0.81]

rsi_mean = statistics.mean(rsi_runs)
rsi_sd = statistics.stdev(rsi_runs)  # sample stdev, ddof=1 (n-1), standard default
results.append(check("Looped-RSI test mean (5 runs)", rsi_mean, 0.884, tol_rel=0.002))
results.append(check("Looped-RSI test sample stdev (5 runs)", rsi_sd, 0.022, tol_rel=0.05))

hyper_mean = statistics.mean(hyper_runs)
hyper_sd = statistics.stdev(hyper_runs)
results.append(check("HyperAgent test mean (5 runs)", hyper_mean, 0.802, tol_rel=0.002))
results.append(check("HyperAgent test sample stdev (5 runs)", hyper_sd, 0.008, tol_rel=0.05))

# Rough two-sample separation (not a real significance test -- the paper runs none either;
# this is only to report an order of magnitude for the reading's own text, not a p-value claim)
pooled_se = ((rsi_sd ** 2 + hyper_sd ** 2) / 2) ** 0.5
gap_in_pooled_sd = (rsi_mean - hyper_mean) / pooled_se if pooled_se else float("inf")
print(f"[INFO] (rsi_mean - hyper_mean) / pooled_sd ~= {gap_in_pooled_sd:.2f} "
      f"-- reported descriptively only; the paper computes no significance test and neither "
      f"does this script (n=5 per arm, no independence/normality claim made).")

# --- Author-list overlap: this paper vs. Huxley-Godel Machine (Wang et al. 2026, cited in
# Related Work as the source of the "metaproductivity-performance mismatch" framing) ---
looped_rsi_authors = {
    "Firas Laakom", "Li Nanbo", "Piotr Piekos", "Yimeng Chen", "Yifan Xu",
    "Mateusz Ostaszewski", "Wenyi Wang", "Jurgen Schmidhuber",
}
hgm_authors = {
    "Wenyi Wang", "Piotr Piekos", "Li Nanbo", "Firas Laakom", "Yimeng Chen",
    "Mateusz Ostaszewski", "Mingchen Zhuge", "Jurgen Schmidhuber",
}
overlap = looped_rsi_authors & hgm_authors
only_looped = looped_rsi_authors - hgm_authors
only_hgm = hgm_authors - looped_rsi_authors
print(f"[INFO] Author overlap: {len(overlap)}/{len(looped_rsi_authors)} of this paper's authors "
      f"also appear on the Huxley-Godel Machine author list.")
print(f"[INFO] This-paper-only: {sorted(only_looped)}")
print(f"[INFO] HGM-only: {sorted(only_hgm)}")
results.append(check("Author overlap count (Looped-RSI vs HGM)", len(overlap), 7, tol_rel=0.0))

print()
print(f"Summary: {sum(results)}/{len(results)} checks passed.")
