"""SU112 private setup continuation; no Keycloak administration or EP110 publication."""
import os
from pathlib import Path
import secrets
import sys
import hosted as w
import preflight as kc
import login
import issuance as s
import credential

INTENT='issuance.intent'
CANDIDATE='holder.candidate'


def issuer_directory():
    return Path('/Library/Application Support/Anka64/Enrollment' if sys.platform=='darwin' else '/etc/anka64/enrollment')


class Selection:
    def __init__(self,identity):
        self.directory=issuer_directory();login.trusted_path(self.directory)
        self.saved={}
        for name in ('issuer.json','tls-ca.pem','credential-ca.pem'):
            p=self.directory/name;login.trusted_path(p);self.saved[name]=w.read_file(p,False)
        self.mark=w.stamp(self.directory.stat());self.value=s.decode(self.saved['issuer.json'][0])
        self.context=s.profile(self.value,self.saved['tls-ca.pem'][0])
        w.need(self.value['identity_profile']==identity.digest and
               self.value['credential_ca_sha256']==w.digest(self.saved['credential-ca.pem'][0]),17)
        self.digest=w.digest(s.encode(self.value));self.recheck()
    def recheck(self):
        login.trusted_path(self.directory);w.need(self.mark==w.stamp(self.directory.stat()),6)
        for name,old in self.saved.items():
            login.trusted_path(self.directory/name);w.need(w.read_file(self.directory/name,False)==old,6)


def inspect_extra(directory,value):
    """Shape only; status never treats retained candidates/reports as authority."""
    if any((directory/name).exists() for name in ('enrollment.receipt','enrollment.inventory')):
        import publication
        publication.inspect_saved(directory,value)
    if (directory/INTENT).exists():
        v=s.decode(w.read_file(directory/INTENT)[0]);s.exact(v,{'schema','plan','binding','base'})
        w.need(type(v['schema']) is int and v['schema']==1,17);s.plan(v['plan']);s.binding(v['binding'])
        w.need(v['plan']['installation']==value['installation_id'] and v['plan']['key']==value['public_key_sha256'],17)
    if (directory/CANDIDATE).exists():
        w.need((directory/INTENT).exists(),17)
        c=s.decode(w.read_file(directory/CANDIDATE)[0]);s.exact(c,{'schema','intent','outcome','certificate','enrolled'})
        w.need(type(c['schema']) is int and c['schema']==1 and c['enrolled'] is False and
               c['intent']==w.digest(w.read_file(directory/INTENT)[0]) and type(c['certificate']) is str,17)

    if (directory/'enrollment.intent').exists():
        import enrollment_common as ep
        w.need((directory/INTENT).exists(),17)
        j=ep.parse(w.read_file(directory/'enrollment.intent')[0]);ep.exact(j,{'schema','selection','body'})
        w.need(type(j['schema']) is int and j['schema']==1,17)
        b=j['body'];ep.exact(b,{'intent','binding','serial','version'})
        ep.intent(b['intent'],j['selection']);ep.binding(b['binding']);ep.uint(b['serial'],1);ep.uint(b['version'],1)
        old=s.decode(w.read_file(directory/INTENT)[0])
        w.need(b['binding']==old['binding'] and b['intent']['transaction']==old['plan']['transaction'] and
               b['intent']['candidate']['installation']==value['installation_id'],17)


class Continuation:
    def __init__(self,read_only=False,*,handoff=None):
        self.read_only=read_only;self.handoff=handoff
        self._begun=False;self._finished=False;self._handoff_window=False
        w.need(not (read_only and handoff is not None),18)
    def preflight(self,deployment,directory,runtime_hash,tool):
        self.selected=Selection(deployment)
        if self.handoff is not None:
            self.handoff.preflight(self.selected,deployment,directory,runtime_hash,tool)
        if self.read_only:
            value=w.inspect(directory,runtime_hash,tool)
            w.need((directory/INTENT).exists(),18)
            inspect_extra(directory,value)
    def begin(self,directory,value,deployment,budget,tool,recheck,remember):
        w.need(not self._begun,18);self._begun=True
        self.selected.recheck();self.directory=directory;self.tool=tool;self.budget=budget
        self.started=budget.login_started_tick
        self.recheck_inputs=recheck;self.remember=remember
        self.clock=s.Clock();self.clock.budget=budget  # original browser deadline, never a fresh attempt
        self.owner={k:secrets.token_hex(32) for k in s.BINDING}
        if self.read_only:
            self.intent=s.decode(w.read_file(directory/INTENT)[0]);self.plan=self.intent['plan']
            w.need(self.plan['selection']==self.selected.digest,17)
            w.need(all(self.owner[k]!=self.intent['binding'][k] for k in s.BINDING),17)
        else:
            w.need(not (directory/INTENT).exists() and not (directory/CANDIDATE).exists(),18)
            self.plan=dict(schema=1,selection=self.selected.digest,operation=1,transaction=secrets.token_hex(32),
                           installation=value['installation_id'],person='0'*64,key=value['public_key_sha256'],
                           csr=w.digest(w.read_file(directory/'machine.csr')[0]),
                           draft=w.digest(w.read_file(directory/'installation.json')[0]),platform='hosted',baseline='empty',
                           certificate_until=budget.login_started_wall+86400,bytes=len(w.read_file(directory/'machine.csr')[0]))
        self.base={k:v for k,v in self.plan.items() if k!='person'}
        self.base.update(started=budget.login_started_wall,purpose='query' if self.read_only else 'issue',
                         original=w.digest(s.encode(self.intent['binding'] if self.read_only else self.owner)))
        self.nonce=s.nonce(self.base,self.owner)
        return self.nonce
    def authorization_ready(self):
        if self.handoff is not None:self.handoff.authorization_ready(self)
    def finish(self,response,claims,final_check):
        w.need(self._begun and not self._finished,18);self._finished=True
        self.final_login=final_check
        p=dict(self.plan,person=s.person(claims['iss'],claims['sub']))
        if self.read_only:w.need(p==self.plan,18)
        self.plan=s.plan(p)
        self.identity={k:response[k] for k in ('id_token','access_token','token_type')}
        if not self.read_only:
            self.intent=dict(schema=1,plan=p,binding=self.owner,base=self.base)
            self.recheck();w.write_new(self.directory/INTENT,s.encode(self.intent));w.sync_dir(self.directory)
            self.remember(INTENT)
        actions=('query',) if self.read_only else ('reserve','issue','take')
        original_outcome=None
        for action in actions:
            self.recheck()
            q=dict(schema=1,action=action,base=self.base,plan=self.plan,binding=self.owner,
                   login=self.identity,csr=w.read_file(self.directory/'machine.csr')[0].decode('ascii'))
            sig=w.openssl(self.tool,['dgst','-sha256','-sign',str(self.directory/'machine.key')],s.proof_message(q))
            q['proof']=kc.b64(sig);self.recheck()
            reply=s.exchange(self.selected,q,self.clock);self.recheck()
            if action=='query':
                w.need(reply['outcome'] in ('issued','fenced','unknown') and reply['certificate']=='',17)
                self.result={'issued':6,'fenced':7,'unknown':8}[reply['outcome']]
                return
            out=reply['outcome'];s.exact(out,{'serial','start','end','until','plan','binding'})
            for k in ('serial','start','end','until'):s.uint(out[k])
            w.need(out['plan']==w.digest(s.encode(self.plan)) and out['binding']==w.digest(s.encode(self.owner)) and
                   out['start']<=self.budget.check()[0]<min(out['end'],out['until']),17)
            if original_outcome is not None:
                w.need(all(out[k]==original_outcome[k] for k in ('serial','start','end','plan','binding')) and
                       out['until']<=original_outcome['until'],17)
            original_outcome=out
            if action!='take':w.need(reply['certificate']=='',17);continue
            credential.check(self.tool,reply['certificate'].encode('ascii'),self.selected.saved['credential-ca.pem'][0],
                             self.plan['key'],out['serial'],out['start'],out['end'],self.budget.check()[0])
            self.recheck()
            if self.handoff is not None:
                self._handoff_window=True
                try:self.handoff.finish(self,claims,reply['certificate'].encode('ascii'),out)
                finally:self._handoff_window=False
                self.recheck()
            candidate=dict(schema=1,intent=w.digest(s.encode(self.intent)),outcome=out,certificate=reply['certificate'],enrolled=False)
            w.write_new(self.directory/CANDIDATE,s.encode(candidate));w.sync_dir(self.directory);self.remember(CANDIDATE)
            self.result=5
        self.recheck()
    def recheck(self):
        self.selected.recheck();self.recheck_inputs();self.clock.check()
        if hasattr(self,'final_login'):self.final_login()


def run(directory,runtime_hash,tool,read_only=False):
    continuation=Continuation(read_only)
    value,check=login.login(directory,runtime_hash,tool,continuation)
    return value,continuation.recheck,continuation.result
