# GitHub update

Merge the included `RQ4/sampling/` directory into the existing repository and replace `RQ4/scripts/reconstruct_sample.py` with the included version. No changes to the separate 100-bug sampling files are needed.

Add the following paragraph to the top of the existing `RQ4/README.md` to distinguish the two artifacts:

> **Reconstructed 92-bug cohort:** See [sampling/README_RQ4_sample.md](sampling/README_RQ4_sample.md) for the frozen population, deterministic seed-based sampling and exact reproduction check. This cohort is distinct from the new 100-bug sampling analysis below. Neither artifact independently verifies the historical 53/92 repair outcome.

After uploading, run from repository root:

```bash
python -m pip install -r RQ4/sampling/requirements.txt
python RQ4/scripts/reconstruct_sample.py
```

The expected result is `PASS: all 92 released records and all allocation records reproduced.`
