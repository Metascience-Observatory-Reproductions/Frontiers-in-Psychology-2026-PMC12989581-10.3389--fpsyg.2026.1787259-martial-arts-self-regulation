"""Regenerate Table_1.xlsx (supplementary file) of "Martial arts training as a psychological
self-regulation intervention" (Front. Psychol. 2026, doi:10.3389/fpsyg.2026.1787259) from
np.random.seed(42).

The workbook has three sheets (MA-SRT, CPEG, CG), 22 participants each, and 12 columns: six
outcomes measured Pre and Post. This script regenerates all 66 x 12 = 792 cells:

  for each outcome, in the column order of the workbook:
      pre  = np.random.normal(mean, sd, 66)            # 66 = 3 groups x 22, split MA-SRT, CPEG, CG
      noise = np.random.normal(0, 1, 66)
      post = pre (unrounded) + shift[group] + noise_sd[group] * noise
  every value rounded to 2 decimals.

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails to reproduce)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

GROUPS = ["MA-SRT", "CPEG", "CG"]            # stream order: first 22 draws, next 22, last 22
N = 22
# outcome: (workbook column stem, (mean, sd) of the Pre draw, post shift per group)
OUTCOMES = [
    ("ERQ",                     (3.8, 0.5),   (0.9, 0.4, 0.1)),
    ("Attention_RT",            (420, 35),    (-60, -30, -5)),
    ("PSS",                     (21, 4),      (-6, -3, -0.5)),
    ("CDRISC",                  (65, 6),      (10, 4, 1)),
    ("EDA",                     (4.8, 0.7),   (-1.2, -0.6, -0.1)),
    ("Stroop_Interference",     (120, 20),    (-35, -15, -3)),
]
NOISE_SD = (0.4, 0.4, 0.3)                   # SD of the Post noise per group

# --- the generating recipe -----------------------------------------------------------------
np.random.seed(42)
gen = {}                                      # column -> 66 exact (unrounded) values
for stem, (mean, sd), shift in OUTCOMES:
    pre = np.random.normal(mean, sd, 3 * N)                          # draws k*132 .. k*132+65
    noise = np.random.normal(0, 1, 3 * N)                            # the next 66 draws
    shifts = np.repeat(shift, N)
    noise_sd = np.repeat(NOISE_SD, N)
    gen[stem + "_Pre"] = pre
    gen[stem + "_Post"] = pre + shifts + noise_sd * noise

# --- compare with the published workbook ---------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))
assert len(rows) == 3 * N
columns = [c for stem, _, _ in OUTCOMES for c in (stem + "_Pre", stem + "_Post")]

out, ok_n, n_cells, bad = [], 0, 0, []
tally = {"Pre": [0, 0], "Post": [0, 0]}
for i, r in enumerate(rows):
    assert r["Group"] == GROUPS[i // N]
    rec = {"Group": r["Group"], "Sheet_Row": r["Sheet_Row"]}
    for c in columns:
        g = float(gen[c][i])
        pub = float(r[c])
        ok = round(g, 2) == pub
        d = pub - g
        rec[c + "_published"] = r[c]
        rec[c + "_generated"] = repr(g)
        rec[c + "_diff"] = "0" if d == 0 else f"{d:.2e}"
        kind = c.rsplit("_", 1)[1]
        tally[kind][0] += ok
        tally[kind][1] += 1
        if not ok:
            bad.append((r["Group"], r["Sheet_Row"], c, r[c], g))
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for kind, (k, n) in tally.items():
    print(f"{kind}: {k} of {n} cells reproduced")
for b in bad[:20]:
    print("MISMATCH", b)
k = sum(v[0] for v in tally.values())
n = sum(v[1] for v in tally.values())
print(f"{k} of {n} cells reproduced at the printed precision (2 decimals), from np.random.seed(42).")
sys.exit(0 if k == n else 1)
