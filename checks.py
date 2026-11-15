"""Consistency checks between Table_1.xlsx (table_1.csv) and the paper's own Tables 6-10.
No generator is needed except in check 7 (needs replay's recipe, imported by re-running numpy).

1. Table 6 (baseline means, SDs, F, p) vs the workbook's Pre columns.
2. Tables 7-8: mean change (post - pre) and F vs the workbook (F = one-way ANOVA on change scores).
3. Reported partial eta squared vs the value implied by the reported F with df = (2, 63).
4. Tables 9-10: confidence-interval centres and widths vs the workbook's change-score differences.
5. How tight the change scores are: SD of (post - pre) within a group vs SD of the Pre column.
6. Pre-Post correlation within each group.
7. Post values rebuilt from the *rounded* Pre values instead of the unrounded draws.

Run:  python checks.py      (numpy and scipy)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))
GROUPS = ["MA-SRT", "CPEG", "CG"]
STEMS = [("ERQ", "Emotion regulation (ERQ)"), ("Attention_RT", "Attention RT (ms)"),
         ("PSS", "Perceived stress (PSS)"), ("CDRISC", "Psychological resilience (CD-RISC)"),
         ("EDA", "Electrodermal activity (uS)"), ("Stroop_Interference", "Stroop interference (ms)")]


def col(group, name):
    return np.array([float(r[name]) for r in rows if r["Group"] == group])


pre = {s: [col(g, s + "_Pre") for g in GROUPS] for s, _ in STEMS}
post = {s: [col(g, s + "_Post") for g in GROUPS] for s, _ in STEMS}
chg = {s: [post[s][i] - pre[s][i] for i in range(3)] for s, _ in STEMS}

# values as printed in the paper (Tables 6-10)
T6 = {  # (mean, sd) MA-SRT, CPEG, Control; F; p
    "ERQ": ([(3.81, .49), (3.79, .52), (3.77, .51)], 0.08, 0.92),
    "Attention_RT": ([(421.6, 34.8), (418.9, 36.1), (419.8, 35.4)], 0.06, 0.94),
    "PSS": ([(21.3, 4.1), (21.0, 3.9), (21.1, 4.0)], 0.04, 0.96),
    "CDRISC": ([(64.8, 6.2), (65.1, 6.4), (64.9, 6.1)], 0.02, 0.98),
    "EDA": ([(4.82, .71), (4.79, .69), (4.81, .72)], 0.01, 0.99),
    "Stroop_Interference": ([(121.4, 19.6), (119.8, 20.4), (120.7, 19.9)], 0.05, 0.95),
}
T78 = {  # delta MA-SRT, CPEG, Control; F; eta2p
    "ERQ": ((0.92, 0.36, 0.11), 30.70, 0.49),
    "Attention_RT": ((-59.87, -30.03, -5.02), 93565.52, 0.75),
    "PSS": ((-6.09, -2.93, -0.47), 1871.56, 0.63),
    "CDRISC": ((10.01, 3.98, 0.89), 3061.71, 0.69),
    "EDA": ((-1.13, -0.54, -0.12), 35.50, 0.53),
    "Stroop_Interference": ((-35.04, -14.94, -2.97), 39843.55, 0.71),
}
T910 = {  # CI (MA vs CPEG, MA vs control, CPEG vs control)
    "ERQ": [(0.31, 0.81), (0.54, 1.08), (0.02, 0.48)],
    "Attention_RT": [(-38.71, -20.97), (-64.29, -45.41), (-33.79, -16.23)],
    "PSS": [(-4.44, -1.88), (-7.02, -4.22), (-3.69, -1.23)],
    "CDRISC": [(3.95, 8.11), (6.90, 11.34), (1.07, 5.11)],
    "EDA": [(-0.88, -0.30), (-1.32, -0.70), (-0.69, -0.15)],
    "Stroop_Interference": [(-27.52, -12.68), (-40.05, -24.09), (-19.25, -4.69)],
}

print("1. Table 6 (baseline) vs the workbook's Pre columns: mean +- SD per group (paper | workbook); F, p")
for s, label in STEMS:
    cells, F, p = T6[s]
    f, pv = stats.f_oneway(*pre[s])
    txt = "  ".join(f"{m:g}+-{sd:g} | {x.mean():.2f}+-{x.std(ddof=1):.2f}" for (m, sd), x in zip(cells, pre[s]))
    print(f"   {label:<36} {txt}   F {F} | {f:.2f}   p {p} | {pv:.2f}")
n_in = sum(abs(x.mean() - m) <= 0.005 + 1e-9 for s, _ in STEMS for (m, _), x in zip(T6[s][0], pre[s]))
print(f"   workbook group means equal to the printed Table 6 mean: {n_in} of 18")

print("\n2. Tables 7-8: mean change and F (workbook vs paper)")
n_d = n_f = 0
for s, label in STEMS:
    d, F, e = T78[s]
    f = stats.f_oneway(*chg[s])[0]
    means = [x.mean() for x in chg[s]]
    ok_d = all(abs(m - p) < 0.0050001 for m, p in zip(means, d))
    n_d += sum(abs(m - p) < 0.0050001 for m, p in zip(means, d))
    n_f += abs(f - F) < 0.005
    print(f"   {label:<36} delta {[round(float(m), 2) for m in means]} vs {list(d)}  match={ok_d}   F {f:.2f} vs {F}")
print(f"   mean changes equal to the printed value: {n_d} of 18; F equal to the printed F (2 decimals): {n_f} of 6")

print("\n3. Partial eta squared: reported vs implied by the reported F, df (2, 63) [eta = 2F/(2F+63)]")
n_e = 0
for s, label in STEMS:
    d, F, e = T78[s]
    impl = 2 * F / (2 * F + 63)
    allv = np.concatenate(chg[s])
    ss_b = sum(len(x) * (x.mean() - allv.mean()) ** 2 for x in chg[s])
    one_way = ss_b / ((allv - allv.mean()) ** 2).sum()
    ok = abs(impl - e) < 0.005
    n_e += ok
    print(f"   {label:<36} reported {e:.2f}  implied by F {impl:.3f}  one-way eta^2 on change scores {one_way:.3f}  consistent={ok}")
print(f"   reported eta^2p consistent with the reported F: {n_e} of 6")

print("\n4. Tables 9-10: CI centre vs workbook difference in mean change; CI width vs pooled-SE CI (unadjusted, df 63)")
pairs = [(0, 1), (0, 2), (1, 2)]
n_c = 0
for s, label in STEMS:
    mse = sum(((x - x.mean()) ** 2).sum() for x in chg[s]) / 63
    for (i, j), (lo, hi) in zip(pairs, T910[s]):
        diff = chg[s][i].mean() - chg[s][j].mean()
        half = stats.t.ppf(0.975, 63) * np.sqrt(mse * 2 / 22)
        centre_ok = abs((lo + hi) / 2 - diff) < 0.02 * max(1, abs(diff))
        n_c += centre_ok
        print(f"   {label:<28} {GROUPS[i]:>6} vs {GROUPS[j]:<6} paper [{lo:g}, {hi:g}] width {hi - lo:.2f} | "
              f"workbook diff {diff:.2f}, 95% CI width {2 * half:.2f}")
print(f"   CI centres within 2% of the workbook difference: {n_c} of 18")

print("\n5. Spread of the change scores (post - pre): SD within group vs SD of the Pre column")
for s, label in STEMS:
    print(f"   {label:<36} SD(change) {[round(float(x.std(ddof=1)), 2) for x in chg[s]]}   SD(Pre) {[round(float(x.std(ddof=1)), 2) for x in pre[s]]}")

print("\n6. Within-group Pre-Post correlation (Pearson r)")
for s, label in STEMS:
    print(f"   {label:<36} {[round(float(np.corrcoef(pre[s][i], post[s][i])[0, 1]), 3) for i in range(3)]}")

print("\n7. Post rebuilt as rounded Pre + shift + noise (instead of the unrounded Pre draw)")
SHIFT = {"ERQ": (0.9, 0.4, 0.1), "Attention_RT": (-60, -30, -5), "PSS": (-6, -3, -0.5), "CDRISC": (10, 4, 1),
         "EDA": (-1.2, -0.6, -0.1), "Stroop_Interference": (-35, -15, -3)}
MS = {"ERQ": (3.8, .5), "Attention_RT": (420, 35), "PSS": (21, 4), "CDRISC": (65, 6), "EDA": (4.8, .7),
      "Stroop_Interference": (120, 20)}
np.random.seed(42)
tot = fail = 0
for s, _ in STEMS:
    m, sd = MS[s]
    z0 = np.random.normal(0, 1, 66)
    z1 = np.random.normal(0, 1, 66)
    raw = m + sd * z0
    pub_pre = np.concatenate(pre[s])
    pub_post = np.concatenate(post[s])
    sh = np.repeat(SHIFT[s], 22)
    nsd = np.repeat((0.4, 0.4, 0.3), 22)
    alt = np.round(pub_pre + sh + nsd * z1, 2)
    exact = np.round(raw + sh + nsd * z1, 2)
    tot += 66
    fail += int((alt != pub_post).sum())
    assert (exact == pub_post).all()
print(f"   rounded-Pre version differs from the published Post in {fail} of {tot} cells; unrounded-Pre version in 0")
