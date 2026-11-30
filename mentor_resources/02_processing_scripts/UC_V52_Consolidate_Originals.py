#!/usr/bin/env python3
"""Private, offline consolidation; no API calls."""
import json, os, re
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
root=Path.home()/'.n8n-files'
F='repeat_status previous_service previous_experience post_service_expectation need_trigger need_timing next_service alternative_provider repeat_reason repeat_barrier off_app_behavior household_type acquisition_channel unmet_need provider_preference advocacy'.split()
labels={'unknown','repeat_reported_timing_unknown','repeat_reported_timing_known','positive_repeat_intention','non_repeat_intention','alternative_provider_reported'}
def require(test,msg):
    if not test: raise ValueError(msg)
def load(name):
    x=json.loads((root/name).read_text())
    if isinstance(x,list):
        require(len(x)==1,'Unexpected wrapper: '+name); x=x[0]
    return x
def index(rows,key,n):
    out={r[key]:r for r in rows}; require(len(rows)==len(out)==n,'Count/duplicate mismatch: '+key); return out
master=index(load('UC_Provenance_Enriched_Dataset_V5.json')['records'],'Review_ID',3505)
pilot=index(load('UC_V5_Consolidated_Pilot_87.json')['records'],'review_id',87)
scale_doc=load('UC_V52_Merged_Scale_2487.json'); scale=index(scale_doc['records'],'review_id',2487)
prep=load('UC_V52_Remaining_Original_Prepared.json'); ready=index(prep['prepared_records'],'review_id',790); held=index(prep['held_records'],'review_id',20)
para={k for k,r in master.items() if str(r.get('Text_Type','')).strip().lower()=='paraphrase'}
sets=[set(pilot),set(scale),set(ready),set(held),para]
require(len(para)==121 and sum(map(len,sets))==3505 and set.union(*sets)==set(master),'Master partition mismatch')
for rid in set(master)-para: require(str(master[rid]['Text_Type']).strip().lower()=='original review','Unexpected text type '+rid)
rows=[]; ledger=[]; counts=Counter(); coverage=Counter(); repeat=Counter(); dispositions=Counter(); sources=Counter(); cohort_known=Counter(); responses=set(); usage=Counter()
def metadata(rid,cohort):
    m=master[rid]
    return {'review_id':rid,'cohort':cohort,'source':m.get('Source'),'rating':m.get('Rating'),'date':m.get('Date_ISO'),'service_category':m.get('Service_Category'),'city':m.get('City'),'semantic_accuracy_verified':False,'confirmed_90_day_retention':False,'source_permission_established':False,'public_reuse_approved':False}
def add(rid,cohort,fields,texts,field_sources,extra=None):
    require(set(fields)==set(F),'Dimension mismatch '+rid)
    require(set(field_sources)==set(F),'Evidence source mapping mismatch '+rid)
    out={}; n=0
    for f in F:
        x=fields[f]; v=x['value']; e=x['evidence']; s=field_sources[f]
        require(isinstance(v,str) and bool(v.strip()),'Invalid value '+rid+' '+f)
        if f=='repeat_status': require(v in labels,'Invalid repeat status '+rid)
        if v=='unknown': require(e is None,'Unknown with evidence '+rid+' '+f)
        else:
            require(isinstance(e,str) and bool(e.strip()) and e in texts[s],'Evidence mismatch '+rid+' '+f)
            n+=1; coverage[f]+=1
        out[f]={'value':v,'evidence':e,'evidence_text_key':s,'evidence_status':'UNKNOWN' if v=='unknown' else 'EXACT_SUBSTRING_NOT_SEMANTICALLY_VERIFIED'}
    repeat[out['repeat_status']['value']]+=1; counts['known']+=n; counts['unknown']+=16-n; counts['zero_signal_reviews']+=int(n==0); cohort_known[cohort]+=n; sources[master[rid].get('Source')]+=1
    rows.append({**metadata(rid,cohort),'research_status':'EXPLORATORY_FIELD_EVIDENCE','review_texts':texts,'fields':out,'known_fields':n,**(extra or {})})
for rid,r in scale.items():
    texts={'review_text':r['review_text']}
    mapping={f:r.get('field_evidence_sources',{}).get(f,'review_text') for f in F}
    if 'correction_screened_text' in r: texts['correction_screened_text']=r['correction_screened_text']
    add(rid,'SCALE_V52',r['fields'],texts,mapping,{'batch_id':r['batch_id'],'api_response_id':r['api_response_id'],'correction_api_response_id':r.get('correction_api_response_id')})
require(cohort_known['SCALE_V52']==5478,'Scale known fields mismatch')
expected_batches=index(prep['batches'],'batch_id',79)
seen=set()
for bid in range(1,80):
    c=load(f'UC_V52_Remaining_Original_Cache_{bid}.json')
    require(c['scope']=='V52_REMAINING_ORIGINAL_CHECKPOINT' and c['structural_pass'] is True and c['batch_id']==bid,'Checkpoint identity mismatch '+str(bid))
    require(c['inputs']==expected_batches[bid]['records'],'Batch input mismatch '+str(bid))
    aid=c['api_response_id']; require(aid not in responses,'Duplicate API response'); responses.add(aid)
    inp=index(c['inputs'],'review_id',10); pred=index(c['parsed_response']['records'],'review_id',10)
    require(set(inp)==set(pred),'Prediction IDs mismatch')
    q={(e['review_id'],e['field']):e for e in c['reconciliation_ledger']}; used=set(); k=0
    require(len(q)==len(c['reconciliation_ledger'])==c['quarantined_fields'],'Quarantine mismatch')
    for rid,r in pred.items():
        require(rid in ready and rid not in seen,'Unexpected or duplicate final review '+rid); seen.add(rid)
        text=inp[rid]['review_text']; require(text==ready[rid]['review_text'] and set(inp[rid]['requested_fields'])==set(F),'Prepared input mismatch '+rid)
        for f,x in r['fields'].items():
            if x['validation_status']=='QUARANTINED':
                require((rid,f) in q and x['value']=='unknown','Invalid quarantine'); used.add((rid,f))
            else: require(x['validation_status']=='PASSED' and (rid,f) not in q,'Invalid status')
            k+=int(x['value']!='unknown')
        add(rid,'FINAL_ORIGINAL_V52',r['fields'],{'review_text':text},{f:'review_text' for f in F},{'batch_id':bid,'api_response_id':aid})
    require(used==set(q) and k==c['known_fields'] and 160-k==c['unknown_fields'] and c['requested_fields']==160,'Batch totals mismatch')
    ledger.extend({**e,'batch_id':bid,'api_response_id':aid} for e in q.values())
    u=c['usage']; usage['prompt_tokens']+=u['prompt_tokens']; usage['completion_tokens']+=u['completion_tokens']; usage['cached_prompt_tokens']+=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
require(seen==set(ready) and cohort_known['FINAL_ORIGINAL_V52']==2741 and len(ledger)==470,'Final cohort totals mismatch')
require(usage['prompt_tokens']+usage['completion_tokens']==543634,'Final token totals mismatch')
# Older pilot has record-level evidence; do not manufacture field-level links.
# Preserve proposals and draft values in a separate legacy structure, exclude held row text.
pilot_candidates=0; pilot_draft_known=0
for rid,r in pilot.items():
    if r['privacy_hold']:
        rows.append({**metadata(rid,'PILOT_LEGACY'),'research_status':'PRIVACY_HOLD_AFTER_EXTRACTION','fields':None}); dispositions['PRIVACY_HOLD_AFTER_EXTRACTION']+=1; continue
    x=r['original_extraction']; text=x['review_text']; draft=r['exploratory_draft_predictions']; require(set(draft)==set(F),'Pilot dimension mismatch')
    ev=x.get('evidence'); require(not ev or isinstance(ev,str) and ev in text,'Pilot record evidence mismatch '+rid)
    proposals=r.get('correction_proposals',[])
    for p in proposals:
        require(p['field'] in F and (p['proposed']=='unknown' or isinstance(p.get('evidence'),str) and bool(p['evidence'].strip()) and p['evidence'] in text),'Pilot proposal evidence mismatch '+rid)
    pilot_candidates+=1; pilot_draft_known+=sum(v!='unknown' for v in draft.values())
    rows.append({**metadata(rid,'PILOT_LEGACY'),'research_status':'LEGACY_EXPLORATORY_RECORD_EVIDENCE','review_texts':{'review_text':text},'fields':None,'legacy_draft_predictions':draft,'legacy_record_evidence':ev,'legacy_correction_proposals':proposals,'api_response_id':x['api_response_id']})
for rid,r in held.items():
    rows.append({**metadata(rid,'FINAL_ORIGINAL_HOLD'),'research_status':'PRIVACY_HOLD_NOT_EXTRACTED','fields':None,'hold_reasons':r['hold_reasons']}); dispositions['PRIVACY_HOLD_NOT_EXTRACTED']+=1
require(len(rows)==3384 and len({r['review_id'] for r in rows})==3384,'Original coverage mismatch')
require(pilot_candidates==86 and dispositions['PRIVACY_HOLD_AFTER_EXTRACTION']==1,'Pilot privacy disposition mismatch')
require(counts['known']==8219 and counts['known']+counts['unknown']==3277*16,'Combined exact field totals mismatch')
pt,ct,cache=(usage[k] for k in ('prompt_tokens','completion_tokens','cached_prompt_tokens'))
require(0<=cache<=pt,'Invalid cached token count')
summary={'scope':'V52_CONSOLIDATED_ORIGINAL_RESEARCH_PRIVATE','created_at':datetime.now(timezone.utc).isoformat(),'master_records':3505,'original_records_accounted_for':3384,'ai_processed_originals':3364,'field_evidence_cohort_reviews':3277,'legacy_pilot_exploratory_reviews':86,'privacy_holds_after_extraction':1,'privacy_holds_not_extracted':20,'paraphrases_reserved':121,'duplicate_original_ids':0,'field_evidence_total_fields':3277*16,'known_fields_with_exact_substring':counts['known'],'unknown_fields':counts['unknown'],'zero_signal_reviews_field_cohort':counts['zero_signal_reviews'],'legacy_pilot_draft_known_fields_separate':pilot_draft_known,'cohort_known_fields':dict(cohort_known),'dimension_coverage':{f:{'known':coverage[f],'unknown':3277-coverage[f]} for f in F},'repeat_status_distribution_field_cohort':dict(repeat),'source_distribution_field_cohort':dict(sources),'final_cohort_quarantined_fields':len(ledger),'final_cohort_usage':dict(usage),'final_cohort_estimated_cost_usd':round(((pt-cache)*2+cache*.5+ct*8)/1e6,4),'additional_api_calls':0,'semantic_accuracy_verified':False,'independent_accuracy_evaluation_completed':False,'fully_anonymized':False,'source_permission_established':False,'confirmed_90_day_retention':False,'public_reuse_approved':False}
output={'summary':summary,'records':sorted(rows,key=lambda r:r['review_id']),'final_cohort_quarantine':ledger,'paraphrase_review_ids_reserved':sorted(para),'private_audit_sources':['UC_V5_Consolidated_Pilot_87.json','UC_V52_Merged_Scale_2487.json','UC_V52_Remaining_Original_Prepared.json','UC_V52_Remaining_Original_Cache_1.json through _79.json']}
target=root/'UC_V52_Consolidated_Originals_3384.json'; temp=target.with_suffix('.tmp')
fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as fh: json.dump(output,fh,ensure_ascii=False,indent=2)
temp.chmod(0o600); temp.replace(target)
print(json.dumps(summary,indent=2)); print('\nSaved:',target)
