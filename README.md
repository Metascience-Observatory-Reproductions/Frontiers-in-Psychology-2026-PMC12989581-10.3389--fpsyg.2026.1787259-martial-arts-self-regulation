# Reproducing data in "Martial arts training as a psychological self-regulation intervention: an experimental study on emotional control, attention, and stress resilience" with a random number generator

**Summary**

- All **792 cells** of the supplementary workbook `Table_1.xlsx` (3 sheets × 22 participants × 12 columns, two decimals) are reproduced by one NumPy program: `np.random.seed(42)`, then `np.random.normal` draws in the workbook's column order.
- Each "Pre" column is `np.random.normal(mean, sd, 66)` split into the three groups (for example ERQ: mean 3.8, SD 0.5; Attention RT: 420, 35). Each "Post" column is the unrounded Pre value plus a fixed group shift (for example −60, −30, −5 ms) plus a small noise draw (SD 0.4, 0.4, 0.3) from the next 66 stream values.
- The paper presents the workbook's columns as outcomes measured in a randomized trial of 66 participants; it does not say they were generated.
- The paper's Tables 7–8 (mean changes and all six F statistics) equal the values recomputed from the workbook; its Table 6 (baseline) does not.

## Paper

Cheng Zheng, Jiabing Zhou, Canzhong Ji. "Martial arts training as a psychological self-regulation intervention: an experimental study on emotional control, attention, and stress resilience." *Frontiers in Psychology* 2026; 17: 1787259 (published 2 March 2026). [doi:10.3389/fpsyg.2026.1787259](https://doi.org/10.3389/fpsyg.2026.1787259) · [Europe PMC](https://europepmc.org/article/PMC/PMC12989581).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The supplementary file `Table_1.xlsx` has one sheet per group (MA-SRT, CPEG, CG) with 22 rows each and the columns `ERQ`, `Attention_RT`, `PSS`, `CDRISC`, `EDA`, `Stroop_Interference`, each as `_Pre` and `_Post`. `table_1.csv` is a transcription of all 66 rows (with the sheet row number). The article's supplementary-material section only says "The Supplementary material for this article can be found online at:" a link; the workbook has no caption.

What the paper says about the outcomes (Methods): "Sixty-six healthy young adults (18–25 years) were randomly assigned to a martial arts self-regulation training group (MA-SRT), a conventional physical exercise group (CPEG), or a passive control group (n = 22 per group)." and "Outcomes were measured pre- and post-intervention." Under Outcome measures: "All outcome variables were assessed 1 week before (pre-test) and 1 week after (post-test) the intervention period by trained assessors blinded to group allocation." EDA was recorded "using the Empatica E4 wearable sensor". Data availability: "The data supporting the findings of this study are available from the corresponding author upon reasonable request." Statistical analysis: "Data were analyzed using SPSS (version 23)."

The only generated item the paper mentions is group allocation: "participants were randomly assigned to one of the three study groups using a computer-generated randomization sequence" (Study design). It does not say that outcome values were simulated, generated or illustrative.

## Finding

```python
import numpy as np
np.random.seed(42)
OUTCOMES = [  # (Pre mean, sd), Post shift for MA-SRT / CPEG / CG
    ((3.8, 0.5),  (0.9, 0.4, 0.1)),      # ERQ
    ((420, 35),   (-60, -30, -5)),       # Attention_RT
    ((21, 4),     (-6, -3, -0.5)),       # PSS
    ((65, 6),     (10, 4, 1)),           # CDRISC
    ((4.8, 0.7),  (-1.2, -0.6, -0.1)),   # EDA
    ((120, 20),   (-35, -15, -3)),       # Stroop_Interference
]
for (mean, sd), shift in OUTCOMES:
    pre = np.random.normal(mean, sd, 66)            # rows 1-22 MA-SRT, 23-44 CPEG, 45-66 CG
    z = np.random.normal(0, 1, 66)
    post = pre + np.repeat(shift, 22) + np.repeat((0.4, 0.4, 0.3), 22) * z
    # published value = round(value, 2)
```

- **One stream, in column order.** Stream positions 0–131 are ERQ (Pre 0–65, then the Post noise 66–131), 132–263 Attention_RT, and so on to 660–791 for Stroop_Interference. Within a Pre block the order is MA-SRT, CPEG, CG (for example ERQ_Pre: MA-SRT 0–21, CPEG 22–43, CG 44–65).
- **Round parameters.** Means and SDs (3.8/0.5, 420/35, 21/4, 65/6, 4.8/0.7, 120/20), Post shifts and noise SDs are all round numbers. The noise SD is the same for every outcome (0.4, 0.4, 0.3 by group), whatever its units.
- **Derived Post columns use unrounded Pre values.** Rebuilding Post from the rounded Pre values differs from the published Post in 101 of 396 cells (`checks.py`, check 7); the unrounded version differs in none.
- **Not found by the screen.** The automated screen flagged only 389 of the 396 Pre cells and none of the Post cells; the Post columns, and the remaining seven Pre cells (the screen's MA-SRT PSS and CDRISC blocks were partial), were found here by following the stream.
- The paper does not say the values were simulated.

Run `python replay.py`; it prints (and exits 0):

```
Pre: 396 of 396 cells reproduced
Post: 396 of 396 cells reproduced
792 of 792 cells reproduced at the printed precision (2 decimals), from np.random.seed(42).
```

## Published vs generated values

First two and last rows of each group, four columns; all 36 columns for every row are in `compare.csv` (published, generated exactly, difference).

<table>
<tr><th rowspan="2">Group</th><th rowspan="2">Sheet row</th><th colspan="2">ERQ_Pre</th><th colspan="2">ERQ_Post</th><th colspan="2">Attention_RT_Pre</th><th colspan="2">Attention_RT_Post</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>MA-SRT</td><td>3</td><td>4.05</td><td>4.05</td><td>4.92</td><td>4.92</td><td>382.82</td><td>382.82</td><td>322.84</td><td>322.84</td></tr>
<tr><td>MA-SRT</td><td>4</td><td>3.73</td><td>3.73</td><td>5.03</td><td>5.03</td><td>436.58</td><td>436.58</td><td>376.12</td><td>376.12</td></tr>
<tr><td colspan="10">…</td></tr>
<tr><td>MA-SRT</td><td>24</td><td>3.69</td><td>3.69</td><td>4.72</td><td>4.72</td><td>428.13</td><td>428.13</td><td>368.16</td><td>368.16</td></tr>
<tr><td>CPEG</td><td>3</td><td>3.83</td><td>3.83</td><td>4.02</td><td>4.02</td><td>430.26</td><td>430.26</td><td>401.18</td><td>401.18</td></tr>
<tr><td>CPEG</td><td>4</td><td>3.09</td><td>3.09</td><td>3.69</td><td>3.69</td><td>395</td><td>395.00</td><td>364.25</td><td>364.25</td></tr>
<tr><td colspan="10">…</td></tr>
<tr><td>CPEG</td><td>24</td><td>3.65</td><td>3.65</td><td>4.02</td><td>4.02</td><td>448.95</td><td>448.95</td><td>418.91</td><td>418.91</td></tr>
<tr><td>CG</td><td>5</td><td>3.06</td><td>3.06</td><td>2.59</td><td>2.59</td><td>420.46</td><td>420.46</td><td>415.61</td><td>415.61</td></tr>
<tr><td>CG</td><td>6</td><td>3.44</td><td>3.44</td><td>3.53</td><td>3.53</td><td>470.87</td><td>470.87</td><td>466.13</td><td>466.13</td></tr>
<tr><td colspan="10">…</td></tr>
<tr><td>CG</td><td>26</td><td>4.48</td><td>4.48</td><td>4.6</td><td>4.60</td><td>425.38</td><td>425.38</td><td>420.07</td><td>420.07</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Tables 7–8 equal the workbook.** The mean changes (post − pre) of all 18 group-by-outcome cells equal the printed values (for example Attention RT −59.87, −30.03, −5.02), and the one-way ANOVA F on the change scores equals the printed F to two decimals in 6 of 6 cases (30.70, 93565.52, 1871.56, 3061.71, 35.50, 39843.55).
2. **Table 6 does not equal the workbook.** None of the 18 printed baseline group means equals the workbook's mean (for example Attention RT 421.6 / 418.9 / 419.8 printed vs 416.95 / 426.83 / 421.33 in the workbook; ERQ F 0.08 vs 0.30 recomputed). The printed means are close to the generating parameters (3.8, 420, 21, 65, 4.8, 120).
3. **Partial eta squared.** The reported η²p is consistent with the reported F (df 2, 63) for ERQ (0.49) and EDA (0.53) only; for the other four the reported F implies 0.98–1.00 against reported 0.75, 0.63, 0.69, 0.71.
4. **Tables 9–10.** The centre of every one of the 18 confidence intervals equals the workbook's difference in mean change (within 2%), but for the four non-ERQ/EDA outcomes the printed intervals are far wider than the workbook gives (Attention RT, MA-SRT vs CPEG: width 17.74 printed vs 0.51 recomputed).
5. **Very small change-score spread.** Within a group the SD of the change is 0.24–0.49 for every outcome, including Attention RT (Pre SD about 32 ms) and Stroop interference (Pre SD 16–23 ms); Pre–Post correlations are 0.99–1.00 for Attention RT, PSS, CD-RISC and Stroop.

## Not explained

- How these values came to be the workbook's contents: the repository shows a numerical match only. The paper's Table 6 does not equal the workbook; the Methods and Results do not say which data Tables 7–10 were computed from beyond those matching numbers.
- The Table 6 means and SDs, the η²p values for four outcomes and the interval widths in Tables 9–10 were not reproduced from the workbook; they were not tested against a generator.
- Cohen's d in Tables 9–10 was not recomputed (no formula is stated).
- Table 1 (demographics) has no per-participant counterpart, so it was not tested.

## Open checks

- The workbook is the only per-participant file; whether other versions of it exist (preprint, thesis, journal-hosted copy) was not searched.
- Whether the authors used an SPSS or other random generator for the allocation sequence ("computer-generated randomization sequence") is not stated; no link to the outcome values was tested.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_1.xlsx [CG], column 'ERQ_Pre' | `np.random.seed(42)`, then `np.random.normal(3.8, 0.5, 66)` | — | 44–65 | 22 of 22 |
| F1B2 | Table_1.xlsx [CG], column 'Attention_RT_Pre' | `np.random.seed(42)`, then `np.random.normal(420, 35, 198)` | — | 176–197 | 22 of 22 |
| F1B3 | Table_1.xlsx [CG], column 'PSS_Pre' | `np.random.seed(42)`, then `np.random.normal(21, 4, 330)` | — | 308–329 | 22 of 22 |
| F1B4 | Table_1.xlsx [CG], column 'CDRISC_Pre' | `np.random.seed(42)`, then `np.random.normal(65, 6, 462)` | — | 440–461 | 22 of 22 |
| F1B5 | Table_1.xlsx [CG], column 'EDA_Pre' | `np.random.seed(42)`, then `np.random.normal(4.8, 0.7, 594)` | — | 572–593 | 22 of 22 |
| F1B6 | Table_1.xlsx [CG], column 'Stroop_Interference_Pre' | `np.random.seed(42)`, then `np.random.normal(120, 20, 726)` | — | 704–725 | 22 of 22 |
| F2B1 | Table_1.xlsx [CPEG], column 'ERQ_Pre' | `np.random.seed(42)`, then `np.random.normal(3.8, 0.5, 44)` | — | 22–43 | 22 of 22 |
| F2B2 | Table_1.xlsx [CPEG], column 'Attention_RT_Pre' | `np.random.seed(42)`, then `np.random.normal(420, 35, 176)` | — | 154–175 | 22 of 22 |
| F2B3 | Table_1.xlsx [CPEG], column 'PSS_Pre' | `np.random.seed(42)`, then `np.random.normal(21, 4, 308)` | — | 286–307 | 22 of 22 |
| F2B4 | Table_1.xlsx [CPEG], column 'CDRISC_Pre' | `np.random.seed(42)`, then `np.random.normal(65, 6, 440)` | — | 418–439 | 22 of 22 |
| F2B5 | Table_1.xlsx [CPEG], column 'EDA_Pre' | `np.random.seed(42)`, then `np.random.normal(4.8, 0.7, 572)` | — | 550–571 | 22 of 22 |
| F2B6 | Table_1.xlsx [CPEG], column 'Stroop_Interference_Pre' | `np.random.seed(42)`, then `np.random.normal(120, 20, 704)` | — | 682–703 | 22 of 22 |
| F3B1 | Table_1.xlsx [MA-SRT], column 'ERQ_Pre' | `np.random.seed(42)`, then `np.random.normal(3.8, 0.5, 22)` | — | 0–21 | 22 of 22 |
| F3B2 | Table_1.xlsx [MA-SRT], column 'Attention_RT_Pre' | `np.random.seed(42)`, then `np.random.normal(420, 35, 154)` | — | 132–153 | 22 of 22 |
| F3B3 | Table_1.xlsx [MA-SRT], column 'EDA_Pre' | `np.random.seed(42)`, then `np.random.normal(4.8, 0.7, 550)` | — | 528–549 | 22 of 22 |
| F3B4 | Table_1.xlsx [MA-SRT], column 'Stroop_Interference_Pre' | `np.random.seed(42)`, then `np.random.normal(120, 20, 682)` | — | 660–681 | 22 of 22 |
| F3B5 | Table_1.xlsx [MA-SRT], column 'PSS_Pre' | `np.random.seed(42)`, then `np.random.normal(21, 4, 285)` | — | 264–284 | 21 of 21 |
| F3B6 | Table_1.xlsx [MA-SRT], column 'CDRISC_Pre' | `np.random.seed(42)`, then `np.random.normal(65, 6, 412)` | — | 396–411 | 16 of 16 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `replay.py` | regenerates all 792 cells with NumPy only, writes `compare.csv`, exits non-zero on any mismatch |
| `table_1.csv` | transcription of `Table_1.xlsx` (all three sheets, paper's column names, plus sheet row) |
| `compare.csv` | published, generated (exact) and difference for every cell |
| `checks.py` | recomputes the paper's Tables 6–10 from the workbook and tests the rounding choice |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the downloaded workbook (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was received for this work and/or its publication. This study was supported by Nanjing Normal University’s “Research on the Compilation and Study of Martial Arts Archives during the Republic of China,” grant number 22BTY085. The funder was not involved in the analysis and interpretation of data; writing manuscript; nor in the decision to submit the manuscript for publication."
