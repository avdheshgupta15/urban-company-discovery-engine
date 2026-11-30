#!/usr/bin/env python3
"""Offline aggregate research package; no external calls or raw review text in payload."""
import json, hashlib, os, re
from pathlib import Path
from collections import Counter, defaultdict
import spacy
root=Path.home()/'.n8n-files'
def load(n): return json.loads((root/n).read_text())
def sha(n): return hashlib.sha256((root/n).read_bytes()).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
fn='UC_V52_Final_Theme_Inventory.json'; pn='UC_V52_Theme_Discovery_Prepared.json'; mn='UC_V52_Final_Discovery_3505.json'
t=load(fn); p=load(pn); m=load(mn)
require(t['summary']['scope']=='V52_FINAL_THEME_INVENTORY_PRIVATE','Unexpected theme inventory')
for name,h in t['source_hashes'].items(): require(sha(name)==h,'Source hash mismatch: '+name)
require(p['summary']['source_sha256']==sha(mn),'Master hash mismatch')
rows={r['review_id']:r for r in m['records']}; sig={s['signal_id']:s for s in p['signal_inventory']}
require(len(rows)==3505 and len(sig)==8620,'Unexpected source counts')
classes=['ORIGINAL_FIELD','SECONDARY_PARAPHRASE']; cohorts={c:set() for c in classes}
for r in p['record_dispositions']:
    if r['evidence_class'] in cohorts: cohorts[r['evidence_class']].add(r['review_id'])
require([len(cohorts[c]) for c in classes]==[3277,121],'Cohort mismatch')
nlp=spacy.load('en_core_web_sm'); redactions=Counter()
protected={'urban company','urban clap','uc','instahelp','whatsapp','google','apple','reddit','youtube','linkedin'}
def screen(s):
    s=str(s)
    for pat in [r'https?://\S+|www\.\S+',r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b',r'(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)',r'\b\d{6,}\b',r'\b(?:flat|house|plot|room)\s*(?:no\.?|#)?\s*\d+']:
        s,n=re.subn(pat,'[REDACTED]',s,flags=re.I); redactions['REGEX']+=n
    for e in reversed(list(nlp(s).ents)):
        if e.label_ in {'PERSON','GPE','LOC','FAC'} and e.text.casefold() not in protected and 'REDACTED' not in e.text:
            s=s[:e.start_char]+'[REDACTED]'+s[e.end_char:]; redactions[e.label_]+=1
    return s
# Small cells are omitted from external analytics, not interpreted as zero.
MIN=5
def counts(counter): return {str(k):v for k,v in sorted(counter.items(),key=lambda kv:str(kv[0])) if v>=MIN}
repeat={rid:rows[rid]['fields']['repeat_status']['value'] for c in classes for rid in cohorts[c]}
repeat_den={c:counts(Counter(repeat[r] for r in cohorts[c])) for c in classes}
# Derive category and household from assigned themes, not from inferred raw metadata.
bydim=defaultdict(dict)
for th in t['themes']:
    for c in classes:
        for rid in th['review_ids_by_class'][c]:
            require(rid in cohorts[c],'Theme review cohort mismatch')
            key=(c,th['dimension']); require(rid not in bydim[key],'Multiple primary themes for dimension/review')
            bydim[key][rid]=th['global_theme_id']
external=[]; excluded=[]; local=[]; all_seen=set(); included_ids=set()
for th in t['themes']:
    ids=th['signal_ids']; require(len(ids)==len(set(ids)) and not all_seen.intersection(ids),'Duplicate signal assignment'); all_seen.update(ids)
    if not ids: continue
    code=th['global_theme_id']; label=screen(th['label']); desc=screen(th['description'])
    support={}; detail={}
    for c in classes:
        rr={sig[i]['review_id'] for i in ids if sig[i]['evidence_class']==c}
        require(rr==set(th['review_ids_by_class'][c]) and len(rr)==th['support_by_class'][c]['unique_reviews'],'Theme support mismatch')
        support[c]={'unique_reviews':len(rr),'repeat_status':dict(Counter(repeat[r] for r in rr))}
        detail[c]={'unique_reviews':len(rr),'repeat_status':counts(Counter(repeat[r] for r in rr)), 'previous_service_theme':counts(Counter(bydim[(c,'previous_service')].get(r,'UNKNOWN') for r in rr)), 'source':counts(Counter(str(rows[r].get('source') or 'UNKNOWN') for r in rr))} if len(rr)>=MIN else {'unique_reviews':None,'suppressed_small_cell':True}
    local.append({'theme_id':code,'dimension':th['dimension'],'support':support})
    if th.get('screening_held') or not re.search(r'[A-Za-z]{2,}',label.replace('[REDACTED]','')) or re.search(r'\b(?:aadhaar|passport|password|otp|bank account|my name is)\b',label+' '+desc,re.I):
        excluded.append({'theme_id':code,'reason':'LABEL_SCREENING'}); continue
    if max(x['unique_reviews'] for x in support.values())<MIN:
        excluded.append({'theme_id':code,'reason':'SMALL_SUPPORT'}); continue
    included_ids.add(code); external.append({'theme_id':code,'dimension':th['dimension'],'label':label,'description':desc,'support':detail})
require(len(all_seen)==8464 and len(local)==224,'Assigned signal/theme totals mismatch')
# Do not expose cross-reference codes for excluded small themes.
for th in external:
    for c in classes:
        d=th['support'][c]
        if 'previous_service_theme' in d: d['previous_service_theme']={k:v for k,v in d['previous_service_theme'].items() if k=='UNKNOWN' or k in included_ids}
questions=[('RQ01','Post-service expectations after completed booking'),('RQ02','Need triggers'),('RQ03','Need timing'),('RQ04','Same or cross-category subsequent needs; only co-occurrence, not verified sequence'),('RQ05','Reasons for actual or intended repeat'),('RQ06','Barriers to repeat'),('RQ07','Alternative providers and off-app actions'),('RQ08','Differences by reported repeat-status segment'),('RQ09','Service category and city differences'),('RQ10','Household type and acquisition channel differences'),('RQ11','Recurring unmet needs'),('RQ12','Public-review bias, silent non-returners, and research gaps')]
meta={'cohort_denominators':{c:len(cohorts[c]) for c in classes},'repeat_status_denominators':repeat_den,'theme_inventory':t['summary'],'small_cell_threshold':MIN,'suppressed_cells_are_not_zero':True,'legacy_pilot_excluded_from_theme_analytics':86,'held_records':21,'city_comparison_supported':False,'household_acquisition_segment_cross_tabs_available':False,'actual_90_day_retention_available':False,'semantic_accuracy_verified':False,'secondary_provenance':{'pending':106,'unable_to_verify':6,'source_text_supported':9},'sampling_notes':['App-store reviews are nonrepresentative and source/date sampling differs.','Silent non-returners are not observable.','Review IDs are not customer or booking IDs.','Theme assignments are exploratory and can contain semantic errors.','No raw review excerpts are in this payload.','Previous service co-occurrence uses AI-classified themes, not verified service transactions.']}
# Only fixed source names from known inventory are allowed in the payload.
allowed_sources=set(p['summary']['source_counts_by_class']['ORIGINAL_FIELD'])|set(p['summary']['source_counts_by_class']['SECONDARY_PARAPHRASE'])
for th in external:
    for c in classes:
        if 'source' in th['support'][c]: th['support'][c]['source']={k:v for k,v in th['support'][c]['source'].items() if k in allowed_sources}
payload={'research_questions':[{'id':k,'question':q} for k,q in questions],'metadata':meta,'themes':external}
summary={'scope':'V52_RESEARCH_INSIGHT_PAYLOAD_PREPARED','model':'gpt-4.1','total_populated_themes':len(local),'themes_in_payload':len(external),'themes_excluded':len(excluded),'excluded_reasons':dict(Counter(x['reason'] for x in excluded)),'redactions':dict(redactions),'questions':12,'planned_api_calls':1,'payload_characters':len(json.dumps(payload,ensure_ascii=False)),'additional_api_calls':0,'automated_screening_only':True,'semantic_accuracy_verified':False,'public_reuse_approved':False}
output={'summary':summary,'payload':payload,'local_exclusion_ledger':excluded,'local_support_inventory':local,'source_hashes':{n:sha(n) for n in [fn,pn,mn]}}
path=root/'UC_V52_Research_Insights_Prepared.json'; tmp=path.with_suffix('.tmp'); fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as f: json.dump(output,f,ensure_ascii=False,indent=2)
tmp.chmod(0o600); tmp.replace(path)
print(json.dumps(summary,indent=2)); print('\nSaved:',path)
