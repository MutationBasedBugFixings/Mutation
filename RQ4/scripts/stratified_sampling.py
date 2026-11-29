"""Prospective operator-stratified sample; not historical reconstruction.
Input: verified eligible population CSV with project,bug_id,operators.
If using the supplied annotation population, results are provisional only.
"""
import argparse,csv,random,collections,pathlib
p=argparse.ArgumentParser();p.add_argument('population');p.add_argument('--output',default='sample_100.csv');p.add_argument('--seed',type=int,default=20260322);a=p.parse_args()
with open(a.population,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
keys=[(r['project'].strip(),int(r['bug_id'])) for r in rows];assert len(keys)==len(set(keys));assert all(k[0].lower()!='chart' for k in keys);assert len(rows)>=100
major=['CI','MCR','MRV','LOR','VA','ROR'];groups=collections.defaultdict(list)
for r in sorted(rows,key=lambda r:(r['project'],int(r['bug_id']))):
 ops=set(r['operators'].split(';')); label=next((o for o in major if o in ops),'Others') if r.get('strict_eligible','true').lower()=='true' else 'Unmapped';groups[label].append(r)
q={s:100*len(v)//len(rows) for s,v in groups.items()}
for s in sorted(groups,key=lambda s:(-(100*len(groups[s])%len(rows)),s))[:100-sum(q.values())]:q[s]+=1
rng=random.Random(a.seed);out=[]
for s,v in sorted(groups.items()):
 for r in rng.sample(v,q[s]):out.append(dict(project=r['project'],bug_id=r['bug_id'],operator_stratum=s,operators=r['operators'],cohort='NEW_SAMPLE_NOT_HISTORICAL',outcome='UNVERIFIED',patch_path='',test_evidence='',semantic_review=''))
with open(a.output,'w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('Population',len(rows),'sample',len(out),'seed',a.seed,'quotas',q)
