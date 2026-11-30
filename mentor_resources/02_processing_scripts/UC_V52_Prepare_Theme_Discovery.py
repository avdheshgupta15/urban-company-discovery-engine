#!/usr/bin/env python3
"""Step 96.1: offline, private signal inventory; no network calls."""
import json, os, hashlib, re
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
root=Path.home()/'.n8n-files'
source=root/'UC_V52_Final_Discovery_3505.json'
raw=source.read_bytes(); d=json.loads(raw)
F='repeat_status previous_service previous_experience post_service_expectation need_trigger need_timing next_service alternative_provider repeat_reason repeat_barrier off_app_behavior household_type acquisition_channel unmet_need provider_preference advocacy'.split()
classes={'EXPLORATORY_FIELD_EVIDENCE':'ORIGINAL_FIELD','EXPLORATORY_SECONDARY_PARAPHRASE':'SECONDARY_PARAPHRASE','LEGACY_EXPLORATORY_RECORD_EVIDENCE':'LEGACY_RECORD','PRIVACY_HOLD_AFTER_EXTRACTION':'HELD','PRIVACY_HOLD_NOT_EXTRACTED':'HELD'}
def require(ok,msg):
    if not ok: raise ValueError(msg)
require(d['summary']['scope']=='V52_FINAL_DISCOVERY_RESEARCH_PRIVATE','Unexpected source scope')
rows=d['records']; require(len(rows)==len({r['review_id'] for r in rows})==3505,'Invalid master IDs')
counts=Counter(); signals=Counter(); dims=defaultdict(Counter); sources=defaultdict(Counter); zero=Counter(); inventory=[]; legacy=[]; dispositions=[]; grouped=defaultdict(list); repeats=defaultdict(Counter)
for r in sorted(rows,key=lambda r:r['review_id']):
    rid=r['review_id']; cls=classes[r['research_status']]; counts[cls]+=1
    dispositions.append({'review_id':rid,'evidence_class':cls,'research_status':r['research_status']})
    if cls=='HELD': continue
    sources[cls][str(r.get('source') or 'UNKNOWN')]+=1
    if cls=='LEGACY_RECORD':
        draft=r['legacy_draft_predictions']; require(set(draft)==set(F),'Legacy dimensions mismatch')
        known={f:v for f,v in draft.items() if v!='unknown'}
        signals[cls]+=len(known); dims[cls].update(known.keys()); zero[cls]+=int(not known)
        legacy.append({'review_id':rid,'source':r.get('source'),'draft_predictions':known,'evidence_class':cls,'field_level_support_established':False})
        continue
    fields=r['fields']; require(set(fields)==set(F),'Invalid dimensions '+rid)
    n=0; repeats[cls][fields['repeat_status']['value']]+=1
    for f in F:
        x=fields[f]; v=x['value']; e=x['evidence']
        if v=='unknown':
            require(e is None,'Unknown with evidence '+rid); continue
        require(isinstance(v,str) and v.strip() and isinstance(e,str) and e.strip() and e in r['review_texts'][x['evidence_text_key']],'Evidence mismatch '+rid+' '+f)
        sid=rid+':'+f
        inventory.append({'signal_id':sid,'review_id':rid,'evidence_class':cls,'dimension':f,'value':v,'evidence':e,'evidence_text_key':x['evidence_text_key'],'source':r.get('source'),'rating':r.get('rating'),'date':r.get('date'),'service_category':r.get('service_category'),'city':r.get('city'),'historical_source_verification':r.get('historical_source_verification'),'semantic_accuracy_verified':False,'public_reuse_approved':False})
        grouped[(cls,f,re.sub(r'\s+',' ',v.strip()).casefold())].append(sid)
        n+=1; dims[cls][f]+=1
    require(n==r['known_fields'],'Known count mismatch '+rid)
    signals[cls]+=n; zero[cls]+=int(n==0)
require(counts=={'ORIGINAL_FIELD':3277,'SECONDARY_PARAPHRASE':121,'LEGACY_RECORD':86,'HELD':21},'Cohort totals mismatch')
require(signals=={'ORIGINAL_FIELD':8219,'SECONDARY_PARAPHRASE':401,'LEGACY_RECORD':193},'Signal totals mismatch')
# Exact normalized value grouping is a compression aid, not semantic clustering.
byid={x['signal_id']:x for x in inventory}; groups=[]
for i,((cls,f,norm),ids) in enumerate(sorted(grouped.items()),1):
    groups.append({'group_id':f'VG_{i:05d}','evidence_class':cls,'dimension':f,'value':byid[ids[0]]['value'],'signal_count':len(ids),'unique_review_count':len({byid[s]['review_id'] for s in ids}),'signal_ids':ids})
# Dimension-stratified groups, bounded character budget for subsequent AI calls.
# These are private candidate payloads; do not submit before further screening.
batches=[]; current=[]; size=0; prev=None
for g in groups:
    key=(g['evidence_class'],g['dimension'])
    compact={k:g[k] for k in ('group_id','evidence_class','dimension','value','unique_review_count')}
    length=len(json.dumps(compact,ensure_ascii=False))
    if current and (key!=prev or size+length>18000 or len(current)>=100):
        batches.append({'batch_id':len(batches)+1,'groups':current}); current=[]; size=0
    current.append(compact); size+=length; prev=key
if current: batches.append({'batch_id':len(batches)+1,'groups':current})
require(sum(len(b['groups']) for b in batches)==len(groups),'Batch coverage mismatch')
summary={'scope':'V52_THEME_DISCOVERY_PREPARATION_PRIVATE','created_at':datetime.now(timezone.utc).isoformat(),'source_sha256':hashlib.sha256(raw).hexdigest(),'records_accounted_for':len(rows),'evidence_cohort_counts':dict(counts),'known_signals_by_class':dict(signals),'zero_signal_reviews_by_class':dict(zero),'dimension_counts_by_class':{k:dict(v) for k,v in dims.items()},'source_counts_by_class':{k:dict(v) for k,v in sources.items()},'repeat_status_by_class':{k:dict(v) for k,v in repeats.items()},'traceable_field_signals':len(inventory),'normalized_value_groups':len(groups),'candidate_theme_batches':len(batches),'candidate_payload_characters':sum(len(json.dumps(b,ensure_ascii=False)) for b in batches),'legacy_excluded_from_field_grouping':len(legacy),'privacy_holds_excluded':counts['HELD'],'additional_api_calls':0,'semantic_theme_discovery_completed':False,'external_submission_ready':False,'semantic_accuracy_verified':False,'confirmed_90_day_retention':False,'public_reuse_approved':False}
out={'summary':summary,'signal_inventory':inventory,'value_groups':groups,'candidate_batches':batches,'legacy_inventory':legacy,'record_dispositions':dispositions}
target=root/'UC_V52_Theme_Discovery_Prepared.json'; temp=target.with_suffix('.tmp')
fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as h: json.dump(out,h,ensure_ascii=False,indent=2)
temp.chmod(0o600); temp.replace(target)
print(json.dumps(summary,indent=2)); print('\nSaved:',target)
