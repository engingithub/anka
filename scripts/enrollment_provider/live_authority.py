"""SU116 signed local permission checked by the provider, not asserted by a client.

The existing pinned verifier role attests live identity, custody and immutable
inputs. It cannot replace the selected root's signature or current provider CAS.
No network/crypto work runs inside the durable transaction.
"""
from pathlib import Path
import copy
import ssl
import sys
import tempfile
import time
from common import *
SETUP=Path(__file__).resolve().parents[1]/'setup'
KEYCLOAK=SETUP.parent/'keycloak'
for directory in (SETUP,KEYCLOAK):
    if str(directory) not in sys.path:sys.path.insert(0,str(directory))
import hosted as w
import issuance as codec
import local_permit as permit

class Verified:
    def __init__(self,request,peer,config,grant,observation,observed):
        self.request=hash_value(request);self.peer=peer;self.config=hash_value(config)
        self.grant=copy.deepcopy(grant);self.observation=copy.deepcopy(observation)
        self.observed=observed;self.used=False
    def take(self,q,peer,config,now):
        need(not self.used,'proof_consumed');self.used=True
        need(self.request==hash_value(q) and self.peer==peer==config['verifier'] and
             self.config==hash_value(config) and self.observed<=now<self.observation['until'],'proof_scope')
        return copy.deepcopy(self.grant),copy.deepcopy(self.observation)

def _verify(q,peer,config,tool=Path('/usr/bin/openssl')):
    need(peer==config['verifier'],'verifier_required')
    b=q['body'];exact(b,{'intent','binding','serial','version','until','work','permit','certificate','bundle','trust','policy'})
    intent(b['intent'],config['selection']);binding(b['binding']);need('nonce' in b['binding'])
    need(b['intent']['operation']=='enroll','initial_only')
    uint(b['serial'],1);uint(b['version'],1);uint(b['work'],4,4096)
    exact(b['permit'],{'permit.json','root.pem','signature.bin'})
    # Wire binary is lowercase hex, bounded by the common canonical frame limit.
    files={}
    for name,value in b['permit'].items():
        need(type(value) is str and 0<len(value)<=16384 and len(value)%2==0 and
             all(c in '0123456789abcdef' for c in value),'permit_encoding')
        files[name]=bytes.fromhex(value)
    for name in ('certificate','trust','policy'):need(type(b[name]) is str and 0<len(b[name])<=8192)
    bundle=b['bundle'];need(type(bundle) is dict and hash_value(bundle)==b['intent']['candidate']['bundle'],'bundle_scope')
    r=b['intent']['candidate'];observed=int(time.time());p=permit.shape(files['permit.json'])
    cert=b['certificate'].encode('ascii');pin,_,_,cert_until=permit.certificate(tool,cert,observed)
    need(pin==r['credential'] and pin not in list(config['roots'].values())+[config['verifier'],config['reader']],'holder_scope')
    with tempfile.TemporaryDirectory(prefix='anka-enrollment-holder-') as td:
        path=Path(td).resolve()/'holder.pem';w.write_new(path,cert)
        public=w.openssl(tool,['x509','-in',str(path),'-pubkey','-noout'])
    route=type('SelectedPermission',(),{})();route.selection=config['selection'];route.provider=config
    route.tool=tool;route.runtime_hash=bundle.get('runtime');route.ca=b['trust'].encode('ascii');route.policy=b['policy'].encode('ascii')
    public_der=w.openssl(tool,['pkey','-pubin','-outform','DER'],public)
    permit.verify(files,route,w.digest(public_der),observed)
    need(p['person']==r['person'] and p['policy']==r['policy'] and p['trust']==r['trust'] and
         p['root']==r['root'] and p['issuer']==r['issuer'] and p['expected_version']+1==b['version'],'permit_scope')
    need(bundle.get('binding')==b['binding'] and bundle.get('provider')==config['selection'] and
         bundle.get('person')==r['person'] and bundle.get('certificate')==w.digest(cert),'bundle_scope')
    uint(b['until'],observed+1,min(p['until'],cert_until,observed+5,q['expires']))
    journal=dict(schema=1,selection=config['selection'],body={k:b[k] for k in ('intent','binding','serial','version')})
    grant=dict(intent=b['intent'],binding=b['binding'],peer=pin,until=b['until'],work=b['work'],expected_version=p['expected_version'])
    observation=dict(intent=b['intent'],binding=b['binding'],peer=pin,version=b['version'],observed=observed,
                     until=b['until'],input_binding=r['bundle'],journal=hash_value(journal),serial=b['serial'])
    return Verified(q,peer,config,grant,observation,observed)

def verify(q,peer,config,tool=Path('/usr/bin/openssl')):
    try:return _verify(q,peer,config,tool)
    except Exception:raise Refused('signed_permission_rejected') from None
