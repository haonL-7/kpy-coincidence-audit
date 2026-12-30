# Appendix — exploratory reference-set analysis of porcine multi-acylation data

*Not part of the manuscript.* This folder is an appendix for the thesis: it applies the
reference-set logic of the Kpy study to a published porcine multi-acylation dataset.

## Source data

- iMetaOmics 2026; 3: e70151, DOI 10.1002/imo2.70151 — Supplementary Table S2
  ("The summary of all PTMs occurred in pigs"; sheet `S2`, identical in content to
  Figure 2B `ALL PTMs`), and Table S1/S3–S5.
- PRIDE PXD060645 (raw DIA files).
- The supplementary table is not redistributed here; download it from the article page
  (`imo270151-sup-0002-Table_S.xlsx`).

## Table S2, as used

- 199,038 rows (site x modification type), 163,077 unique site IDs (`Accession`), 22,364 proteins.
- Four acylations kept: Ac, Cr, La, Sc (ST/phosphorylation excluded). 135,510 rows, 99,549 sites.
- Eight condition columns: Ton/Lym x 0/1/4/7 d.
- `has value` is defined as a non-empty condition column. 78,225 acyl rows (57.7%) are empty
  in all eight columns; the analysis below uses the 57,285 rows / 40,229 sites with at least
  one reported value.

## Analysis

Leave-one-out design (union across conditions): query = modification X; eligible set = sites
with >=1 of the other three acylations; outcome = >=2 of the other three.  Report:
observation proportion among query sites (`obs`), proportion among all eligible sites (`base`),
pooled-baseline excess (obs - base), crude OR, Fisher exact p, and a protein-conditional
expectation E = sum_protein(n_query * n_outcome / n_eligible) together with the Mantel-Haenszel
OR (95% CI by protein-cluster bootstrap, 300 resamples, seed 20261230).

Also: per-condition counts; sites that are multi-modified only after merging conditions;
and three eligible-set definitions: E1 = >=1 of the other three (main); E2 = all acylated
sites; E3 = E1 restricted to sites whose quantified rows are non-null in all eight columns.

## Key results (union of the eight conditions)

```
acyl rows 135,510 -> with >=1 value 57,285 rows / 40,229 sites
multi-modified sites (>=2 acyl types)      12,816  (31.9%)
same-condition multi                        12,808
multi only after merging                         8  (0.06%)
```

| X | n_query | obs | base | OR | MH OR (95% CI) | pooled excess | protein excess | reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ac | 6,734 | 0.389 | 0.241 | 2.43 | 1.98 (1.81-2.15) | 14.75 pp | 6.92 pp | 53.1% |
| Cr | 11,587 | 0.310 | 0.213 | 3.58 | 2.55 (2.30-2.80) | 9.68 pp | 4.00 pp | 58.7% |
| La | 3,248 | 0.579 | 0.298 | 3.68 | 2.48 (2.13-2.85) | 28.12 pp | 11.24 pp | 60.0% |
| Sc | 8,303 | 0.418 | 0.219 | 3.76 | 2.22 (2.00-2.46) | 19.90 pp | 6.16 pp | 69.0% |

- Under the current eligible-set and protein-stratification definitions, all four MH ORs are
  above 1 and the observed proportion remains above the protein-conditional expectation.
  This is not a claim that protein composition has been excluded.
- Exchanging the pooled baseline for the protein-conditional expectation reduces the excess by
  53-69%.  Excess and OR use different references (excess: query vs all eligible, including
  query; OR: query vs non-query).
- Sensitivity: under E2 (all acylated sites as denominator) the OR falls to 1.12-2.10 and
  MH OR to 1.31-1.56; under E3 the results are close to E1 (MH OR 1.98-2.53).

## Limitations

- 78,225 acyl rows (57.7%) are empty in all eight condition columns; they are outside the analysis.
  The article does not say whether these are identified-but-not-quantified, filtered, or another scope.
- The meaning of the quantitative value columns is not documented in the article; only
  "the depth of the color indicates the quantitative value of modified sites" (Figure 2D).
- No animal-level columns are available (per-sample columns exist only in Table S3, four
  FMDV viral proteins); n = 3 animals cannot be used for inference.
- The 8 conditions are not independent replicates.

## Files

```
pig_preanalysis_report_zh.md   中文报告 v1（含三项核查与全部数字）
pig_preanalysis.py             analysis script (input: Table S2 .xlsx or exported TSV)
condition_counts.csv           per-condition acyl site counts
merge_only_sites.csv           the 8 sites that become multi-modified only after merging
results_main.csv               leave-one-out results (union)
results_sensitivity.csv        E1/E2/E3 eligible-set sensitivity
```

## Run

```
python pig_preanalysis.py --input imo270151-sup-0002-Table_S.xlsx --outdir .
# or, if the S2 sheet has been exported as TSV:
python pig_preanalysis.py --input S2.tsv --outdir .
```