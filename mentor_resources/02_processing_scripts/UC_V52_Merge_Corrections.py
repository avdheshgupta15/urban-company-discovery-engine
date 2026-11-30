import json
import copy
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

root = Path.home() / '.n8n-files'

def load(path):
    obj = json.loads(path.read_text())
    if isinstance(obj, list):
        assert len(obj) == 1
        obj = obj[0]
    return obj

base = load(root / 'UC_V5_Reconciled_Scale_2487.json')
queue = load(root / 'UC_V5_Targeted_Correction_Queue.json')
prepared = load(root / 'UC_V52_Correction_Prepared.json')
records = copy.deepcopy(base['records'])
by_id = {r['review_id']: r for r in records}
assert len(records) == len(by_id) == 2487
fields = set(records[0]['fields'])
assert len(fields) == 16
assert len(queue['tasks']) == 816
assert not prepared['held_records']
expected = {}
for t in queue['tasks']:
    rid = t['review_id']
    assert rid in by_id and rid not in expected
    assert t['review_text'] == by_id[rid]['review_text']
    fs = [x['field'] for x in t['requested_fields']]
    assert len(fs) == len(set(fs)) and set(fs) <= fields
    for x in t['requested_fields']:
        assert x['current_prediction'] == by_id[rid]['fields'][x['field']]
    expected[rid] = set(fs)
assert sum(map(len, expected.values())) == 2754
plan = {b['correction_batch_id']: b['records'] for b in prepared['batches']}
assert len(plan) == 82 and set(plan) == set(range(1, 83))
paths = list(root.glob('UC_V52_Correction_Cache_*.json'))
checkpoints = {}
for p in paths:
    c = load(p)
    if c['scope'] == 'V52_CORRECTION_SEED':
        continue
    assert c['scope'] == 'V52_CORRECTION_CHECKPOINT'
    assert c['prompt_version'] == '5.2' and c['structural_pass'] is True
    bid = c['batch_id']
    assert bid in plan and bid not in checkpoints
    assert p.name == f'UC_V52_Correction_Cache_{bid}.json'
    assert c['inputs'] == plan[bid], f'Checkpoint input mismatch: {bid}'
    checkpoints[bid] = c
assert set(checkpoints) == set(plan)
labels = {'unknown','repeat_reported_timing_unknown','repeat_reported_timing_known','positive_repeat_intention','non_repeat_intention','alternative_provider_reported'}
seen = set()
responses = set()
audit = []
quarantine = []
transitions = Counter()
counts = Counter()
usage = Counter()
zero_recovered = 0
original_known = sum(x['value'] != 'unknown' for r in records for x in r['fields'].values())
assert original_known == 5110
for bid, c in sorted(checkpoints.items()):
    api_id = c['api_response_id']
    assert api_id not in responses
    responses.add(api_id)
    inp = {r['review_id']: r for r in c['inputs']}
    pred = c['parsed_response']['records']
    assert len(inp) == len(pred) == len(c['inputs'])
    assert {r['review_id'] for r in pred} == set(inp)
    q = {(e['review_id'],e['field']):e for e in c['reconciliation_ledger']}
    assert len(q) == len(c['reconciliation_ledger']) == c['quarantined_fields']
    used_q = set()
    batch = Counter()
    for item in pred:
        rid = item['review_id']
        assert rid in expected and rid not in seen
        seen.add(rid)
        r = by_id[rid]
        text = inp[rid]['review_text']
        assert set(item['fields']) == expected[rid] == set(inp[rid]['requested_fields'])
        r['correction_screened_text'] = text
        r['correction_batch_id'] = bid
        r['correction_api_response_id'] = api_id
        r['field_evidence_sources'] = {}
        for f, x in item['fields'].items():
            old = copy.deepcopy(r['fields'][f])
            new = {'value':x['value'],'evidence':x['evidence']}
            assert isinstance(new['value'],str) and new['value'].strip()
            if f == 'repeat_status':
                assert new['value'] in labels
            if new['value'] == 'unknown':
                assert new['evidence'] is None
                batch['unknown'] += 1
            else:
                assert isinstance(new['evidence'],str) and new['evidence'].strip() and new['evidence'] in text
                batch['known'] += 1
            status = x['validation_status']
            if status == 'QUARANTINED':
                assert (rid,f) in q and new['value'] == 'unknown'
                used_q.add((rid,f))
                quarantine.append({**q[(rid,f)],'batch_id':bid,'api_response_id':api_id})
                action = 'QUARANTINED_EXCLUDED_FROM_DRAFT'
            else:
                assert status == 'PASSED' and (rid,f) not in q
                if old == new:
                    action = 'UNCHANGED'
                elif old['value'] == 'unknown':
                    action = 'UNKNOWN_TO_KNOWN'
                elif new['value'] == 'unknown':
                    action = 'KNOWN_TO_UNKNOWN'
                else:
                    action = 'KNOWN_TO_REVISED_KNOWN'
            transitions[action] += 1
            if bid <= 11 and new['value'] != 'unknown':
                zero_recovered += 1
            r['fields'][f] = new
            r['field_evidence_sources'][f] = 'correction_screened_text'
            audit.append({'review_id':rid,'field':f,'original_prediction':old,'draft_prediction':new,'action':action,'validation_status':status,'batch_id':bid,'api_response_id':api_id,'semantic_accuracy_verified':False})
    assert used_q == set(q)
    assert batch['known'] == c['known_fields'] and batch['unknown'] == c['unknown_fields']
    assert sum(batch.values()) == c['requested_fields']
    counts.update(batch)
    u = c['usage']
    usage['prompt_tokens'] += u['prompt_tokens']
    usage['completion_tokens'] += u['completion_tokens']
    usage['cached_prompt_tokens'] += (u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
assert seen == set(expected)
assert len(audit) == 2754 and len(quarantine) == 170
assert counts['known'] == 930 and counts['unknown'] == 1824
base_map = {r['review_id']:r for r in base['records']}
coverage = Counter()
repeat = Counter()
zero = 0
untargeted = 0
for r in records:
    rid = r['review_id']
    assert set(r['fields']) == fields
    n = 0
    for f,x in r['fields'].items():
        if f not in expected.get(rid,set()):
            assert x == base_map[rid]['fields'][f]
            untargeted += 1
        text = r.get('correction_screened_text') if f in r.get('field_evidence_sources',{}) else r['review_text']
        if x['value'] == 'unknown':
            assert x['evidence'] is None
        else:
            assert isinstance(x['evidence'],str) and x['evidence'].strip() and x['evidence'] in text
            coverage[f] += 1
            n += 1
    r['known_fields'] = n
    r['unknown_fields'] = 16-n
    r['semantic_accuracy_verified'] = False
    r['reconciliation_required'] = r.get('reconciliation_required',False) or rid in expected
    zero += int(n == 0)
    repeat[r['fields']['repeat_status']['value']] += 1
assert untargeted == 37038
known = sum(coverage.values())
old_targeted_known = sum(a['original_prediction']['value'] != 'unknown' for a in audit)
assert known == original_known - old_targeted_known + counts['known']
pt,ct,cache = (usage[k] for k in ('prompt_tokens','completion_tokens','cached_prompt_tokens'))
summary = {'scope':'V52_MERGED_EXPLORATORY_DRAFT','created_at':datetime.now(timezone.utc).isoformat(),'total_reviews':len(records),'correction_checkpoints':len(checkpoints),'unique_correction_api_response_ids':len(responses),'targeted_reviews':len(seen),'targeted_fields':len(audit),'untargeted_fields_preserved':untargeted,'total_fields':39792,'original_known_fields':original_known,'original_targeted_known_fields':old_targeted_known,'correction_known_fields':counts['known'],'correction_unknown_fields':counts['unknown'],'quarantined_correction_fields':len(quarantine),'merge_transitions':dict(transitions),'merged_known_fields':known,'merged_unknown_fields':39792-known,'net_known_field_change':known-original_known,'known_field_coverage_percent':round(known/39792*100,2),'zero_signal_batch_known_fields_recovered':zero_recovered,'reviews_without_known_fields':zero,'repeat_status_distribution':dict(repeat),'dimension_coverage':{f:{'known':coverage[f],'unknown':2487-coverage[f]} for f in sorted(fields)},'correction_prompt_tokens':pt,'correction_completion_tokens':ct,'correction_cached_prompt_tokens':cache,'correction_total_tokens':pt+ct,'estimated_correction_checkpoint_api_cost_usd':round(((pt-cache)*2+cache*.5+ct*8)/1e6,4),'additional_api_calls':0,'original_dataset_modified':False,'semantic_accuracy_verified':False,'independent_accuracy_evaluation_completed':False,'fully_anonymized':False,'confirmed_90_day_retention':False,'source_permission_established':False,'public_reuse_approved':False}
output = {'summary':summary,'records':records,'merge_audit':audit,'correction_quarantine':quarantine,'original_pending_ledger':base['pending_ledger'],'original_semantic_risk_flags':base['semantic_risk_flags']}
target = root / 'UC_V52_Merged_Scale_2487.json'
tmp = target.with_suffix('.tmp')
tmp.write_text(json.dumps(output,ensure_ascii=False,indent=2))
tmp.chmod(0o600)
tmp.replace(target)
print(json.dumps(summary,indent=2))
print('\nSaved:',target)
