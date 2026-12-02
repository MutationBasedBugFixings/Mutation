# GitHub update

Merge the included `Manual Validation Samples/sampling/` directory into the existing repository and replace `RQ4/scripts/reconstruct_sample.py` with the included version. No changes to the separate 100-bug sampling files are needed.

Add the following paragraph to the top of the existing `Manual Validation Samples/README.md` to distinguish the two artifacts:

> **Reconstructed 92-bug cohort:** See [sampling/README_Manual Validation Samples.md](sampling/README_Manual Validation Samples.md) for the frozen population, deterministic seed-based sampling and exact reproduction check. This cohort is distinct from the new 100-bug sampling analysis below. Neither artifact independently verifies the historical 53/92 repair outcome.

After uploading, run from repository root:

```bash
python -m pip install -r Manual Validation Samples/sampling/requirements.txt
python Manual Validation Samples/scripts/reconstruct_sample.py
```

The expected result is `PASS: all 92 released records and all allocation records reproduced.`
