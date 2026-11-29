import csv,io,zipfile,sys,collections,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):
 with open(p,newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows,fields):
 with open(p,'w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
sample=read(ROOT/'data/stratified_sample_100.csv'); keys={(r['project'].lower(),int(r['bug_id'])) for r in sample}; records=[]; seen=set(); sources=[]
for path in map(Path,sys.argv[1:]):
 with zipfile.ZipFile(path) as z:
  for n in z.namelist():
   if not n.lower().endswith('.csv'):continue
   raw=z.read(n); reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig',errors='replace'))); h={x.lower() for x in (reader.fieldnames or []) if x}
   if 'project' not in h or not ({'bug','bug_id'} & h):continue
   kind='mutation_summary' if {'mutants_total','killed','survived'}<=h else 'archived_apr_count' if 'plausible_patches' in h else 'archived_patch_evaluation' if 'patch_file' in h or 'is_plausible' in h else 'other_candidate_summary' if {'plausible_mutants','plausible','live_candidates'} & h else None
   if not kind:continue
   for i,r in enumerate(reader,2):
    v={k.lower():x for k,x in r.items() if k}
    try:k=(v['project'].strip().lower(),int(v.get('bug_id',v.get('bug',''))))
    except (ValueError,AttributeError,KeyError):continue
    if k not in keys:continue
    import json
    line=json.dumps(r,sort_keys=True,ensure_ascii=False); sig=(n,i,line)
    if sig in seen:continue
    seen.add(sig);records.append(dict(project=k[0],bug_id=k[1],kind=kind,archive=path.name,source_path=n,csv_row=i,source_sha256=hashlib.sha256(raw).hexdigest(),record_json=line))
fields=['project','bug_id','kind','archive','source_path','csv_row','source_sha256','record_json'];write(ROOT/'evidence/archived_records.csv',records,fields)
by=collections.defaultdict(list)
for r in records:by[(r['project'],r['bug_id'])].append(r)
out=[]
for r in sample:
 k=(r['project'].lower(),int(r['bug_id']));rr=by[k];c=collections.Counter(x['kind'] for x in rr)
 out.append(dict(project=r['project'],bug_id=r['bug_id'],operator_stratum=r['operator_stratum'],mutation_summary_rows=c['mutation_summary'],archived_apr_count_rows=c['archived_apr_count'],archived_patch_evaluation_rows=c['archived_patch_evaluation'],other_candidate_summary_rows=c['other_candidate_summary'],verified_plausibility='UNKNOWN',verified_semantic_correctness='UNKNOWN'))
write(ROOT/'results/sample_evidence_status.csv',out,list(out[0])); summary=[]
for s in sorted({r['operator_stratum'] for r in out}):
 a=[r for r in out if r['operator_stratum']==s];summary.append(dict(stratum=s,sampled=len(a),with_mutation_summary=sum(r['mutation_summary_rows']>0 for r in a),with_archived_apr_counts=sum(r['archived_apr_count_rows']>0 for r in a),with_patch_evaluation=sum(r['archived_patch_evaluation_rows']>0 for r in a),verified_plausible='NOT_ESTABLISHED'))
write(ROOT/'results/sample_summary.csv',summary,list(summary[0]));print('evidence records',len(records),'sample',len(out));print(summary)
