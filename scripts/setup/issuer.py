#!/usr/bin/env python3
"""Operator-only SU112 localhost reference issuer. Never calls Keycloak administration."""
import argparse
import fcntl
import os
from pathlib import Path
import socket
import ssl
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
import preflight as kc
import hosted as w
import login
import issuance as s
import credential
from issue_store import Store


class Authority:
    def __init__(self,directory,tool):
        self.directory=Path(directory);w.private_dir(self.directory);self.tool=Path(tool).resolve(strict=True)
        self.saved={name:w.read_file(self.directory/name) for name in
                    ('issuer.json','identity.json','identity-ca.pem','tls-ca.pem','server.pem','server.key','credential-ca.pem','credential-ca.key')}
        self.selected=s.decode(self.saved['issuer.json'][0]);s.profile(self.selected,self.saved['tls-ca.pem'][0])
        self.selection=w.digest(s.encode(self.selected))
        self.identity,self.identity_context=login.validate_profile(self.saved['identity.json'][0],self.saved['identity-ca.pem'][0])
        w.need(w.digest(w.canonical(self.identity))==self.selected['identity_profile'] and
               w.digest(self.saved['credential-ca.pem'][0])==self.selected['credential_ca_sha256'],17)
        self.tool_saved=w.read_file(self.tool,False,w.MAX_FILE)
        self.context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);self.context.minimum_version=ssl.TLSVersion.TLSv1_2
        self.context.load_cert_chain(str(self.directory/'server.pem'),str(self.directory/'server.key'))
        der=ssl.PEM_cert_to_DER_cert(self.saved['server.pem'][0].decode('ascii'))
        w.need(w.digest(der)==self.selected['server_sha256'],17);self.recheck()
    def recheck(self):
        w.private_dir(self.directory)
        for name,old in self.saved.items():w.need(w.read_file(self.directory/name)==old,6)
        w.need(w.read_file(self.tool,False,w.MAX_FILE)==self.tool_saved,6)
    def policy(self):
        raw,mark=w.read_file(self.directory/'permission.json');p=s.decode(raw)
        s.exact(p,{'schema','policy','version','until','person','installation','key','csr','draft','issue','read'})
        w.need(type(p['schema']) is int and p['schema']==1 and p['policy']==self.selected['policy'] and
               type(p['issue']) is bool and type(p['read']) is bool,18)
        for k in ('person','installation','key','csr','draft'):s.hashed(p[k])
        s.uint(p['version']);s.uint(p['until'])
        return p,(raw,mark)
    def verify(self,q):
        self.recheck();p=q['plan'];b=q['binding'];base=q['base']
        s.exact(base,(s.PLAN-{'person'})|{'started','purpose','original'})
        w.need(all(base[k]==p[k] for k in s.PLAN-{'person'}) and base['purpose']==('query' if q['action']=='query' else 'issue'),17)
        s.hashed(base['original'])
        if q['action']!='query':w.need(base['original']==w.digest(s.encode(b)),17)
        s.uint(base['started']);budget=kc.Budget(5);now,_=budget.check()
        w.need(base['started']<=now<base['started']+300,18);budget.login_started_wall=base['started']
        s.exact(q['login'],{'id_token','access_token','token_type'})
        claims_check=login.verify_id(q['login'],self.identity,s.nonce(base,b),budget,self.tool,self.identity_context)
        claims=kc.parse_token(q['login']['id_token'].encode('ascii'))[2]
        w.need(s.person(claims['iss'],claims['sub'])==p['person'],18)
        w.need(type(q['csr']) is str and w.digest(q['csr'].encode('ascii'))==p['csr'] and len(q['csr'].encode('ascii'))==p['bytes'],17)
        public,der=credential.public_csr(self.tool,q['csr']);w.need(w.digest(der)==p['key'],17)
        unsigned={k:v for k,v in q.items() if k!='proof'}
        credential.custody(self.tool,public,s.proof_message(unsigned),q['proof'])
        permission,mark=self.policy()
        w.need(all(permission[k]==p[k] for k in ('person','installation','key','csr','draft')),18)
        def recheck():
            self.recheck();claims_check();budget.check()
            w.need(w.read_file(self.directory/'permission.json')==mark,18)
        recheck()
        return dict(until=min(claims['exp'],permission['until']),version=permission['version'],
                    active=permission['read'] if q['action']=='query' else permission['issue'],
                    read=q['action']=='query',recheck=recheck)
    def sign(self,csr,serial,start,end):
        self.recheck()
        result=credential.issue(self.tool,csr,self.saved['credential-ca.pem'][0],self.saved['credential-ca.key'][0],serial,start,end)
        self.recheck();return result
    def check(self,*args):
        certificate,key,serial,start,end,now=args
        return credential.check(self.tool,certificate,self.saved['credential-ca.pem'][0],key,serial,start,end,now)


class Server:
    def __init__(self,authority,store):
        self.authority,self.store=authority,store
        self.socket=socket.socket();self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.socket.bind(('127.0.0.1',authority.selected['port']));self.socket.listen(4);self.socket.settimeout(.2)
        self.stopped=False
    def close(self):self.stopped=True;self.socket.close()
    def once(self,raw):
        q=None;clock=s.Clock(5);lane=None;self.store.authenticated=None
        try:
            raw.settimeout(clock.timeout())
            with self.authority.context.wrap_socket(raw,server_side=True) as conn:
                q=s.receive(conn,clock)
                lane=os.open(self.authority.directory,os.O_RDONLY|os.O_NOFOLLOW)
                fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
                outcome,certificate=self.store.apply(q,self.authority.verify,self.authority.sign,self.authority.check)
                self.authority.recheck();clock.check()
                # Recheck the current local permission after durable retention and
                # immediately before disclosure. A failure does not undo issuance.
                p,_=self.authority.policy();v=self.store.load();slot=v['slot']
                w.need(p['read'] if q['action']=='query' else p['issue'],18)
                if q['action']!='query':
                    w.need(slot['version']==p['version'] and int(time.time())<min(slot['until'],p['until']),18)
                s.send(conn,dict(schema=1,request=w.digest(s.encode(q)),status='ok',outcome=outcome,certificate=certificate),clock)
        except Exception:
            # A lost response leaves only reconciliation; never retry from a public
            # success flag. Retain signed credential effects and close its owner.
            if q is not None:
                try:
                    if getattr(self.store,'authenticated',None) is not None and q.get('action')!='query':
                        self.store.close_owner(*self.store.authenticated)
                except Exception:pass
        finally:
            if lane is not None:os.close(lane)
            raw.close()
    def serve(self):
        count=0
        while not self.stopped and count<4096:
            try:raw,_=self.socket.accept()
            except socket.timeout:continue
            except OSError:break
            count+=1
            # Charge TLS/framing failures too, before interpreting any request.
            try:self.store.spend()
            except Exception:raw.close();break
            self.once(raw)


def install(source):
    """Privileged one-time issuer selection; no trust override on anka setup."""
    import enrollment
    w.need(os.geteuid()==0,17);source=Path(source).resolve(strict=True)
    # Operator reviewed selection from a staging directory. Root creates the
    # fixed system location exclusively; no overwrite/implicit trust rotation.
    import deployment
    data={name:deployment.operator_read(source/name) for name in ('issuer.json','tls-ca.pem','credential-ca.pem')}
    v=s.decode(data['issuer.json']);s.profile(v,data['tls-ca.pem'])
    w.need(v['credential_ca_sha256']==w.digest(data['credential-ca.pem']),17)
    identity=login.Deployment();w.need(v['identity_profile']==identity.digest,17)
    dest=enrollment.issuer_directory();missing=[];p=dest.parent
    while not p.exists():missing.append(p);p=p.parent
    login.trusted_path(p)
    for p in reversed(missing):p.mkdir(mode=0o755);p.chmod(0o755);w.sync_dir(p.parent)
    dest.mkdir(mode=0o755);dest.chmod(0o755)
    for name,raw in data.items():w.write_new(dest/name,raw);os.chmod(dest/name,0o644)
    w.sync_dir(dest);w.sync_dir(dest.parent)
    enrollment.Selection(identity)


def provision(args):
    """Explicit operator lab provisioning; ordinary setup never invokes this."""
    tool=Path(args.openssl).resolve(strict=True)
    w.read_file(tool,False,w.MAX_FILE)
    source=Path(args.deployment).resolve(strict=True)
    import deployment
    identity_raw=deployment.operator_read(source/'deployment.json')
    identity_ca=deployment.operator_read(source/'ca.pem')
    identity,_=login.validate_profile(identity_raw,identity_ca)
    installation=Path(args.installation).resolve(strict=True)
    # Operator enrollment authorization consumes only public key/CSR/draft data.
    # It must never need access to the installing person's private machine key.
    manifest_raw=deployment.operator_read(installation/'installation.json')
    value=w.strict(manifest_raw)
    s.exact(value,{'schema','profile','installation_id','state','runtime_sha256','public_key_sha256','files',*w.FLAGS})
    w.need(type(value['schema']) is int and value['schema']==1 and value['profile']=='anka-hosted-setup-v1' and
           value['state']=='prepared_not_enrolled' and all(value[k] is False for k in w.FLAGS),17)
    for k in ('installation_id','runtime_sha256','public_key_sha256'):s.hashed(value[k])
    s.exact(value['files'],w.FILES)
    for digest in value['files'].values():s.hashed(digest)
    public=deployment.operator_read(installation/'machine.pub')
    machine_csr=deployment.operator_read(installation/'machine.csr')
    _,csr_key=credential.public_csr(tool,machine_csr.decode('ascii'))
    w.need(public==csr_key and w.digest(public)==value['public_key_sha256'] and
           value['files']['machine.pub']==w.digest(public) and value['files']['machine.csr']==w.digest(machine_csr),17)
    subject=deployment.operator_read(Path(args.subject_file).resolve(strict=True)).decode('utf-8')
    kc.text(subject,256)
    # Resolve the required provider before creating any issuer key or directory.
    provider_path=Path(args.provider_profile).resolve(strict=True)
    w.need(not (provider_path.parent/'provision.pending').exists(),3)
    provider_raw=deployment.operator_read(provider_path)
    provider_mark=w.stamp(provider_path.stat())
    dest=Path(args.directory).absolute();w.directory_parents(dest);dest.mkdir(mode=0o700);w.sync_dir(dest.parent)
    # Creating lab CA material is an explicit operator task, never an enrollment
    # privilege inferred from the sign-in. Production CA custody is a later profile.
    ca_config=b'[req]\ndistinguished_name=dn\nx509_extensions=ca\n[dn]\nCN=SU112 reference issuer\n[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n'
    w.openssl(tool,['req','-new','-x509','-newkey','rsa:3072','-nodes','-sha256','-days','30',
                    '-config','/dev/stdin','-subj','/CN=SU112-reference-issuer',
                    '-keyout',str(dest/'credential-ca.key'),'-out',str(dest/'credential-ca.pem')],ca_config)
    ca=w.read_file(dest/'credential-ca.pem')[0]
    w.openssl(tool,['genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:3072','-out',str(dest/'server.key')])
    csr=w.openssl(tool,['req','-new','-batch','-sha256','-config','/dev/stdin','-subj','/CN=localhost',
                        '-key',str(dest/'server.key')],w.CSR_CONFIG)
    w.write_new(dest/'server.csr',csr)
    ext=b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\nauthorityKeyIdentifier=keyid,issuer\nsubjectKeyIdentifier=hash\n'
    w.write_new(dest/'server.ext',ext)
    cert=w.openssl(tool,['x509','-req','-in',str(dest/'server.csr'),'-CA',str(dest/'credential-ca.pem'),
                         '-CAkey',str(dest/'credential-ca.key'),'-set_serial','2','-days','30','-sha256',
                         '-extfile',str(dest/'server.ext')])
    w.write_new(dest/'server.pem',cert)
    selected=dict(schema=1,profile=s.PROFILE,host='127.0.0.1',port=args.port,tls_ca_sha256=w.digest(ca),
                  server_sha256=w.digest(ssl.PEM_cert_to_DER_cert(cert.decode('ascii'))),
                  credential_ca_sha256=w.digest(ca),identity_profile=w.digest(w.canonical(identity)),epoch=1,
                  policy=os.urandom(32).hex(),provider=w.digest(provider_raw))
    w.need(not (provider_path.parent/'provision.pending').exists() and
           deployment.operator_read(provider_path)==provider_raw and w.stamp(provider_path.stat())==provider_mark,6)
    s.profile(selected,ca)
    permission=dict(schema=1,policy=selected['policy'],version=1,until=int(time.time())+86400,
                    person=s.person(identity['issuer'],subject),installation=value['installation_id'],
                    key=value['public_key_sha256'],csr=w.digest(machine_csr),
                    draft=w.digest(manifest_raw),issue=True,read=True)
    files={'issuer.json':s.encode(selected),'permission.json':s.encode(permission),'tls-ca.pem':ca,
           'identity.json':w.canonical(identity),'identity-ca.pem':identity_ca}
    for name,data in files.items():w.write_new(dest/name,data)
    public=dest/'selection';public.mkdir(mode=0o700)
    for name in ('issuer.json','tls-ca.pem','credential-ca.pem'):w.write_new(public/name,w.read_file(dest/name)[0])
    for p in dest.iterdir():
        if p.is_file():
            fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
            try:os.fsync(fd)
            finally:os.close(fd)
    w.sync_dir(public);w.sync_dir(dest)
    authority=Authority(dest,tool);store=Store(dest/'issuer.sqlite',authority.selection,True);store.close()
    print('Reference issuer provisioned for one exact installation and person. No credential issued. Install selection separately, then serve.')


def revoke(directory,tool,disable_read=False):
    authority=Authority(Path(directory).resolve(strict=True),tool)
    fd=os.open(authority.directory,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        p,_=authority.policy();w.need(p['version']<s.MAX,18)
        p.update(version=p['version']+1,issue=False)
        if disable_read:p['read']=False
        temporary=authority.directory/'permission.pending'
        w.write_new(temporary,s.encode(p));w.sync_dir(authority.directory)
        os.replace(temporary,authority.directory/'permission.json');w.sync_dir(authority.directory)
    finally:os.close(fd)
    print('Local issuance permission revoked. Retained issuer effects were not undone.')


class Parser(argparse.ArgumentParser):
    def error(self,message):raise w.Refused(10)

def main():
    parser=Parser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True,parser_class=Parser)
    for name in ('init','serve','revoke'):
        p=sub.add_parser(name);p.add_argument('--directory',required=True);p.add_argument('--openssl',default='/usr/bin/openssl')
        if name=='revoke':p.add_argument('--disable-read',action='store_true')
    p=sub.add_parser('install');p.add_argument('--source',required=True)
    p=sub.add_parser('provision');p.add_argument('--directory',required=True)
    p.add_argument('--deployment',required=True);p.add_argument('--installation',required=True)
    p.add_argument('--provider-profile',required=True);p.add_argument('--subject-file',required=True);p.add_argument('--port',type=int,default=9455)
    p.add_argument('--openssl',default='/usr/bin/openssl')
    os.umask(0o077)
    try:
        args=parser.parse_args()
        if args.command=='provision':provision(args);return 0
        if args.command=='revoke':revoke(args.directory,args.openssl,args.disable_read);return 0
        if args.command=='install':install(args.source);print('Issuer selection installed. No issuance, enrollment or boot performed.');return 0
        authority=Authority(Path(args.directory).resolve(strict=True),args.openssl)
        lock_path=authority.directory/'service.lock'
        try:w.write_new(lock_path,b'SU112 service lane')
        except FileExistsError:pass
        w.read_file(lock_path)
        lock=os.open(lock_path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            store=Store(authority.directory/'issuer.sqlite',authority.selection,args.command=='init')
            try:
                if args.command=='init':print('Reference issuer initialized. No credential issued.');return 0
                server=Server(authority,store)
                try:print('Reference issuer listening on selected localhost endpoint.',flush=True);server.serve()
                finally:server.close()
            finally:store.close()
        finally:os.close(lock)
        return 0
    except (Exception,KeyboardInterrupt):print('Reference issuer refused; preserve retained state.',file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
