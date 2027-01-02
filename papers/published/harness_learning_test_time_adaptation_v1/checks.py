"""Recompute the headline RL-vs-teacher comparison in arXiv:2609.35738v1 from
its own printed Table 9 rows and the Appendix B.1 sentence, and check whether
the reported gap depends on which of the paper's own four family-subsets is
used. Standard library only.
"""

mean = lambda xs: sum(xs) / len(xs)

# Table 9, page 21: mean / best-of-eight, columns Base, SFT, Single-step RL,
# Single-step RL (later), Teacher. Verbatim from the pdftotext -layout extraction.
table9_aggregate_rows = {
    "all 33":            {"RL": 0.52, "RL_b8": 0.72, "Teacher": 0.52, "Teacher_b8": 0.84},
    "28 families":       {"RL": 0.59, "RL_b8": 0.79, "Teacher": 0.57, "Teacher_b8": 0.86},
    "21 OOD families":   {"RL": 0.62, "RL_b8": 0.83, "Teacher": 0.56, "Teacher_b8": 0.85},
    "27 teacher families": {"RL": 0.60, "RL_b8": 0.81, "Teacher": 0.57, "Teacher_b8": 0.86},
}

print("Table 9's own four aggregate rows, RL mean minus Teacher mean:")
for name, row in table9_aggregate_rows.items():
    gap = round(row["RL"] - row["Teacher"], 3)
    print(f"  {name:22s}: RL {row['RL']:.2f} - Teacher {row['Teacher']:.2f} = {gap:+.2f}")
print()
print("Same rows, best-of-eight (oracle selection), RL minus Teacher:")
for name, row in table9_aggregate_rows.items():
    gap = round(row["RL_b8"] - row["Teacher_b8"], 3)
    print(f"  {name:22s}: RL {row['RL_b8']:.2f} - Teacher {row['Teacher_b8']:.2f} = {gap:+.2f}")
print("  (Paper's own text, Section 5.2: 'The teacher achieves higher scores under")
print("   oracle best-of-eight selection.' -- confirmed in all four rows above.)")
print()

# Appendix B.1's own sentence, covering the FULL unseen population the paper
# itself defines (26 families = every family excluded from both SFT and RL),
# with no further exclusion:
full_26 = {"Base": 0.282, "SFT": 0.415, "RL": 0.528, "Teacher": 0.501}
gap_26 = round(full_26["RL"] - full_26["Teacher"], 3)
print(f"Appendix B.1, full 26-family unseen population (no exclusions):")
print(f"  RL {full_26['RL']:.3f} - Teacher {full_26['Teacher']:.3f} = {gap_26:+.3f}")
print()

headline_gap = table9_aggregate_rows["21 OOD families"]["RL"] - table9_aggregate_rows["21 OOD families"]["Teacher"]
ratio = headline_gap / gap_26
print(f"Headline (21-family, abstract/Fig. 3) gap:  {headline_gap:+.3f}")
print(f"Full unseen-population (26-family) gap:     {gap_26:+.3f}")
print(f"Ratio (headline gap / full-population gap): {ratio:.2f}x")
print()

# The five families the main text excludes from the 21-family headline set,
# read directly from their own Table 9 rows (mean column only).
excluded_five = {
    "ab":            {"RL": 0.16, "Teacher": 0.21},
    "knight_swap":   {"RL": 0.08, "Teacher": 0.24},
    "letter_jumble": {"RL": 0.34, "Teacher": 0.48},
    "modulo_grid":   {"RL": 0.02, "Teacher": 0.14},
    "sokoban":       {"RL": 0.03, "Teacher": 0.17},
}
print("The five families excluded from the 21-family headline set (Table 9 rows):")
teacher_wins = 0
for fam, row in excluded_five.items():
    delta = round(row["Teacher"] - row["RL"], 2)
    if row["Teacher"] > row["RL"]:
        teacher_wins += 1
    print(f"  {fam:14s}: RL {row['RL']:.2f}, Teacher {row['Teacher']:.2f} (Teacher ahead by {delta:+.2f})")
print(f"\n  Teacher ahead of RL on {teacher_wins} of 5 excluded families (all 5).")
print()

# Cross-check: does excluding exactly these five, from the 26-family set,
# algebraically reproduce the Table 9 "21 OOD families" row? This needs each
# method's SUM over 26 families; the paper gives us the mean over 26 and the
# mean over the 21 that remain after exclusion, so we solve for what the 5
# excluded families' mean must have been and compare it to the directly
# printed values above, as an internal-consistency check.
n_26, n_21, n_5 = 26, 21, 5
for method, key in [("Single-step RL", "RL"), ("Teacher", "Teacher")]:
    mean_26 = full_26[key]
    mean_21 = table9_aggregate_rows["21 OOD families"][key]
    implied_mean_5 = (mean_26 * n_26 - mean_21 * n_21) / n_5
    direct_mean_5 = mean([row[key] for row in excluded_five.values()])
    print(f"{method}: mean over the 5 excluded families implied by (26-mean, 21-mean) "
          f"= {implied_mean_5:.3f}; directly averaging the 5 printed rows = {direct_mean_5:.3f}")
