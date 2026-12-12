"""Single-source import: distinct IDs for rating counts, dedup text for research."""
import argparse,csv,collections,hashlib,json,sys,random,gzip,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import BASE,classify,sanitize,audit_metrics
from pm import enrich
p=argparse.ArgumentParser();p.add_argument('csv');a=p.parse_args()
raw=[]; analyzed=[];seen=set();seen_text=set();overlaps=missing=repeat=excluded=total=0;ratings=collections.Counter();months=collections.Counter();sentiments=collections.Counter();sources=collections.defaultdict(lambda:dict(raw=0,filtered=0,analyzed=0));audit_pool={True:[],False:[]}; rng=random.Random(42)
source_url='https://play.google.com/store/apps/details?id=com.urbanclap.urbanclap'
for r in csv.DictReader(open(a.csv,encoding='utf-8-sig',newline='')):
    total+=1
    if r['Company'].strip().casefold()!='urban company' or r['Source'].strip()!='Google Play Store':raise ValueError('Unexpected source/company at row '+str(total))
    key=r['Review_ID'].strip()
    if not key:raise ValueError('Missing Review_ID')
    if key in seen:overlaps+=1;continue
    seen.add(key);src=r['Source'];sources[src]['raw']+=1;text=sanitize(r['Review_Text']);rating=int(r['Rating']);assert 1<=rating<=5
    ratings[rating]+=1;months[r['Review_Date'][:7]]+=1;sentiments['Positive' if rating>=4 else 'Negative' if rating<=2 else 'Neutral']+=1
    rid='REV-'+hashlib.sha256(text.casefold().encode()).hexdigest()[:16];raw_id='RAW-'+hashlib.sha256(key.encode()).hexdigest()[:20]
    row=dict(id=raw_id,source=src,date=r['Review_Date'][:32],rating=rating,text=text,source_url=source_url,analysis_id='',status='Excluded: no configured signal',app_version=sanitize(r.get('App_Version',''))[:50],helpful_count=r.get('Helpful_Count',''))
    raw.append(row)
    if not text:missing+=1;row['status']='Excluded: empty text';continue
    if rid in seen_text:repeat+=1;row['status']='Repeated text';row['analysis_id']=rid;continue
    seen_text.add(rid);analysis=classify(text,rating);pred=analysis['relevant'];extra=enrich(text,{'source_url':source_url})
    if pred:
        sources[src]['filtered']+=1;sources[src]['analyzed']+=1;row['status']='Included';row['analysis_id']=rid
        analyzed.append(dict(id=rid,source=src,date=row['date'],rating=rating,text=text,**analysis,**extra,barrier_hypotheses=extra['hypotheses'] if rating<=2 else [],evidence_kind='Uploaded UC review; dataset-level source link'))
    else:excluded+=1
    audit_pool[pred].append(dict(id=rid,source=src,source_url=source_url,excerpt=text,expected=pred,predicted=pred,ai_cluster=analysis['cluster'],rules_cluster=analysis['cluster']))
    if total%20000==0:print(total,'scanned;',len(analyzed),'included',flush=True)
valid={r['id'] for r in analyzed}
for r in raw:
    if r['analysis_id'] not in valid:r['analysis_id']=''
sample=rng.sample(audit_pool[True],min(10,len(audit_pool[True])))+rng.sample(audit_pool[False],min(10,len(audit_pool[False])));rng.shuffle(sample)
bulk=dict(input_counts={Path(a.csv).name:total},overlapping_ids=overlaps,unique_review_rows=len(raw),repeated_text=repeat,excluded_no_signal=excluded,missing=missing,rating_counts=dict(ratings),sentiment_counts=dict(sentiments),sources={k:v['raw'] for k,v in sources.items()},months=dict(sorted(months.items())),bulk_analyzed=len(analyzed),note='Single user-supplied review export; distinct IDs for ratings, unique sanitized text for qualitative research. Source labels not individually authenticated. Company replies excluded for privacy.')
data=dict(demo=False,sources=dict(sources),duplicates=repeat,missing=missing,ai_failures=0,method='Offline keyword rules (no live LLM calls)',reviews=analyzed,audit=audit_metrics([]),judgments=[],golden_sample=sample,bulk=bulk)
(BASE/'data/processed.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
with gzip.open(BASE/'data/uc_bulk_raw.json.gz','wt',encoding='utf-8',compresslevel=6) as f:json.dump(raw,f,ensure_ascii=False,separators=(',',':'))
with (BASE/'data/golden_set_for_human_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['id','source','source_url','review_text','human_relevant','human_cluster','correction'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(dict(id=r['id'],source=r['source'],source_url=r['source_url'],review_text=r['excerpt'],human_relevant='',human_cluster='',correction='') for r in sample)
print(json.dumps(bulk,ensure_ascii=False),flush=True)
