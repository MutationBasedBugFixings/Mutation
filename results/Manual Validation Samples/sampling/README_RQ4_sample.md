# RQ4 — Reconstructed 92-bug sampling artifact

This directory reproduces the **released reconstructed 92-bug cohort**. It does not recover the original historical validation cohort or establish the previously reported 53/92 repair outcome. The separate 100-bug analysis in `RQ4/data/` is not part of this cohort.

## Sampling frame
The annotation-level population contains 809 unique non-Chart Defects4J bugs across 16 projects: 835 workbook records minus 26 Chart records (777 non-Chart records in the main block plus 32 additional Jsoup records). This is the pre-availability-filter population. The two subsequently unavailable bugs in the historical 807-bug run are not identified here.

## Reproduction
The supplied `population_809.csv` is the frozen sampling frame, including the reviewed primary operator stratum as recorded in that file. The reconstruction uses the first listed operator code in the Mutant ID field; unrecognized or absent target codes are assigned to Others. This is a reconstruction rule, not a recovered historical annotation rule.

The sample is allocated proportionally across projects and then proportionally across operator strata within each project, using largest remainders. Projects are traversed alphabetically. Within projects, the stratum order (including tie-breaking) is CI, MCR, MRV, LOR, VA, ROR, Others. The source CSV row order is retained inside each pool. A single NumPy `default_rng(20261126)` draws without replacement. The output is sorted lexicographically by project, operator stratum and bug ID to reproduce the original released CSV ordering.

From repository root:

```bash
python -m pip install -r "results/Manual Validation Samples/sampling/requirements.txt"

python "results/Manual Validation Samples/scripts/reconstruct_sample.py"
```

Tested with Python 3.13.5 and NumPy 2.3.5. The script does not overwrite the released `sample_92.csv`. It generates `sample_92_regenerated.csv` and `reproduction_audit.json`, and fails if any released record or allocation record differs. It uses the frozen population and does not require missing external assignment or mapping files. All 92 complete CSV records and all allocation records were reproduced successfully.

## Reproduced allocation

| Stratum | Population | Reconstructed sample |
|---|---:|---:|
| CI | 134 | 17 |
| MCR | 105 | 12 |
| MRV | 49 | 6 |
| LOR | 47 | 4 |
| VA | 35 | 2 |
| ROR | 21 | 2 |
| Others | 418 | 49 |
| Total | 809 | 92 |

These counts differ from the historical manuscript quotas (15, 14, 10, 10, 8, 7, 28). Do not present this reconstructed cohort as the historical sample or attach the historical 53/92 result or rho=0.78 to it. No dynamic validation was performed in this sampling reproduction. If the historical experiment cannot be recovered, a new validated cohort and corresponding results must be reported transparently.

## Files
- `population_809.csv`: frozen input sampling frame.
- `sample_92.csv`: unchanged released reconstructed sample.
- `sample_92_regenerated.csv`: independently regenerated sample.
- `reproduction_audit.json`: equality checks, input hashes and environment details.
- `RQ4_92_sample_and_audit.xlsx`: original workbook.
- `population_reconciliation.csv`, `project_population_audit.csv`, `operator_strata_audit.csv`, `project_operator_allocation.csv`: original allocation and population audits.
- `../scripts/reconstruct_sample.py`: matching sampling and verification script.
