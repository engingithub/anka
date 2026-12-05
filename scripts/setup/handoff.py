"""SU113 private, live issuance-to-IE110 proposal adapter.

No public entry, token file, caller verdict, provider write or boot operation.
The trusted caller supplies a live ordinary-client token supplier and an in-process
consumer. The default setup command registers neither. A Proposal lives only
inside that callback and cannot be resumed, serialized or copied as authority.
"""
import base64
import copy
import hashlib
from pathlib import Path
import ssl
import subprocess
import tempfile
from urllib.parse import quote_plus, urlencode

import hosted as w
import preflight as kc
import login
import issuance as s
import enrollment_common as ep
import local_permit
import checkpoint
import publication

PROFILE = 'su113-private-handoff-v1'
SEAL = object()


def identity_handle(issuer, subject=None):
    parts = (issuer,) if subject is None else (issuer, subject)
    raw = b'ANKA-IE110-ISSUER-v1\0' if subject is None else b'ANKA-IE110-PERSON-v1\0'
    for value in parts:
        data = value.encode('utf-8'); raw += len(data).to_bytes(4, 'little') + data
    return w.digest(raw)


class Route:
    """Root-installed mapping, pinned by the live SU112 issuer selection."""
    def __init__(self, selected, deployment, directory, runtime_hash, tool, runtime):
        import enrollment
        self.root = enrollment.issuer_directory()/'handoff'
        login.trusted_path(self.root)
        self.mark = w.stamp(self.root.stat()); self.saved = {}
        for name in ('handoff.json', 'provider.json', 'local-policy.json', 'ca.pem'):
            path = self.root/name; login.trusted_path(path)
            self.saved[path] = w.read_file(path, False, s.LIMIT)
        raw = self.saved[self.root/'handoff.json'][0]
        self.profile = p = s.decode(raw)
        s.exact(p, {'schema','profile','issuer_selection','identity_profile','issuer','audience',
                    'issuing_client','introspection_client','introspection_secret_file',
                    'introspection_secret_sha256','ca_sha256','policy_sha256','age_seconds','max_bundle_bytes'})
        w.need(type(p['schema']) is int and p['schema']==1 and p['profile']==PROFILE, 17)
        w.need(type(p['age_seconds']) is int and 1 <= p['age_seconds'] <= 5 and
               type(p['max_bundle_bytes']) is int and 1 <= p['max_bundle_bytes'] <= s.LIMIT, 17)
        for key in ('issuer_selection','identity_profile','introspection_secret_sha256','ca_sha256','policy_sha256'):
            s.hashed(p[key])
        for key in ('issuer','audience','issuing_client','introspection_client'): kc.text(p[key])
        w.need(p['issuer_selection']==selected.digest and p['identity_profile']==deployment.digest and
               p['issuer']==deployment.profile['issuer'] and p['audience']==p['introspection_client'], 17)
        self.ca = self.saved[self.root/'ca.pem'][0]
        self.policy = self.saved[self.root/'local-policy.json'][0]
        # Policy bytes are an input commitment, never an enrollment entitlement.
        kc.strict_json(self.policy)
        w.need(w.digest(self.ca)==p['ca_sha256'] and w.digest(self.policy)==p['policy_sha256'], 17)
        provider_raw = self.saved[self.root/'provider.json'][0]
        w.need(w.digest(provider_raw)==selected.value['provider'], 17)
        self.provider = ep.configuration(s.decode(provider_raw))
        self.selection = self.provider['selection']
        w.need(self.selection['issuer']==identity_handle(p['issuer']), 17)
        secret = Path(kc.text(p['introspection_secret_file']))
        self.saved[secret] = w.read_file(secret, True, 4096)
        self.secret = self.saved[secret][0]
        w.need(w.digest(self.secret)==p['introspection_secret_sha256'], 17)
        kc.text(self.secret.decode('utf-8'),4096)
        self.selected, self.deployment = selected, deployment
        self.directory, self.runtime_hash, self.tool = directory, runtime_hash, tool
        self.runtime=runtime;self.runtime_saved=w.read_file(runtime,False,w.MAX_FILE)
        w.need(w.digest(self.runtime_saved[0])==runtime_hash,17)
        self.tool_saved = w.read_file(tool,False,w.MAX_FILE)
        self.digest = w.digest(raw)
        self.local_permit=local_permit.LocalPermit(self,directory)
        self.checkpoint=checkpoint.Route(self)
        w.need(not self.checkpoint.present or self.local_permit.value is not None,17)
        self.publication=publication.Route(self)
        self.recheck()

    def recheck(self):
        self.local_permit.recheck();self.checkpoint.recheck();self.publication.recheck()
        self.selected.recheck(); self.deployment.recheck(); login.trusted_path(self.root)
        w.need(w.stamp(self.root.stat())==self.mark,6)
        for path, saved in self.saved.items():
            if path.parent==self.root:login.trusted_path(path)
            # The secret can also be placed under the trusted root, but must
            # still be read privately and have exactly its recorded identity.
            private = path==Path(self.profile['introspection_secret_file'])
            w.need(w.read_file(path,private,4096 if private else s.LIMIT)==saved,6)
        w.need(w.read_file(self.tool,False,w.MAX_FILE)==self.tool_saved,6)
        w.need(w.read_file(self.runtime,False,w.MAX_FILE)==self.runtime_saved,6)

    def map_person(self, plan, claims):
        w.need(claims['iss']==self.profile['issuer'] and
               s.person(claims['iss'],claims['sub'])==plan['person'],17)
        person = identity_handle(claims['iss'],claims['sub'])
        w.need(self.provider['people'].get(person)=={'issuer':self.selection['issuer'],'kind':'person'} and
               self.selection['installation']==plan['installation'],17)
        return person


class _Budget:
    """Borrow the original lane and reject accidental budget/deadline replacement."""
    def __init__(self, source):
        self._source=source;self._budget=source.budget
        self._work=source.work;self._deadline=source.budget.deadline
        self._wallfloor=source.budget.login_started_wall
    def check(self):
        w.need(self._source.budget is self._budget and type(self._source.work) is int and
               0 <= self._source.work <= self._work <= 4096 and
               self._budget.deadline <= self._deadline and
               self._budget.login_started_wall==self._wallfloor,18)
        result=self._source.check()
        self._work=self._source.work;self._deadline=self._budget.deadline
        return result
    def spend(self):
        self.check();self._source.spend();return self.check()
    def timeout(self):
        self.check();return self._source.timeout()


def _access(route, source, claims, certificate, outcome, supplier):
    """Verify live bytes independently; a supplier result is never a verdict."""
    route.recheck(); source.recheck()
    budget = _Budget(source.clock)
    wall, started = budget.spend()  # before supplier/JWKS/introspection I/O
    token_bytes = supplier(certificate, copy.deepcopy(source.plan), copy.deepcopy(source.owner), budget)
    w.need(type(token_bytes) is bytes,17)
    token, header, access, signing, signature = kc.parse_token(token_bytes)
    holder = kc.b64(hashlib.sha256(ssl.PEM_cert_to_DER_cert(certificate.decode('ascii'))).digest())
    config = route.profile
    def check():
        w.need(source.clock is budget._source and source.budget is budget._budget,18)
        budget.check();route.recheck();source.recheck();now,tick=budget.check()
        w.need(started <= tick < started+config['age_seconds'],18)
        w.need(now < min(outcome['end'],outcome['until'],claims['exp']),18)
        kc.validate_claims(access,config,now,holder)
        w.need(access['sub']==claims['sub'] and access['iss']==claims['iss'] and
               access['iat']>=source.budget.login_started_wall,17)
        return now,tick
    check()
    # Certificate is public; key stays in its already-pinned installation file.
    # Only public signature material is written temporarily. Token uses stdin/HTTPS.
    with tempfile.TemporaryDirectory(prefix='anka-handoff-') as tmp:
        root=Path(tmp).resolve();w.write_new(root/'holder.pem',certificate)
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);context.minimum_version=ssl.TLSVersion.TLSv1_2
        context.load_verify_locations(cadata=route.ca.decode('ascii'))
        context.load_cert_chain(str(root/'holder.pem'),str(source.directory/'machine.key'),password='')
        check()
        jwks=kc.https_json(config['issuer']+'/protocol/openid-connect/certs',context,budget)
        pem,size=kc.rsa_key(jwks,header['kid']);w.need(len(signature)==size,17)
        w.write_new(root/'issuer.pem',pem);w.write_new(root/'signature',signature);budget.spend()
        result=subprocess.run([str(source.tool),'dgst','-sha256','-verify',str(root/'issuer.pem'),
                               '-signature',str(root/'signature')],input=signing,
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                              env={'PATH':'/usr/bin:/bin','OPENSSL_CONF':'/dev/null'},timeout=budget.timeout(),check=False)
        w.need(result.returncode==0,17);check()
        auth=base64.b64encode((quote_plus(config['introspection_client'],safe='')+':'+
                              quote_plus(route.secret.decode('utf-8'),safe='')).encode()).decode('ascii')
        info=kc.https_json(config['issuer']+'/protocol/openid-connect/token/introspect',context,budget,
                          urlencode({'token':token,'token_type_hint':'access_token'}).encode('ascii'),
                          {'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded'})
        kc.correlate(info,access,config,holder);check()
    # Token/session correlation is the private supplier invocation over this exact
    # plan and binding. It does not assume ID/access tokens share an OIDC sid.
    return w.digest(token_bytes), min(outcome['end'],outcome['until'],claims['exp'],access['exp']), check


class Proposal:
    """Phase-zero proposal lease. Inspecting it does not issue IE110 approval."""
    __slots__ = ('_intent','_binding','_bundle','_clock','_check','_ceiling','_closed','_start','_wallfloor','_config','_permit','_checkpoint','_checkpoint_scope','_journal','_frozen','_publication')
    def __init__(self, seal, intent, binding, bundle, source, ceiling, check, config):
        w.need(seal is SEAL,18)
        self._intent=s.encode(intent);self._binding=s.encode(binding);self._bundle=bundle
        self._clock=source.clock;self._check=check;self._ceiling=ceiling;self._closed=False
        self._start=source.started;self._wallfloor=source.budget.login_started_wall
        self._config=s.encode(config);self._permit=None;self._checkpoint=None;self._checkpoint_scope=None;self._journal=None;self._frozen=None;self._publication=None
    def __copy__(self): raise TypeError('private_proposal')
    def __deepcopy__(self,memo): raise TypeError('private_proposal')
    def __reduce_ex__(self,protocol): raise TypeError('private_proposal')
    def inspect(self):
        w.need(not self._closed,18)
        try:
            self._clock.spend();self._check();wall,tick=self._clock.check()
            w.need(wall<self._ceiling and self._clock.work>0,18)
            view=dict(intent=s.decode(self._intent),binding=s.decode(self._binding),
                        bundle=kc.strict_json(self._bundle),config=s.decode(self._config),phase='open',remaining_work=self._clock.work,
                        start=self._start,wallfloor=self._wallfloor,size=len(self._bundle),deadline=self._clock.budget.deadline,
                        last_mono=tick,last_wall=wall,until=self._ceiling)
            if self._permit is not None:
                observation=self._permit.observation(view['intent']['candidate']['person'],wall)
                if observation is not None:view['local_permit']=observation
            if self._checkpoint is not None and self._checkpoint.present:
                value=copy.deepcopy(self._frozen) if self._frozen is not None else self._checkpoint.read(view,self._clock,self._check)
                scope={k:value[k] for k in ('root','provider','epoch','version','serial')}
                w.need(self._checkpoint_scope is None or scope==self._checkpoint_scope,17)
                self._checkpoint_scope=scope;self._ceiling=min(self._ceiling,value['until'])
                self._check();wall,tick=self._clock.check();w.need(wall<self._ceiling,18)
                view.update(checkpoint=value,until=self._ceiling,last_wall=wall,last_mono=tick,
                            remaining_work=self._clock.work)
                view['local_permit']=self._permit.observation(view['intent']['candidate']['person'],wall)
                value['journal']=self._journal.bind(view)
                self._check();wall,tick=self._clock.check();w.need(wall<self._ceiling,18)
                view.update(remaining_work=self._clock.work,last_wall=wall,last_mono=tick)
                view['local_permit']=self._permit.observation(view['intent']['candidate']['person'],wall)
            return view
        except BaseException:
            self.close();raise
    def close(self):
        self._closed=True;self._check=None


class Adapter:
    """Trusted code capability, not a CLI/JSON supplier registration interface."""
    def __init__(self, supplier, consumer, *, runtime=None):
        w.need(callable(supplier) and callable(consumer) and isinstance(runtime,Path) and runtime.is_absolute(),18)
        self.runtime=runtime
        self.supplier,self.consumer=supplier,consumer;self.used=False
    def preflight(self, selected, deployment, directory, runtime_hash, tool):
        w.need(not self.used,18)
        self.route=Route(selected,deployment,directory,runtime_hash,tool,self.runtime)
    def authorization_ready(self, source):
        # Generic trusted suppliers need not acquire a browser code.
        pass
    def finish(self, source, claims, certificate, outcome):
        w.need(not self.used,18);self.used=True
        # Only Continuation's private, one-use take window reaches here. No saved
        # candidate or public response can enter, including after a failed call.
        w.need(source._handoff_window and source.handoff is self and not source.read_only,18)
        source.recheck();self.route.recheck();person=self.route.map_person(source.plan,claims)
        w.need(source.plan['draft']==w.digest(w.read_file(source.directory/'installation.json')[0]) and
               w.strict(w.read_file(source.directory/'installation.json')[0])['runtime_sha256']==self.route.runtime_hash,17)
        token_hash,ceiling,access_check=_access(self.route,source,claims,certificate,outcome,self.supplier)
        source.clock.spend();access_check();w.need(source.clock.work>0,18)
        # Complete inputs for this proposal, not a boot-readiness attestation.
        # Actual bytes and inode/metadata identities are rechecked by source/route.
        files=[]
        inputs=dict(self.route.saved)
        inputs[self.route.runtime]=self.route.runtime_saved
        inputs[self.route.tool]=self.route.tool_saved
        inputs.update(self.route.deployment.saved)
        inputs.update({self.route.selected.directory/name:value for name,value in self.route.selected.saved.items()})
        for path, saved in sorted(inputs.items(),key=lambda pair:str(pair[0])):
            files.append({'path':str(path),'sha256':w.digest(saved[0]),'stamp':list(saved[1])})
        for path in sorted(source.directory.iterdir()):
            raw,mark=w.read_file(path);files.append({'path':str(path),'sha256':w.digest(raw),'stamp':list(mark)})
        bundle=s.encode(dict(schema=1,profile='su113-live-inputs-v1',plan=source.plan,binding=source.owner,
                             route=self.route.digest,provider=self.route.selection,files=files,
                             runtime=self.route.runtime_hash,openssl=w.digest(self.route.tool_saved[0]),
                             certificate=w.digest(certificate),token=token_hash,person=person))
        w.need(len(bundle)<=self.route.profile['max_bundle_bytes'],17)
        selection=self.route.selection
        record=dict(installation=source.plan['installation'],revision=1,root=selection['bootstrap'],
                    issuer=selection['issuer'],trust=w.digest(self.route.ca),credential=w.digest(ssl.PEM_cert_to_DER_cert(certificate.decode('ascii'))),
                    policy=w.digest(self.route.policy),bundle=w.digest(bundle),person=person,platform=1)
        intent=dict(operation='enroll',transaction=source.plan['transaction'],provider=selection['provider'],baseline=None,candidate=record)
        ep.intent(intent,selection)  # actual existing IE110/EP110 record grammar
        access_check()
        config=dict(installation=selection['installation'],bootstrap=selection['bootstrap'],issuer=selection['issuer'],
                    provider=selection['provider'],snapshot=w.digest(bundle),platform=1,
                    age=self.route.profile['age_seconds'],bytes=self.route.profile['max_bundle_bytes'])
        if self.route.local_permit.value is not None:ceiling=min(ceiling,self.route.local_permit.value['until'])
        proposal=Proposal(SEAL,intent,source.owner,bundle,source,ceiling,access_check,config)
        proposal._permit=self.route.local_permit;proposal._checkpoint=self.route.checkpoint
        proposal._journal=checkpoint.Journal(self.route,source)
        if self.route.publication.present:proposal._publication=publication.Flow(self.route.publication,source,certificate)
        try:
            self.consumer(proposal)
            access_check();w.need(source.clock.work>0,18)
        finally:proposal.close()
