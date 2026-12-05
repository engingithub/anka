"""Hosted boot permission and one-use attempts, serialized in the EP110 store.

The caller is the actual authenticated mTLS peer, never a JSON principal field.
The selected authority store must remain outside guest/local snapshot rollback.
"""
import copy
from common import *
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

def transition(store,s,q,peer,now):
    action=q['action'];body=q['body']
    if action=='boot-grant':
        store.root_peer(s,peer);selection(body)
        need(s['record'] is not None and body['record']==s['record'],'enrollment_required')
        need(body['expected_version']==s['version'] and s['version']<MAX,'stale_authority')
        need(body['first']<=now<body['until'],'boot_permission_expired')
        previous=s.get('boot_lane');serial=previous['serial'] if previous else 0
        # A new permission does not reset the independent attempt sequence.
        s['version']+=1
        if s['grant']:s['grant']['active']=False
        s['observation']=None
        s['boot_lane']=dict(grant=copy.deepcopy(body),active=True,version=s['version'],serial=serial,
                            remaining=body['work'],attempts_left=body['attempt_limit'],slot=None)
        return dict(status='boot_granted',version=s['version'],serial=serial)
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
