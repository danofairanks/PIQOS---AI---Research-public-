"""Recompute Table 1 (generation deltas) and Table 3 (paired coding study)
from the numbers printed in arXiv:2611.18856v2, verbatim from the pdftotext
extraction. Standard library only.
"""

# Table 1 | Success rates on held-out TB2.1 across Gemini generations.
table1 = {
    "2.5 Flash": {"seed": 17.8, "fresh": 21.4, "crsi": 22.4},
    "3.5 Flash": {"seed": 70.2, "fresh": 73.3, "crsi": 76.8},
    "3.8 Flash": {"seed": 87.2, "fresh": 88.9, "crsi": 90.5},
    "4 Argon":   {"seed": 89.7, "fresh": 95.6, "crsi": 94.8},
}
print("Table 1 deltas (CRSI minus Fresh RSI):")
for gen, row in table1.items():
    delta = round(row["crsi"] - row["fresh"], 2)
    print(f"  {gen}: {delta:+.1f}")
print("  Paper's own text: '+3.5 on 3.5 Flash, +1.6 on 3.8 Flash, -0.8 on 4 Argon' (first generation excluded, same seed for both procedures)")
print()

# Table 3 | Paired coding continuations from ten independent Terminus-2 source runs.
table3 = [
    (18.18, 20.61, 22.42),
    (16.97, 17.58, 19.39),
    (17.58, 20.00, 20.61),
    (18.18, 18.18, 23.64),
    (17.58, 18.79, 20.61),
    (19.39, 20.00, 23.64),
    (18.79, 20.00, 21.82),
    (18.18, 20.00, 19.39),
    (19.39, 18.18, 23.03),
    (19.39, 20.00, 22.42),
]
starts = [r[0] for r in table3]
no_sim = [r[1] for r in table3]
sim = [r[2] for r in table3]
deltas = [round(s - n, 2) for n, s in zip(no_sim, sim)]

mean = lambda xs: sum(xs) / len(xs)

print("Table 3 recomputation:")
print(f"  Mean Start:  {mean(starts):.2f} (printed: 18.36)")
print(f"  Mean No SIM: {mean(no_sim):.2f} (printed: 19.33)")
print(f"  Mean SIM:    {mean(sim):.2f} (printed: 21.70)")
print(f"  Per-row deltas: {deltas}")
print(f"  Mean delta: {mean(deltas):.3f} (printed: +2.36; abstract: 'average of 2.36 points')")
wins = sum(1 for d in deltas if d > 0)
losses = sum(1 for d in deltas if d < 0)
print(f"  SIM wins {wins} of 10 pairs, loses {losses} (printed: '9 of 10 pairs... one pair favoring continuation without SIM by 0.61 points')")

# Paired t-test, standard library only (no scipy)
import math
n = len(deltas)
d_mean = mean(deltas)
d_sd = math.sqrt(sum((d - d_mean) ** 2 for d in deltas) / (n - 1))
se = d_sd / math.sqrt(n)
t_stat = d_mean / se
print(f"\n  Recomputed paired t-statistic: t({n-1}) = {t_stat:.2f} (printed: t(9) = 4.06)")
print(f"  Recomputed SD of deltas: {d_sd:.3f}, SE: {se:.3f}")
ci_lo, ci_hi = d_mean - 2.262 * se, d_mean + 2.262 * se  # t critical value for df=9, 95%
print(f"  Approx 95% CI (t_crit=2.262, df=9): [{ci_lo:.2f}, {ci_hi:.2f}] (printed: [1.05, 3.68])")
print()

# Table 4 | Coding target (TB4) held-out split: 33 tasks x 5 rollouts = 165.
# Eq. (4), Appendix B.3: pass@1 = (100/n) * (1/5) * sum(y_ir), so each rollout
# is worth 100/(n*5) points of the aggregate, fixed by n and the rollout count.
held_out_tasks = 33
rollouts_per_task = 5
held_out_rollouts = held_out_tasks * rollouts_per_task
points_per_rollout = 100 / held_out_rollouts
rollout_equivalent = mean(deltas) / points_per_rollout
print("Granularity check (Table 4 held-out split, applied to the Table 3 paired mean):")
print(f"  Held-out set: {held_out_tasks} tasks x {rollouts_per_task} rollouts = {held_out_rollouts} rollouts (Table 4: '33 / 165')")
print(f"  Points per rollout: 100 / {held_out_rollouts} = {points_per_rollout:.4f}")
print(f"  {mean(deltas):.2f} points / {points_per_rollout:.4f} per rollout = {rollout_equivalent:.2f} rollouts (~3.9 of 165)")
