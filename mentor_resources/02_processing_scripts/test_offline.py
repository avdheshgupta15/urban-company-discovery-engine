"""Mock integration test; no OpenAI calls; run from any machine with baseline registry/inventory."""
import json,tempfile,sys,hashlib
from pathlib import Path
from uc_master import Engine,FIELDS,load
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'.n8n-files'
with tempfile.TemporaryDirectory() as d:
 e=Engine.__new__(Engine); e.store=Path(d); e.registry=load(root/'UC_V52_Master_Registry.json'); e.inventory=load(root/'UC_V52_Final_Theme_Inventory.json'); e.research=load(root/'UC_V52_Research_Insights_Report.json'); e.opps=load(root/'UC_V52_Opportunity_Report.json'); e.themes={t['global_theme_id']:t for t in e.inventory['themes'] if not t['screening_held']}; e.tax=[{'id':k,'dimension':t['dimension'],'label':t['label'],'description':t['description']} for k,t in e.themes.items()]; e.nlp=lambda t:type('Doc',(),{'ents':[]})(); e.usage=[]
 assert len({x['review_id'] for x in e.registry['records']})==3505
 baseline=load(root/'UC_Provenance_Enriched_Dataset_V5.json')['records']; original=next(r for r in baseline if r['Source']=='Apple App Store' and r['Original_Source_ID']); new={'source':'Apple App Store','source_id':'TEST_ONLY_OFFLINE_MOCK','review_text':'Fictional test: I need faster customer support.'}; updated=dict(original,Processing_Text='Fictional changed content'); missing=dict(new,source_id=''); conflict=dict(new,review_text='Different fictional version')
 def data(rows): return json.dumps(rows).encode()
 p=e.run(data([original,updated,missing]),'test.json',True); assert p['dispositions']=={'CONFLICTING_UPLOAD_VERSIONS_HOLD':2,'MISSING_SOURCE_ID_HOLD':1}; assert e.run(data([original]),'test.json',True)['dispositions']=={'UNCHANGED_DUPLICATE':1}; assert e.run(data([updated]),'test.json',True)['dispositions']=={'UPDATED_SOURCE_ID_HOLD':1}; assert e.run(data([new,conflict]),'test.json',True)['new_records']==0
 tid=next(k for k,t in e.themes.items() if t['dimension']=='unmet_need' and t['support_by_class']['ORIGINAL_FIELD']['unique_reviews']>=5)
 def mock(stage,prompt,payload,schema,max_tokens):
  if stage=='uc_incremental_extract': return {'records':[{'review_id':r['review_id'],'fields':[{'field':f,'value':'faster customer support' if f=='unmet_need' else 'unknown','evidence':'faster customer support' if f=='unmet_need' else None} for f in FIELDS]} for r in payload]}
  if stage=='uc_incremental_assign': return {'assignments':[{'signal_id':s['signal_id'],'theme_id':tid,'candidate_label':''} for s in payload['signals']]}
  return {'questions':[{'id':q['id'],'status':'INSUFFICIENT','answer':'Mock only','theme_ids':[],'limitation':'Mock only'} for q in payload['prior_questions']],'opportunities':[{'title':'Mock','track':'RETENTION_EXPERIMENT','theme_ids':[tid],'intervention':'Mock','experiment':'Mock','guardrails':[],'relevance':2,'impact':2,'feasibility':2,'limitation':'Mock'}]}
 e.call=mock; assert e.run(data([new]),'test.json',True)['new_records']==1; result=e.run(data([new]),'test.json'); assert result['total_records']==3506 and result['known_fields']==1 and result['research_questions']==12; assert e.run(data([new]),'test.json')['dispositions']=={'UNCHANGED_DUPLICATE':1}; print('PASS: registry, unchanged duplicate, updated review hold, missing ID, conflicting input versions, preview, mocked extraction/assignment/synthesis, atomic run and duplicate rerun; zero live API calls')
