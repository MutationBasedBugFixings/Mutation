# RQ4: Reproducible 100-bug operator-stratified sample

This is a **new sampling analysis**, not a reconstruction of the historical 92-bug study. It is suitable for publishing as a transparent sampling/evidence artifact; it does not establish a repair success rate or resolve the original Table 9 outcome claim.

## Sampling
The sampling frame contains 542 non-Chart Java bugs with strict operator mappings and matching project/bug identities in the archived MAJOR summary inventory. It is derived from the 726 matching identities in the previous reconciliation; 184 non-strict/unmapped identities are excluded. The archive contains multiple experimental versions, so a matching summary establishes record availability, not execution success or membership in the final historical 807-bug run. Inference is limited to this restricted frame, which may exhibit availability/selection bias.

Assign one mutually exclusive stratum using the first matching family in the predetermined order CI, MCR, MRV, LOR, VA, ROR; assign remaining mapped bugs to Others. Preserve the full family set in the CSV. This priority rule is a new design decision, not a recovered historical rule. Allocate 100 slots proportionally by largest remainder (alphabetical tie-break). Within each stratum, sort by project and numeric bug ID, then sample without replacement with Python random.Random(20260322), traversing strata alphabetically. No patch outcomes are used in sampling. All 100 sample IDs are unique, cover 16 projects, and have archived mutation-summary records.

## Files and reproduction
- `data/sampling_frame.csv`: minimal frame needed to reproduce sampling, not the entire Defects4J dataset.
- `data/stratified_sample_100.csv`: selected bugs and operator strata; outcome fields remain unverified.
- `scripts/stratified_sampling.py`: deterministic sample generation.
- `scripts/extract_evidence.py`: extract sampled records from the two original user-provided archives.
- `evidence/archived_records.csv`: 1,021 source-linked rows, including mutation summaries, candidate summaries and archived APR claims; identical rows at the same source path and row position across archives are retained only once. Different paths and run values are retained separately, not summed.
- `results/sample_evidence_status.csv`: per-bug evidence availability, not a repair outcome table.
- `results/sample_summary.csv`: stratum-level evidence availability.

Run from this directory with Python 3 (standard library only):

```sh
python scripts/stratified_sampling.py data/sampling_frame.csv --output data/stratified_sample_100.csv --seed 20260322
python scripts/extract_evidence.py /path/to/RQ4_Final_Evidence.zip /path/to/RQ4_actual_results.zip
```
The second command requires the original archives; the extracted rows are included so evidence can be inspected without them. Source archive names, entry paths, row numbers and SHA-256 hashes of original CSV contents are retained. Original archives are not bundled.

## Plausible patches versus mutation survival
A plausible repair is a mutation-generated patch applied to the buggy revision that passes the originally failing tests and the full regression suite. If only regression tests were evaluated, report regression-test passing instead, unless the regression suite includes the triggering tests. A surviving mutant (LIVE) alone is insufficient. Semantic correctness is a separate criterion and is not claimed here.

For the 100 sampled bugs, 12 have archived APR count rows and 8 have archived patch-evaluation rows (20 distinct bugs total). Six Time bugs have archived PASS records, but the mutation-generated origin of the `.diff` files and exact suite coverage are not established. Two JxPath bugs have patch-application failures, which do not establish that all candidate patches failed. Thus no per-bug plausible repair success/failure can be established independently for the complete sample. Unknown is not zero. No experiment was run and no outcome was imputed.

Do not reuse the historical 53/92 count, describe this sample as historical, or claim that this artifact reproduces the final 807-bug run. Any repair effectiveness table requires actual bug-level outcomes with provenance and a consistent validation protocol.
