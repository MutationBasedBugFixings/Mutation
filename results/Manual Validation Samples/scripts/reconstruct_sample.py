#!/usr/bin/env python3
"""Reproduce the released reconstructed 92-bug cohort (not historical validation).

Run from any directory: python RQ4/scripts/reconstruct_sample.py
By default, writes a separate regenerated CSV and checks the released manifest.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import numpy as np

SEED = 20261126
SIZE = 92
ORDER = ('CI', 'MCR', 'MRV', 'LOR', 'VA', 'ROR', 'Others')
RULE = 'First operator code listed in Mutant ID is used as the primary syntactic-operator stratum; no code or other codes are grouped as Others'
METHOD = 'Two-stage proportional stratified random sampling: project, then primary syntactic-operator stratum within project; without replacement'
BASE = Path(__file__).resolve().parents[1] / 'sampling'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def key(row):
    return row['project'], row['bug_id']


def allocate(counts, size):
    """Largest remainder; ties retain the supplied deterministic order."""
    total = sum(counts.values())
    if not 0 <= size <= total:
        raise ValueError('Invalid sample quota')
    quotas = {k: v * size // total for k, v in counts.items()}
    ranked = sorted(counts, key=lambda k: -(counts[k] * size % total))
    for k in ranked[:size-sum(quotas.values())]:
        quotas[k] += 1
    return quotas


def regenerate(population, seed):
    if len(population) != 809 or len({key(r) for r in population}) != 809:
        raise ValueError('Expected 809 unique population keys')
    if any(r['project'].lower() == 'chart' for r in population):
        raise ValueError('Chart must be excluded')
    if any(r['operator_stratum'] not in ORDER for r in population):
        raise ValueError('Unknown operator stratum')
    projects = dict(sorted(Counter(r['project'] for r in population).items()))
    if len(projects) != 16:
        raise ValueError('Expected 16 projects')
    project_quotas = allocate(projects, SIZE)
    rng = np.random.default_rng(seed)
    selected, allocations = [], []
    for project, quota in project_quotas.items():
        rows = [r for r in population if r['project'] == project]
        counts = Counter(r['operator_stratum'] for r in rows)
        quotas = allocate({op: counts[op] for op in ORDER if counts[op]}, quota)
        for op, n in quotas.items():
            if not n:
                continue
            pool = [r for r in rows if r['operator_stratum'] == op]
            # Preserve released population CSV row order. One RNG for all draws.
            positions = rng.choice(len(pool), size=n, replace=False)
            selected.extend(pool[int(i)].copy() for i in positions)
            allocations.append(dict(project=project, project_population=str(len(rows)),
                project_sample_quota=str(quota), operator_stratum=op,
                operator_population_in_project=str(len(pool)), operator_sample_quota=str(n)))
    selected.sort(key=lambda r: (r['project'], r['operator_stratum'], r['bug_id']))
    sample = [dict(sample_order=str(i), **r, sampling_seed=str(seed),
                   sampling_rule=RULE, sampling_method=METHOD)
              for i, r in enumerate(selected, 1)]
    if len(sample) != SIZE or len({key(r) for r in sample}) != SIZE:
        raise RuntimeError('Sample size or uniqueness check failed')
    return sample, allocations


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--population', type=Path, default=BASE/'population_809.csv')
    ap.add_argument('--reference', type=Path, default=BASE/'sample_92.csv')
    ap.add_argument('--allocation-reference', type=Path, default=BASE/'project_operator_allocation.csv')
    ap.add_argument('--output', type=Path, default=BASE/'sample_92_regenerated.csv')
    ap.add_argument('--audit', type=Path, default=BASE/'reproduction_audit.json')
    ap.add_argument('--seed', type=int, default=SEED)
    args = ap.parse_args()
    if args.seed != SEED:
        ap.error('This verification reproduces the released seed 20261126 only.')
    if args.output.resolve() == args.reference.resolve():
        ap.error('Output must not overwrite the reference manifest.')
    pop, ref = read(args.population), read(args.reference)
    sample, allocations = regenerate(pop, args.seed)
    match = {key(r) for r in sample} & {key(r) for r in ref}
    report = dict(seed=args.seed, numpy_version=np.__version__, population_size=len(pop),
                  sample_size=len(sample), unique_sample_keys=len({key(r) for r in sample}),
                  projects=len({r['project'] for r in sample}), matched_reference_keys=len(match),
                  complete_csv_records_identical=sample==ref,
                  allocation_records_identical=allocations==read(args.allocation_reference),
                  operator_counts=dict(Counter(r['operator_stratum'] for r in sample)),
                  population_sha256=hashlib.sha256(args.population.read_bytes()).hexdigest(),
                  reference_sha256=hashlib.sha256(args.reference.read_bytes()).hexdigest(),
                  historical_validation_verified=False)
    if not (len(match)==SIZE and report['complete_csv_records_identical'] and report['allocation_records_identical']):
        raise RuntimeError('Released sample or allocation differs: '+json.dumps(report))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8', newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(sample[0])); w.writeheader(); w.writerows(sample)
    args.audit.parent.mkdir(parents=True, exist_ok=True)
    args.audit.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    print('PASS: all 92 released records and all allocation records reproduced.')

if __name__ == '__main__':
    main()
