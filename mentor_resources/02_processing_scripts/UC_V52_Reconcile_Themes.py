#!/usr/bin/env python3
"""Private offline checkpoint reconciliation. No network calls."""
import json, hashlib, os, re
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, timezone

def require(ok, message):
    if not ok: raise ValueError(message)

def norm(s): return re.sub(r'\s+', ' ', s.strip()).casefold()

def reconcile(batch, raw):
    ids={g[0] for g in batch['groups']}
    memberships=defaultdict(set); candidates={}; audit=[]
    for i,t in enumerate(raw['themes'],1):
        tid=f"BT_{batch['batch_id']:03d}_{i:03d}"
        require(isinstance(t['label'],str) and t['label'].strip() and isinstance(t['description'],str) and t['description'].strip(), 'Invalid theme text')
        key=(batch['dimension'],batch['evidence_class'],norm(t['label']),norm(t['description']))
        candidates[tid]=(key,t['label'],t['description'])
        seen=set()
        for gid in t['group_ids']:
            if gid not in ids: audit.append((gid,'INVALID_GROUP_REFERENCE')); continue
            if gid in seen: audit.append((gid,'DUPLICATE_WITHIN_THEME')); continue
            seen.add(gid); memberships[gid].add(tid)
    assignments={}; unresolved=[]; recovered=[]
    for gid in sorted(ids):
        members=sorted(memberships[gid]); keys={candidates[t][0] for t in members}
        if len(members)==1: assignments[gid]=members[0]
        elif len(keys)==1:
            assignments[gid]=members[0]; recovered.append({'group_id':gid,'candidate_theme_ids':members,'reason':'IDENTICAL_NORMALIZED_THEME_LABEL_AND_DESCRIPTION'})
        else: unresolved.append({'group_id':gid,'candidate_theme_ids':members,'reason':'MISSING_ASSIGNMENT' if not members else 'AMBIGUOUS_CROSS_THEME_ASSIGNMENT'})
    return candidates, assignments, unresolved, recovered, audit, memberships

def main(root):
    inv_raw=(root/'UC_V52_Theme_Discovery_Prepared.json').read_bytes(); inv=json.loads(inv_raw)
    p=json.loads((root/'UC_V52_OpenAI_Themes_Prepared.json').read_text()); s=p['summary']
    require(s['source_sha256']==hashlib.sha256(inv_raw).hexdigest(),'Inventory hash mismatch')
    groups={g['group_id']:g for g in inv['value_groups']}; signals={x['signal_id']:x for x in inv['signal_inventory']}
    require(len(groups)==6820 and len(signals)==8620,'Inventory totals mismatch')
    all_signal_ids=[sid for g in groups.values() for sid in g['signal_ids']]
    require(len(all_signal_ids)==len(set(all_signal_ids))==len(signals) and set(all_signal_ids)==set(signals),'Signal inventory mismatch')
    for g in groups.values():
        require(len(g['signal_ids'])==g['signal_count'] and all(signals[x]['dimension']==g['dimension'] and signals[x]['evidence_class']==g['evidence_class'] for x in g['signal_ids']),'Group metadata mismatch')
    held={g['group_id'] for g in p['held_groups']}; batch_ids=[g[0] for b in p['batches'] for g in b['groups']]
    require(len(batch_ids)==len(set(batch_ids))==6807 and not held.intersection(batch_ids) and set(batch_ids)|held==set(groups),'Prepared group coverage mismatch')
    cache={}
    for path in root.glob('UC_V52_Themes_Cache_*.json'):
        c=json.loads(path.read_text())
        if c['scope']=='V52_THEME_SEED': continue
        require(c['scope']=='V52_THEME_CHECKPOINT' and c['structural_pass'] is True and c['batch_id'] not in cache,'Invalid or duplicate checkpoint')
        cache[c['batch_id']]=c
    require(set(cache)=={b['batch_id'] for b in p['batches']} and len(cache)==68,'Missing or unexpected checkpoints')
    themes={}; unresolved=[]; recovered=[]; audit=Counter(); before=Counter(); bydim=defaultdict(Counter); api=set(); usage=Counter()
    for b in p['batches']:
        c=cache[b['batch_id']]; a=c['raw_api_response']
        require(c['inputs']==b and c['prompt']==p['prompt'] and c['source_sha256']==s['source_sha256'],'Stale checkpoint '+str(b['batch_id']))
        require(a['id']==c['api_response_id'] and a['id'] not in api and a['choices'][0]['finish_reason']=='stop' and re.fullmatch(r'gpt-4\.1(?:-\d{4}-\d{2}-\d{2})?',a['model']) and not a['choices'][0]['message'].get('refusal'),'Invalid API response')
        api.add(a['id']); usage.update({k:a['usage'][k] for k in ('prompt_tokens','completion_tokens')})
        candidates, assigned, pending, restored, events, memberships=reconcile(b,json.loads(a['choices'][0]['message']['content']))
        raw_unique={gid for gid,m in memberships.items() if len(m)==1}
        saved=[gid for t in c['parsed_response']['themes'] for gid in t['group_ids']]
        require(len(saved)==len(set(saved)) and set(saved)==raw_unique,'Saved assignment mismatch '+str(b['batch_id']))
        before.update({'assigned':len(raw_unique),'unresolved':len(b['groups'])-len(raw_unique),'themes':len(c['parsed_response']['themes'])})
        audit.update(reason for _,reason in events)
        audit.update(x['reason'] for x in pending+restored if x['reason']!='IDENTICAL_NORMALIZED_THEME_LABEL_AND_DESCRIPTION')
        audit['IDENTICAL_THEME_RECOVERY']+=len(restored)
        for x in pending+restored:
            x.update({'batch_id':b['batch_id'],'dimension':b['dimension'],'evidence_class':b['evidence_class']})
        unresolved.extend(pending); recovered.extend(restored)
        dimkey=b['evidence_class']+':'+b['dimension']; bydim[dimkey].update({'assigned':len(assigned),'unresolved':len(pending)})
        for gid,tid in assigned.items():
            key,label,description=candidates[tid]
            t=themes.setdefault(key,{'dimension':key[0],'evidence_class':key[1],'label':label,'description':description,'group_ids':[],'source_theme_ids':set()})
            t['group_ids'].append(gid); t['source_theme_ids'].update(memberships[gid])
    require(before=={'assigned':4853,'unresolved':1954,'themes':534},'Unexpected original assignment totals')
    out=[]
    for i,(key,t) in enumerate(sorted(themes.items()),1):
        t['theme_id']=f'ET_{i:04d}'; t['source_theme_ids']=sorted(t['source_theme_ids']); t['group_ids'].sort()
        ss=[signals[sid] for gid in t['group_ids'] for sid in groups[gid]['signal_ids']]
        t['signal_count']=len(ss); t['review_ids']=sorted({x['review_id'] for x in ss}); t['unique_review_count']=len(t['review_ids']); out.append(t)
    assigned_ids=[gid for t in out for gid in t['group_ids']]; pending_ids=[x['group_id'] for x in unresolved]
    require(len(assigned_ids+pending_ids)==len(set(assigned_ids+pending_ids))==6807 and set(assigned_ids+pending_ids)==set(batch_ids),'Final assignment accounting mismatch')
    for x in unresolved: x['signal_count']=groups[x['group_id']]['signal_count']
    summary={'scope':'V52_OFFLINE_THEME_RECONCILIATION_PRIVATE','created_at':datetime.now(timezone.utc).isoformat(),'checkpoint_count':len(cache),'original_candidate_themes':before['themes'],'original_assigned_groups':before['assigned'],'original_unresolved_groups':before['unresolved'],'exact_theme_groups_after_merge':len(out),'deterministically_recovered_groups':len(recovered),'assigned_groups':len(assigned_ids),'unresolved_groups':len(unresolved),'held_groups':len(held),'assigned_signals':sum(groups[g]['signal_count'] for g in assigned_ids),'unresolved_signals':sum(groups[g]['signal_count'] for g in pending_ids),'held_signals':sum(groups[g]['signal_count'] for g in held),'unresolved_reason_counts':dict(Counter(x['reason'] for x in unresolved)),'audit_counts':dict(audit),'assignment_by_dimension_and_class':{k:dict(v) for k,v in sorted(bydim.items())},'usage':dict(usage),'additional_api_calls':0,'global_semantic_consolidation_completed':False,'semantic_accuracy_verified':False,'public_reuse_approved':False,'confirmed_90_day_retention':False}
    require(summary['assigned_signals']+summary['unresolved_signals']+summary['held_signals']==8620,'Signal accounting mismatch')
    target=root/'UC_V52_Offline_Theme_Reconciliation.json'; temp=target.with_suffix('.tmp')
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f: json.dump({'summary':summary,'themes':out,'unresolved_groups':unresolved,'recovered_groups':recovered,'held_groups':p['held_groups']},f,ensure_ascii=False,indent=2)
    temp.chmod(0o600); temp.replace(target)
    print(json.dumps(summary,indent=2)); print('\nSaved:',target)

if __name__=='__main__': main(Path.home()/'.n8n-files')
