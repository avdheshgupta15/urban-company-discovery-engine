#!/usr/bin/env python3
"""Offline historical registry bootstrap. Never modifies baseline inputs."""
import hashlib, json, os, re, tempfile, unicodedata
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
ROOT=Path.home()/'.n8n-files'
NAMES=['UC_Provenance_Enriched_Dataset_V5.json','UC_V52_Final_Discovery_3505.json','UC_V52_Final_Theme_Inventory.json','UC_V52_Research_Insights_Report.json','UC_V52_Opportunity_Report.json']
MISSING={'','unknown','nan','none','null','not available','n/a','na'}
def require(ok,message):
    if not ok: raise ValueError(message)
def digest(b): return hashlib.sha256(b).hexdigest()
def normalize(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',s)).strip().casefold()
def index(rows,key):
    out={r[key]:r for r in rows}; require(len(out)==len(rows),'Duplicate '+key); return out
def build(root):
    docs={}; hashes={}
    for name in NAMES:
        raw=(root/name).read_bytes(); hashes[name]=digest(raw); docs[name]=json.loads(raw)
    m,d,t,r,o=[docs[n] for n in NAMES]
    master=index(m['records'],'Review_ID'); final=index(d['records'],'review_id')
    require(len(master)==3505 and set(master)==set(final),'Historical record IDs differ')
    require(d['summary']['scope']=='V52_FINAL_DISCOVERY_RESEARCH_PRIVATE' and d['summary']['ai_processed_records']==3485,'Final discovery baseline mismatch')
    require(t['summary']['scope']=='V52_FINAL_THEME_INVENTORY_PRIVATE' and t['summary']['populated_themes']==224,'Theme baseline mismatch')
    require(r['summary']['scope']=='V52_RESEARCH_INSIGHTS_COMPLETE' and o['summary']['scope']=='V52_OPPORTUNITY_DISCOVERY_COMPLETE','Report scope mismatch')
    require(o['research_response_id']==r['summary']['api_response_id'],'Opportunity lineage mismatch')
    for report in (r,o):
        for name in (NAMES[1],NAMES[2]): require(report['source_hashes'][name]==hashes[name],'Source hash mismatch: '+name)
    require(o['summary']['retained_opportunities']==8 and r['summary']['questions']==12,'Report counts mismatch')
    themes=index(t['themes'],'global_theme_id'); require(len(themes)==225,'Taxonomy count mismatch')
    for theme in themes.values():
        for ids in theme['review_ids_by_class'].values(): require(set(ids)<=set(master),'Unknown theme review ID')
    records=[]; by_source=defaultdict(list); by_text=defaultdict(list)
    for rid,mr in sorted(master.items()):
        fr=final[rid]; source=mr['Source']; text=mr['Processing_Text']; sid=mr.get('Original_Source_ID','')
        require(isinstance(source,str) and isinstance(text,str) and isinstance(sid,str),'Invalid registry field type')
        sid=sid.strip(); sid=None if sid.casefold() in MISSING else sid
        th=digest(normalize(text).encode()) if normalize(text) else None
        sk=digest((normalize(source)+'\0'+sid).encode()) if sid else None
        record={'review_id':rid,'source':source,'source_identity_sha256':sk,'normalized_text_sha256':th,'text_type':mr['Text_Type'],'research_status':fr['research_status'],'historical_baseline':True,'semantic_accuracy_verified':False,'public_reuse_approved':False}
        records.append(record)
        if sk: by_source[sk].append(rid)
        if th: by_text[th].append(rid)
    status=Counter(x['research_status'] for x in records)
    require(status=={'EXPLORATORY_FIELD_EVIDENCE':3277,'LEGACY_EXPLORATORY_RECORD_EVIDENCE':86,'PRIVACY_HOLD_AFTER_EXTRACTION':1,'PRIVACY_HOLD_NOT_EXTRACTED':20,'EXPLORATORY_SECONDARY_PARAPHRASE':121},'Historical disposition mismatch')
    summary={'scope':'V52_MASTER_REGISTRY_INITIALIZED','historical_records':len(records),'source_identity_available':sum(bool(x['source_identity_sha256']) for x in records),'source_identity_missing':sum(not x['source_identity_sha256'] for x in records),'ambiguous_source_identity_groups':sum(len(v)>1 for v in by_source.values()),'normalized_text_duplicate_groups':sum(len(v)>1 for v in by_text.values()),'records_without_text_fingerprint':sum(not x['normalized_text_sha256'] for x in records),'dispositions':dict(status),'taxonomy_entries':len(themes),'additional_api_calls':0,'public_reuse_approved':False}
    return {'summary':summary,'created_at':datetime.now(timezone.utc).isoformat(),'source_hashes':hashes,'fingerprint_version':'nfkc-casefold-whitespace-v1','records':records,'source_identity_index':dict(by_source),'text_index':dict(by_text),'incremental_runs':[]}
def main():
    target=ROOT/'UC_V52_Master_Registry.json'
    registry=build(ROOT)
    if target.exists():
        existing=json.loads(target.read_text()); require(existing.get('source_hashes')==registry['source_hashes'],'Existing registry baseline differs; no overwrite')
        print(json.dumps({'scope':'V52_MASTER_REGISTRY_ALREADY_EXISTS','historical_records':existing['summary']['historical_records'],'additional_api_calls':0},indent=2)); return
    fd,tmp=tempfile.mkstemp(prefix='.uc_registry_',dir=ROOT)
    try:
        with os.fdopen(fd,'w') as f: json.dump(registry,f,ensure_ascii=False,indent=2); f.flush(); os.fsync(f.fileno())
        os.link(tmp,target) # fails safely if registry already exists
    finally: os.unlink(tmp)
    print(json.dumps(registry['summary'],indent=2)); print('Saved:',target)
if __name__=='__main__': main()
