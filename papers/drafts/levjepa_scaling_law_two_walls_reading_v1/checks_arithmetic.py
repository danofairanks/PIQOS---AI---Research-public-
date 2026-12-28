"""Arithmetic checks on printed numbers in arXiv:2612.06223v2 ("LeVJEPA scaling laws").
Standard library only. Every input number here is copied from the paper's own text
(quoted in the reading with [1]); this script only recomputes ratios/sums from them.
"""

def check(label, computed, printed, tol_rel=0.02):
    diff = abs(computed - printed) / abs(printed)
    status = "PASS" if diff <= tol_rel else "FAIL"
    print(f"[{status}] {label}: computed={computed:.4f} printed={printed} rel_diff={diff:.4%}")
    return status == "PASS"

results = []

# Table 5 (fresh-data law exponents): rho = alpha / beta, as the paper states in prose
# ("giving a ~ 0.457 and rho ~ 1.19" from alpha~0.339, beta~0.285; "rho = alpha/beta ~ 0.838" etc.)
rows = {
    "LeVJEPA fresh-data law": (0.251, 0.514, 0.489),
    "Chimera [Ge et al. 2026]": (0.330, 0.394, 0.838),
    "Chinchilla [Hoffmann et al. 2022]": (0.339, 0.285, 1.190),
}
for name, (alpha, beta, rho_printed) in rows.items():
    rho_computed = alpha / beta
    results.append(check(f"rho=alpha/beta for {name}", rho_computed, rho_printed))

# Revisit/fresh consistency: the paper states "~27% of the clip draws are repeated visits"
# (Results) and, independently, "~73% of the clip draws still visit fresh segments" (Limitations).
repeated_pct = 27
fresh_pct = 73
results.append(check("repeated% + fresh% == 100", repeated_pct + fresh_pct, 100, tol_rel=0.0001))

# "grows nearly as the square root of the model size" -- is printed rho=0.489 "nearly" 0.5?
rho_fresh = 0.489
results.append(check("LeVJEPA fresh-data rho vs exact sqrt (0.5)", rho_fresh, 0.5, tol_rel=0.03))

# Derived (not printed in the paper as a single number): how much faster does Chinchilla's
# compute-optimal data size grow relative to model size, versus LeVJEPA's fresh-data law?
chinchilla_rho = 1.190
levjepa_rho = 0.489
ratio = chinchilla_rho / levjepa_rho
print(f"[DERIVED] Chinchilla rho / LeVJEPA fresh-data rho = {ratio:.3f}x "
      f"(Chinchilla's compute-optimal data size grows ~{ratio:.1f}x faster, "
      f"relative to model size, than LeVJEPA's fresh-data law)")

print()
print(f"{sum(results)}/{len(results)} printed-number checks pass within tolerance.")
