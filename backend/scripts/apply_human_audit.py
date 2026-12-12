"""Apply independently supplied human labels from golden_set_for_human_review.csv.
Preserves AI predictions; does not replace research classifications.
"""
import argparse,csv,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import BASE,audit_metrics
p=argparse.ArgumentParser();p.add_argument('csv');a=p.parse_args()
f=BASE/'data/processed.json';d=json.loads(f.read_text(encoding='utf-8'));sample=d.get('golden_sample',[])
if not sample: p.error('No golden sample in the packaged corpus.')
known={x['id']:x for x in sample}; judgments=[];seen=set(); corrections=[]
for r in csv.DictReader(open(a.csv,encoding='utf-8-sig')):
    key=r['id']; label=r['human_relevant'].strip().lower()
    if not label: continue
    if label not in ('true','false','yes','no','1','0') or key not in known or key in seen: p.error('Invalid or duplicate label: '+key)
    seen.add(key); j=known[key];judgments.append(dict(id=key,expected=label in ('true','yes','1'),predicted=j['predicted'],human_cluster=r.get('human_cluster',''),ai_cluster=j['ai_cluster'],correction=r.get('correction','')))
    if r.get('correction','').strip(): corrections.append(dict(id=key,correction=r['correction'].strip()))
if not judgments: p.error('No independent human labels entered. No metrics generated.')
prior={j['id']:j for j in d.get('judgments',[]) if j['id'] in known}
prior.update({j['id']:j for j in judgments})
judgments=list(prior.values())
d['audit']=audit_metrics(judgments);d['judgments']=judgments
for row in d['reviews']:
    if row['id'] in prior:row['correction']=prior[row['id']].get('correction','')
tmp=f.with_suffix('.tmp')
tmp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
tmp.replace(f)
print(d['audit'])
