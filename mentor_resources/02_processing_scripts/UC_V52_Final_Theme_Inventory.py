#!/usr/bin/env python3
"""Private offline theme inventory; structural validation, not semantic verification."""
import json, hashlib, re, os
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
root=Path.home()/'.n8n-files'
def load(n): return json.loads((root/n).read_text())
def sha(n): return hashlib.sha256((root/n).read_bytes()).hexdigest()
def check(ok,msg):
    if not ok: raise ValueError(msg)
p=load('UC_V52_Targeted_Theme_Assignment_Prepared.json')
for n,h in p['source_hashes'].items(): check(sha(n)==h,'Source hash mismatch: '+n)
v=load('UC_V52_Theme_Discovery_Prepared.json')
check(v['summary']['source_sha256']==sha('UC_V52_Final_Discovery_3505.json'),'Master hash mismatch')
groups={g['group_id']:g for g in v['value_groups']}; signals={s['signal_id']:s for s in v['signal_inventory']}
check(len(groups)==len(v['value_groups'])==6820 and len(signals)==len(v['signal_inventory'])==8620,'Inventory totals mismatch')
seen=set()
for gid,g in groups.items():
    ids=g['signal_ids']; check(len(ids)==g['signal_count'] and len(set(ids))==len(ids) and not seen.intersection(ids),'Signal overlap '+gid)
    for sid in ids:
        s=signals[sid]; check((s['dimension'],s['evidence_class'])==(g['dimension'],g['evidence_class']),'Signal stratum mismatch')
    seen.update(ids)
check(seen==set(signals),'Signal coverage mismatch')
# Use screened taxonomy labels from prepared payloads where available. The preparation
# retains unscreened definitions locally; do not submit or publish this inventory.
defs=p['taxonomy']; blocked=set(p['screening_held_taxonomy_ids']); screened={}
for b in p['batches']:
    for gid,label,desc in b['taxonomy']:
        t=(label,desc); check(gid not in screened or screened[gid]==t,'Inconsistent taxonomy description'); screened[gid]=t
assigned=dict(p['preserved_assignments']); unresolved=dict(p['locally_unresolved']); held=set(p['held_group_ids']); api=set(); usage=Counter(); audit=[]; targeted=set()
for b in p['batches']:
    bid=b['batch_id']; c=load(f'UC_V52_Targeted_Assignment_Cache_{bid}.json')
    check(c['scope']=='V52_TARGETED_ASSIGNMENT_CHECKPOINT' and c['batch_id']==bid and c['structural_pass'] is True,'Invalid checkpoint '+str(bid))
    check(c['inputs']==b and c['prompt']==p['prompt'] and c['source_hashes']==p['source_hashes'],'Stale checkpoint '+str(bid))
    a=c['raw_api_response']; aid=a['id']; check(aid==c['api_response_id'] and aid not in api and re.fullmatch(r'gpt-4\.1(?:-\d{4}-\d{2}-\d{2})?',a['model']) and a['choices'][0]['finish_reason']=='stop' and not a['choices'][0]['message'].get('refusal'),'Invalid response '+str(bid)); api.add(aid)
    ids={g[0] for g in b['groups']}; codes={t[0] for t in b['taxonomy']}; raw=json.loads(a['choices'][0]['message']['content'])['assignments']; out=c['parsed_response']['assignments']
    expected={gid:raw.get(gid) if raw.get(gid) in codes else 'UNRESOLVED' for gid in ids}
    check(out==expected and not targeted.intersection(ids) and not set(assigned).intersection(ids),'Assignment mismatch '+str(bid)); targeted.update(ids)
    n=0
    for gid,code in out.items():
        check((groups[gid]['dimension'],groups[gid]['evidence_class'])==(b['dimension'],b['evidence_class']),'Batch stratum mismatch')
        if code=='UNRESOLVED': unresolved[gid]='MODEL_UNRESOLVED' if raw.get(gid)=='UNRESOLVED' else 'MISSING_OR_INVALID_CODE'
        else: assigned[gid]=code; n+=1
    check(n==c['assigned_groups'] and len(ids)-n==c['unresolved_groups'] and len(ids)==c['accounted_groups'],'Checkpoint counts mismatch')
    audit.extend(dict(x,batch_id=bid,api_response_id=aid) for x in c['audit_ledger']); usage.update({k:a['usage'][k] for k in ('prompt_tokens','completion_tokens')})
check(targeted|set(p['locally_unresolved'])==set(p['target_reasons']),'Targeted coverage mismatch')
check(len(api)==65 and len(assigned)==6713 and len(unresolved)==94 and len(held)==13,'Final totals mismatch')
check(not(set(assigned)&set(unresolved) or set(assigned)&held or set(unresolved)&held) and set(assigned)|set(unresolved)|held==set(groups),'Disposition mismatch')
check(usage=={'prompt_tokens':113902,'completion_tokens':23090} and len(audit)==94,'Audit/usage mismatch')
bytheme=defaultdict(list); dispositions=[]; status_counts=Counter(); strata=defaultdict(Counter)
for gid,g in sorted(groups.items()):
    status='ASSIGNED' if gid in assigned else 'UNRESOLVED' if gid in unresolved else 'HELD'
    code=assigned.get(gid); status_counts[status]+=g['signal_count']; strata[g['evidence_class']+':'+g['dimension']][status]+=g['signal_count']
    if code:
        check(code in defs and code not in blocked and defs[code]['dimension']==g['dimension'],'Invalid global code '+gid); bytheme[code].append(gid)
    dispositions.append({'group_id':gid,'status':status,'global_theme_id':code,'reason':unresolved.get(gid),'signal_count':g['signal_count']})
themes=[]; covered=defaultdict(set)
for code,t in sorted(defs.items()):
    gids=bytheme[code]; ids=[sid for gid in gids for sid in groups[gid]['signal_ids']]; counts={}; refs={}
    for cls in ('ORIGINAL_FIELD','SECONDARY_PARAPHRASE'):
        ss=[signals[sid] for sid in ids if signals[sid]['evidence_class']==cls]; reviews={s['review_id'] for s in ss}; covered[cls].update(reviews)
        counts[cls]={'signals':len(ss),'unique_reviews':len(reviews),'source_unique_reviews':{source:len({s['review_id'] for s in ss if str(s.get('source') or 'UNKNOWN')==source}) for source in sorted({str(s.get('source') or 'UNKNOWN') for s in ss})}}
        refs[cls]=sorted(reviews)
    label,desc=screened.get(code,(t['label'],t['description']))
    themes.append({'global_theme_id':code,'dimension':t['dimension'],'label':label,'description':desc,'label_screened_in_assignment_payload':code in screened,'screening_held':code in blocked,'group_ids':gids,'signal_ids':ids,'support_by_class':counts,'review_ids_by_class':refs,'semantic_accuracy_verified':False,'public_reuse_approved':False})
check(sum(status_counts.values())==8620,'Signal accounting mismatch')
summary={'scope':'V52_FINAL_THEME_INVENTORY_PRIVATE','created_at':datetime.now(timezone.utc).isoformat(),'total_groups':len(groups),'assigned_groups':len(assigned),'unresolved_groups':len(unresolved),'held_groups':len(held),'group_assignment_coverage_screened_pct':round(100*len(assigned)/(len(groups)-len(held)),4),'taxonomy_entries':len(themes),'populated_themes':sum(bool(t['group_ids']) for t in themes),'empty_themes':sum(not t['group_ids'] for t in themes),'signals_by_disposition':dict(status_counts),'unique_reviews_with_assigned_signals_by_class':{k:len(v) for k,v in covered.items()},'signal_disposition_by_dimension_and_class':{k:dict(v) for k,v in strata.items()},'targeted_usage':dict(usage),'additional_api_calls':0,'semantic_accuracy_verified':False,'public_reuse_approved':False,'confirmed_90_day_retention':False}
output={'summary':summary,'themes':themes,'group_dispositions':dispositions,'assignment_audit':audit,'source_hashes':{**p['source_hashes'],'UC_V52_Targeted_Theme_Assignment_Prepared.json':sha('UC_V52_Targeted_Theme_Assignment_Prepared.json')},'limitations':['Primary assignment only; multi-concept signals may lose nuance.','Counts are unique review IDs, not unique customers or bookings.','Legacy record-level signals are excluded from theme counts.','Original and secondary evidence are not pooled.','Private inventory; labels and evidence require further review before public reuse.']}
path=root/'UC_V52_Final_Theme_Inventory.json'; tmp=path.with_suffix('.tmp'); fd=os.open(tmp,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
with os.fdopen(fd,'w') as f: json.dump(output,f,ensure_ascii=False,indent=2)
tmp.chmod(0o600); tmp.replace(path)
print(json.dumps(summary,indent=2)); print('\nSaved:',path)
