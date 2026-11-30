import json, os, re
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
root=Path.home()/'.n8n-files'
F='repeat_status previous_service previous_experience post_service_expectation need_trigger need_timing next_service alternative_provider repeat_reason repeat_barrier off_app_behavior household_type acquisition_channel unmet_need provider_preference advocacy'.split()
labels={'unknown','repeat_reported_timing_unknown','repeat_reported_timing_known','positive_repeat_intention','non_repeat_intention','alternative_provider_reported'}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def load(name):
    d=json.loads((root/name).read_text())
    if isinstance(d,list):
        require(len(d)==1,'Invalid wrapper '+name); d=d[0]
    return d
def index(rows,key,n):
    d={r[key]:r for r in rows}; require(len(rows)==len(d)==n,'Count or duplicate mismatch '+key); return d
master=index(load('UC_Provenance_Enriched_Dataset_V5.json')['records'],'Review_ID',3505)
orig=load('UC_V52_Consolidated_Originals_3384.json')
original=index(orig['records'],'review_id',3384)
prep=load('UC_V52_Paraphrases_Prepared.json')
ready=index(prep['prepared_records'],'review_id',121)
expected=index(prep['batches'],'batch_id',13)
require(not prep['held_records'],'Unexpected held paraphrases')
require(set(original).isdisjoint(ready) and set(original)|set(ready)==set(master),'Master partition mismatch')
require(set(ready)==set(orig['paraphrase_review_ids_reserved']),'Reserved IDs mismatch')
require(all(str(master[r]['Text_Type']).strip().lower()=='paraphrase' for r in ready),'Incorrect text type')
require(orig['summary']['known_fields_with_exact_substring']==8219,'Original known count mismatch')
statuses=Counter(r['research_status'] for r in original.values())
require(statuses=={'EXPLORATORY_FIELD_EVIDENCE':3277,'LEGACY_EXPLORATORY_RECORD_EVIDENCE':86,'PRIVACY_HOLD_AFTER_EXTRACTION':1,'PRIVACY_HOLD_NOT_EXTRACTED':20},'Original dispositions mismatch')
rows=list(original.values()); seen=set(); responses=set(); coverage=Counter(); repeat=Counter(); sources=Counter(); provenance=Counter(); usage=Counter(); ledger=[]; zero=0
for bid in range(1,14):
    c=load(f'UC_V52_Paraphrases_Cache_{bid}.json')
    require(c['scope']=='V52_PARAPHRASE_CHECKPOINT' and c['batch_id']==bid and c['structural_pass'] is True and c['verbatim_quote_eligible'] is False,'Checkpoint identity mismatch '+str(bid))
    require(c['evidence_type']=='SECONDARY_PARAPHRASED_OBSERVATION','Evidence classification mismatch')
    exp=[{k:r[k] for k in ('review_id','review_text','requested_fields')} for r in expected[bid]['records']]
    require(c['inputs']==exp,'Checkpoint inputs differ from prepared batch '+str(bid))
    aid=c['api_response_id']; require(isinstance(aid,str) and aid not in responses,'Duplicate response ID'); responses.add(aid)
    n=len(exp); inputs=index(c['inputs'],'review_id',n); pred=index(c['parsed_response']['records'],'review_id',n)
    require(set(inputs)==set(pred),'Response IDs mismatch')
    q={(x['review_id'],x['field']):x for x in c['reconciliation_ledger']}; used=set(); k=0
    require(len(q)==len(c['reconciliation_ledger'])==c['quarantined_fields'],'Quarantine count mismatch')
    for rid,r in pred.items():
        require(rid in ready and rid not in seen,'Unexpected or duplicate record '+rid); seen.add(rid)
        p=ready[rid]; m=master[rid]; text=inputs[rid]['review_text']
        require(text==p['review_text'] and p['automatic_privacy_screening_completed'] is True and p['verbatim_quote_eligible'] is False,'Prepared evidence mismatch '+rid)
        require(set(r['fields'])==set(F) and set(inputs[rid]['requested_fields'])==set(F),'Field set mismatch '+rid)
        out={}; known=0
        for f,x in r['fields'].items():
            v,e=x['value'],x['evidence']; status=x['validation_status']
            require(isinstance(v,str) and bool(v.strip()),'Invalid value '+rid)
            if f=='repeat_status': require(v in labels,'Invalid repeat label '+rid)
            if status=='QUARANTINED':
                require((rid,f) in q and v=='unknown','Invalid quarantine'); used.add((rid,f))
            else: require(status=='PASSED' and (rid,f) not in q,'Invalid field status')
            if v=='unknown': require(e is None,'Unknown with evidence '+rid)
            else:
                require(isinstance(e,str) and bool(re.sub(r'\[[A-Z_]+_REDACTED\]','',e).strip()) and e in text,'Evidence mismatch '+rid+' '+f)
                known+=1; coverage[f]+=1
            out[f]={'value':v,'evidence':e,'evidence_text_key':'review_text','evidence_status':'QUARANTINED' if status=='QUARANTINED' else ('UNKNOWN' if v=='unknown' else 'EXACT_PARAPHRASE_SUBSTRING_NOT_SEMANTICALLY_VERIFIED')}
        k+=known; zero+=int(known==0); repeat[out['repeat_status']['value']]+=1; sources[p['source']]+=1; provenance[p['historical_source_verification']]+=1
        rows.append({'review_id':rid,'cohort':'PARAPHRASE_V52','research_status':'EXPLORATORY_SECONDARY_PARAPHRASE','evidence_type':'SECONDARY_PARAPHRASED_OBSERVATION','source':p['source'],'rating':m.get('Rating'),'date':m.get('Date_ISO'),'service_category':m.get('Service_Category'),'city':m.get('City'),'review_texts':{'review_text':text},'fields':out,'known_fields':known,'batch_id':bid,'api_response_id':aid,'historical_source_verification':p['historical_source_verification'],'historical_text_match_status':p['historical_text_match_status'],'verbatim_quote_eligible':False,'semantic_accuracy_verified':False,'confirmed_90_day_retention':False,'source_permission_established':False,'public_reuse_approved':False})
    require(used==set(q) and k==c['known_fields'] and n*16-k==c['unknown_fields'] and c['requested_fields']==n*16,'Checkpoint totals mismatch '+str(bid))
    ledger.extend({**x,'batch_id':bid,'api_response_id':aid} for x in q.values())
    u=c['usage']; usage['prompt_tokens']+=u['prompt_tokens']; usage['completion_tokens']+=u['completion_tokens']; usage['cached_prompt_tokens']+=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
require(seen==set(ready) and len(rows)==len({r['review_id'] for r in rows})==3505,'Final ID mismatch')
require(sum(coverage.values())==401 and len(ledger)==2,'Paraphrase totals mismatch')
pt,ct,cache=(usage[k] for k in ('prompt_tokens','completion_tokens','cached_prompt_tokens'))
require(pt+ct==59457 and 0<=cache<=pt,'Token totals mismatch')
summary={'scope':'V52_FINAL_DISCOVERY_RESEARCH_PRIVATE','created_at':datetime.now(timezone.utc).isoformat(),'master_records':3505,'ai_processed_records':3485,'exploratory_records':3484,'original_field_evidence_reviews':3277,'original_known_fields':8219,'original_unknown_fields':44213,'legacy_pilot_reviews':86,'legacy_draft_known_fields':193,'secondary_paraphrase_reviews':121,'secondary_known_fields':401,'secondary_unknown_fields':1535,'secondary_quarantined_fields':2,'secondary_zero_signal_reviews':zero,'privacy_hold_after_extraction':1,'privacy_hold_not_extracted':20,'duplicate_ids':0,'secondary_dimension_coverage':{f:{'known':coverage[f],'unknown':121-coverage[f]} for f in F},'secondary_repeat_distribution':dict(repeat),'secondary_source_distribution':dict(sources),'secondary_provenance_distribution':dict(provenance),'secondary_usage':dict(usage),'secondary_estimated_cost_usd':round(((pt-cache)*2+cache*.5+ct*8)/1e6,4),'additional_api_calls':0,'semantic_accuracy_verified':False,'independent_accuracy_evaluation_completed':False,'fully_anonymized':False,'source_permission_established':False,'confirmed_90_day_retention':False,'public_reuse_approved':False}
output={'summary':summary,'original_summary':orig['summary'],'records':sorted(rows,key=lambda r:r['review_id']),'original_final_cohort_quarantine':orig['final_cohort_quarantine'],'secondary_quarantine':ledger,'private_audit_sources':['UC_V52_Consolidated_Originals_3384.json','UC_V52_Paraphrases_Prepared.json','UC_V52_Paraphrases_Cache_1.json through _13.json']}
target=root/'UC_V52_Final_Discovery_3505.json'; temp=target.with_suffix('.tmp')
fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as h: json.dump(output,h,ensure_ascii=False,indent=2)
temp.chmod(0o600); temp.replace(target)
print(json.dumps(summary,indent=2)); print('\nSaved:',target)
