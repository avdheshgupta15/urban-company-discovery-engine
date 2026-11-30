"""New fictional integration test; no network or historical data."""
import json, tempfile, socket
from pathlib import Path
from uc_master import Engine, FIELDS, norm, sha, save, load

def blocked(*a, **k):
    raise RuntimeError('Network disabled in demo')
socket.socket.connect = blocked
socket.socket.connect_ex = blocked
socket.create_connection = blocked

def row(i, text):
    return dict(source='synthetic_demo', source_id=i, review_text=text)

def data(rows): return json.dumps(rows).encode()

with tempfile.TemporaryDirectory(prefix='uc_fictional_') as d:
    root=Path(d)
    originals=[row('BASE_'+str(i), 'Fictional support request number '+str(i)) for i in range(1,6)]
    records=[dict(review_id=r['source_id'], source_identity_sha256=sha(norm(r['source'])+'\0'+r['source_id']), normalized_text_sha256=sha(norm(r['review_text']))) for r in originals]
    tid='SYN_THEME_SUPPORT'
    inventory={'themes':[dict(global_theme_id=tid, screening_held=False, dimension='unmet_need', label='Fictional support need', description='Fictional demand for faster support', support_by_class={'ORIGINAL_FIELD':{'unique_reviews':5},'SECONDARY_PARAPHRASE':{'unique_reviews':0}})]}
    research={'questions':{'RQ%02d'%i:{'status':'INSUFFICIENT','findings':[]} for i in range(1,13)}}
    opps={'opportunities':[]}
    fixtures={'UC_V52_Final_Theme_Inventory.json':inventory,'UC_V52_Research_Insights_Report.json':research,'UC_V52_Opportunity_Report.json':opps}
    for name, value in fixtures.items(): save(root/name,value)
    save(root/'UC_V52_Master_Registry.json',dict(fingerprint_version='nfkc-casefold-whitespace-v1',records=records,source_hashes={name:sha((root/name).read_bytes()) for name in fixtures}))
    e=Engine(root,'MOCK_ONLY',lambda t:type('Doc',(),{'ents':[]})())
    stages=[]
    def mock(stage,prompt,payload,schema,max_tokens):
        stages.append(stage)
        if stage=='uc_incremental_extract_fixed':
            return {'records':{r['review_id']:{f:{'value':'faster customer support' if f=='unmet_need' else 'unknown','evidence':'faster customer support' if f=='unmet_need' else None} for f in FIELDS} for r in payload}}
        if stage=='uc_incremental_assign':
            return {'assignments':[dict(signal_id=s['signal_id'],theme_id=tid,candidate_label='') for s in payload['signals']]}
        if stage=='uc_incremental_synthesis':
            return {'questions':[dict(id=q['id'],status='INSUFFICIENT',answer='Mock only',theme_ids=[],limitation='Fictional') for q in payload['prior_questions']], 'opportunities':[dict(title='Mock support idea',track='RETENTION_EXPERIMENT',theme_ids=[tid],intervention='Mock',experiment='Mock',guardrails=[],relevance=2,impact=2,feasibility=2,limitation='Fictional')]}
        raise AssertionError(stage)
    e.call=mock
    original=originals[0]; updated=dict(original,review_text='Changed fictional text'); new=row('NEW_1','Fictional test: I need faster customer support.')
    def preview(rows): return e.run(data(rows),'test.json',True)
    assert preview([original])['dispositions']=={'UNCHANGED_DUPLICATE':1}
    assert preview([updated])['dispositions']=={'UPDATED_SOURCE_ID_HOLD':1}
    assert preview([original,updated])['dispositions']=={'CONFLICTING_UPLOAD_VERSIONS_HOLD':2}
    assert preview([row('',new['review_text'])])['dispositions']=={'MISSING_SOURCE_ID_HOLD':1}
    assert preview([row('COPY',original['review_text'])])['dispositions']=={'REPEATED_TEXT_HOLD':1}
    assert preview([row('HOLD','Fictional password example')])['dispositions']=={'PRIVACY_HOLD':1}
    assert preview([new])['new_records']==1 and not stages
    result=e.run(data([new]),'test.json')
    assert result['total_records']==6 and result['known_fields']==1 and result['research_questions']==12 and result['api_calls']==0
    assert stages==['uc_incremental_extract_fixed','uc_incremental_assign','uc_incremental_synthesis']
    assert len(list((e.store/'runs').glob('*.json')))==1
    assert e.run(data([new]),'test.json')['dispositions']=={'UNCHANGED_DUPLICATE':1}
    assert len(stages)==3
    print('PASS: fictional baseline, duplicate and conflict checks, privacy hold, preview, mocked extraction, assignment, synthesis, commit and duplicate rerun. Zero live API calls.')
