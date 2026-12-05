"""Hosted boot permission and one-use attempts, serialized in the EP110 store.

The caller is the actual authenticated mTLS peer, never a JSON principal field.
The selected authority store must remain outside guest/local snapshot rollback.
"""
import copy
from common import *
import runtime_policy
MANIFEST=('anchor','installation','artifact','generation','role','profile','size','image','metadata','dependencies','provenance')

def manifest(m):
    exact(m,MANIFEST)
    for v in m.values():uint(v,1)
    need(m['role']==2 and m['profile'] in (1,2) and m['size']<=2*1024*1024,'image_shape')

def selection(g):
    exact(g,{'record','runtime','bootstrap','bootstrap_hash','target','target_hash','policy','first','until','work','attempt_limit','expected_version'})
    record(g['record'])
    for key in ('runtime','bootstrap_hash','target_hash','policy'):digest(g[key])
    manifest(g['bootstrap']);manifest(g['target'])
    need(all(g['bootstrap'][k]==g['target'][k] for k in ('anchor','installation')),'storage_namespace')
    uint(g['first'],1);uint(g['until'],g['first']+1,min(MAX,g['first']+86400))
    uint(g['work'],16,100000);uint(g['attempt_limit'],1,4096);uint(g['expected_version'],0,MAX-1)

def valid_ticket(t):
    exact(t,{'installation','record','policy','runtime','image','bootstrap','nonce','incarnation','version','serial'})
    for key in set(t)-{'version','serial'}:digest(t[key])
    uint(t['version'],1);uint(t['serial'],1)

def validate(b):
    if b is None:return
    exact(b,{'grant','active','version','serial','remaining','attempts_left','slot'})
    selection(b['grant']);need(type(b['active']) is bool)
    uint(b['version'],1);need(b['version']==b['grant']['expected_version']+1,'corrupt_boot')
    uint(b['serial']);uint(b['remaining'],0,b['grant']['work']);uint(b['attempts_left'],0,b['grant']['attempt_limit'])
    slot=b['slot']
    if slot is not None:
        exact(slot,{'ticket','phase','until'})
        need(slot['phase'] in ('reserved','consumed','fenced'))
        t=slot['ticket'];valid_ticket(t);uint(slot['until'],1)
        need(t['serial']==b['serial'] and t['version']<=b['version'],'corrupt_boot')

def current(s,peer,now):
    b=s.get('boot_lane');need(b is not None,'boot_permission_missing');validate(b)
    g=b['grant'];need(b['active'] and b['version']==s['version'] and s['record']==g['record'],'boot_permission_revoked')
    need(peer==s['record']['credential'],'machine_required')
    need(g['first']<=now<g['until'],'boot_permission_expired')
    return b,g

def startup(s):
    b=s.get('boot_lane')
    if b and b['slot'] and b['slot']['phase']=='reserved':b['slot']['phase']='fenced'

def revoke(s):
    b=s.get('boot_lane')
    if b:b['active']=False

def validate_history(s):
    history=s.get('runtime_history',[])
    need(type(history) is list and len(history)<=16,'runtime_history_capacity')
    previous=0
    for entry in history:
        exact(entry,{'migration','lane'})
        m=runtime_policy.validate(entry['migration']);b=entry['lane'];validate(b)
        need(b is not None and m['version']>previous and m['version']<s['version'] and
             m['serial']<=s['boot'] and m['attempts']<=s['attempts'] and
             hash_value(b)==m['lane'] and b['version']==m['version'] and b['serial']==m['serial'] and
             b['grant']['runtime']==m['previous'] and b['grant']['policy']==m['policy'] and
             hash_value(b['grant']['record'])==m['record'] and
             (b['slot'] is None or b['slot']['phase']!='reserved'),'corrupt_runtime_history')
        previous=m['version']

def grant(store,s,body,peer,now,migration=False):
    store.root_peer(s,peer);selection(body)
    need(s['record'] is not None and body['record']==s['record'],'enrollment_required')
    need(body['expected_version']==s['version'] and s['version']<MAX,'stale_authority')
    need(body['first']<=now<body['until'],'boot_permission_expired')
    previous=s.get('boot_lane');serial=previous['serial'] if previous else 0
    need(migration or previous is None or previous['grant']['runtime']==body['runtime'],'runtime_migration_required')
    # A new permission does not reset the independent attempt sequence.
    s['version']+=1
    if s['grant']:s['grant']['active']=False
    s['observation']=None
    s['boot_lane']=dict(grant=copy.deepcopy(body),active=True,version=s['version'],serial=serial,
                        remaining=body['work'],attempts_left=body['attempt_limit'],slot=None)
    return dict(status='boot_granted',version=s['version'],serial=serial)

def migrate(store,s,body,peer,now):
    store.root_peer(s,peer)
    exact(body,{'migration','grant'})
    m=runtime_policy.validate(body['migration']);g=body['grant'];selection(g)
    b=s.get('boot_lane');need(b is not None,'boot_permission_missing');validate(b)
    need(b['active'] and b['version']==s['version']==m['version'] and
         b['serial']==m['serial'] and s['attempts']==m['attempts'] and
         hash_value(b)==m['lane'],'runtime_predecessor_changed')
    need(b['slot'] is None or b['slot']['phase'] in ('fenced','consumed'),'runtime_attempt_pending')
    need(b['grant']['runtime']==m['previous'] and b['grant']['policy']==m['policy'] and
         hash_value(s['record'])==m['record'] and s['record']==b['grant']['record']==g['record'] and
         g['runtime']==m['next'] and g['expected_version']==m['version'],'runtime_migration_scope')
    for key in ('bootstrap','bootstrap_hash','target','target_hash'):
        need(g[key]==b['grant'][key],'runtime_images_changed')
    history=s.get('runtime_history',[])
    need(len(history)<16,'runtime_history_capacity')
    retained=dict(migration=copy.deepcopy(m),lane=copy.deepcopy(b))
    # All checks precede the existing grant transition, in the same transaction.
    result=grant(store,s,g,peer,now,migration=True)
    s['runtime_history']=[*history,retained]
    return dict(status='runtime_migrated',version=result['version'],serial=result['serial'],
                migration=hash_value(m),attempts=s['attempts'])

def transition(store,s,q,peer,now):
    action=q['action'];body=q['body']
    if action=='boot-migrate':return migrate(store,s,body,peer,now)
    if action=='boot-grant':return grant(store,s,body,peer,now)
    b,g=current(s,peer,now)
    if action=='boot-inspect':
        exact(body,{'record','runtime'});digest(body['record']);digest(body['runtime'])
        need(body['record']==hash_value(s['record']) and body['runtime']==g['runtime'],'boot_scope')
        return dict(status='boot_selection',grant=copy.deepcopy(g),version=b['version'],serial=b['serial'],observed=now,until=min(now+5,g['until']))
    # All mutation/current-use attempts spend durable work. Reconnect/reopen cannot refund it.
    need(b['remaining']>0,'boot_work_exhausted');b['remaining']-=1
    if action=='boot-reserve':
        exact(body,{'record','runtime','policy','image','bootstrap','nonce','incarnation','version','serial','until'})
        for key in set(body)-{'version','serial','until'}:digest(body[key])
        uint(body['version'],1);uint(body['serial'],1);uint(body['until'],now+1,min(now+120,g['until']))
        need(b['serial']<MAX and body['serial']==b['serial']+1 and b['attempts_left']>0,'boot_attempt_exhausted')
        need(body['version']==b['version'] and body['record']==hash_value(s['record']) and
             body['runtime']==g['runtime'] and body['policy']==g['policy'] and
             body['image']==g['target_hash'] and body['bootstrap']==g['bootstrap_hash'],'boot_scope')
        if b['slot']:need(body['nonce']!=b['slot']['ticket']['nonce'] and body['incarnation']!=b['slot']['ticket']['incarnation'],'fresh_boot_required')
        for entry in s.get('runtime_history',[]):
            retired=entry['lane']['slot']
            if retired:
                need(body['nonce']!=retired['ticket']['nonce'] and body['incarnation']!=retired['ticket']['incarnation'],
                     'retired_boot_attempt')
        b['serial']+=1;b['attempts_left']-=1;s['boot']=b['serial']
        ticket={k:v for k,v in body.items() if k!='until'};ticket['installation']=s['record']['installation']
        b['slot']=dict(ticket=ticket,phase='reserved',until=body['until'])
        return dict(status='boot_reserved',ticket=copy.deepcopy(ticket),until=body['until'])
    need(action in ('boot-consume','boot-current'),'boot_action')
    exact(body,{'ticket'});valid_ticket(body['ticket']);slot=b['slot'];need(slot and body['ticket']==slot['ticket'],'boot_ticket')
    need(now<slot['until'],'boot_attempt_expired')
    if action=='boot-consume':
        need(slot['phase']=='reserved','boot_attempt_not_reservable')
        need(s['attempts']<MAX,'boot_consumption_exhausted');slot['phase']='consumed';s['attempts']+=1
    else:need(slot['phase']=='consumed','boot_not_consumed')
    return dict(status='boot_consumed' if action=='boot-consume' else 'boot_current',ticket=copy.deepcopy(slot['ticket']),
                observed=now,until=min(now+5,slot['until'],g['until']))
