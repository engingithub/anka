#!/usr/bin/env python3
"""FM150 deterministic Kleis witnesses. Each hostile assertion is exact negation."""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'anka110_file_metadata_'
FAMILIES = ('identity','observation','handles','routing','artifact','time','compatibility','resources')
Y, N = 'of_yes()', 'of_no()'
V, I, U = 'A109Valid', 'A109Invalid', 'A109Unknown'
MAX = 2**64-1
SIGNED_MAX = 2**63-1

def u(n): return f'of_u({n})'
def a(n,*xs): return n+'('+','.join(map(str,xs))+')'
def no(s): return '¬('+s+')'
def eq(x,y): return f'{x}={y}'
def key(kind='FMOrdinary',anchor=1,inst=2,realm=8,obj=5,gen=6):
    return a('FMKey',kind,*map(u,(anchor,inst,realm,obj,gen)))
def view(k=None,rev=1,ver=1,length=10):
    return a('FMView',k or key(),u(rev),u(ver),'FMNoExtent' if length is None else a('FMBytes',u(length)))
def file(kind=0,anchor=1,inst=2,directory=3,name=4,obj=5,gen=6,rev=1,length=10,ver=1,policy=9,linked=Y):
    return a('OFFile',*map(u,(kind,anchor,inst,directory,name,obj,gen,rev,length,ver,policy)),linked)
def obs(m): return a('FMObserved',m)
def clock(sec=1700000000,nano=123,source=7,sample=19):
    return a('FMWall',*map(u,(sec,nano,source,sample)))
def time(m=None,role='FMModified',c=None,verdict=V):
    return a('FMTimeEvidence',m or view(),role,c or clock(),verdict)
def ident(m=None,dev=12,ino=34):
    return a('FMNameId',a('fm_key',m or view()),u(dev),u(ino))
def stat(mode=33152,size=10,dev=12,ino=34,mtime=None,atime=None):
    return a('FMStat',*map(u,(mode,size,dev,ino)),mtime or a('FMTimePair',u(1700000000),u(123)),atime or a('FMTimePair',u(1700000001),u(123)))

BACKING_CASES = [('anchor',9),('inst',9),('obj',9),('gen',9),('policy',10),('rev',2),('length',11),('linked',N),('kind',1),('ver',2)]

def fixtures():
    # Exact first argument replacement in sf_initial's trusted fixture. This
    # preserves the other 16 fields without re-expanding every accessor.
    predecessor = (ROOT/'theories/anka110_file_snapshots_fixtures.kleis').read_text()
    lines=[line for line in predecessor.splitlines() if line.startswith('define sf_initial() : FSState = FSState(')]
    assert len(lines)==1
    body=lines[0].split(' = ',1)[1]
    old=file()
    assert body.startswith('FSState('+old+',') and body.count(old)==1
    base=dict(directory=1,obj=2,gen=1)
    result=['// FM150 generated composition fixtures; exact predecessor fields retained.',
            'import "anka110_directories_fixtures.kleis"',
            'import "anka110_file_snapshots_fixtures.kleis"']
    for name,kw in [('path_fs',base)]+[('bad_'+field,dict(base,**{field:val})) for field,val in BACKING_CASES]:
        result.append('define fm_'+name+'() : FSState = '+body.replace(old,file(**kw),1))
    result.extend([
        'define fm_reader() = FSActor(OFContext(of_u(1),of_u(2),of_u(3),of_u(10),of_u(11),of_u(12),of_u(9),of_u(63),of_u(20),of_u(30),A109Valid),of_u(20),of_u(1),of_yes())',
        'define fm_reader_token() = FSToken(of_u(0),of_u(1),of_u(12))'])
    return '\n'.join(result)+'\n'

def all_rows():
    rows={f:[] for f in FAMILIES}
    def add(f,n,e): rows[f].append((n,e))
    def yes(n,e): add(f,n,e)
    def deny(n,e): add(f,n,no(e))
    f='identity'
    m=view()
    yes('OF128 projection retains all selected fields',eq(a('fm_of_view',file(),u(8)),m))
    yes('empty ordinary source is valid',a('fm_view_ok',view(length=0)))
    yes('name change is not object change',eq(a('fm_of_key',file(name=77),u(8)),key()))
    yes('parent rename is not object change',eq(a('fm_of_key',file(directory=99),u(8)),key()))
    for field in ('anchor','inst','realm','obj','gen'):
        deny('zero key '+field,a('fm_key_ok',key(**{field:0})))
        deny('different key '+field,eq(key(),key(**{field:99})))
    for kind in ('FMDirectory','FMModule','FMImage','FMStoredModule','FMStoredImage'):
        deny('different kind cannot alias ordinary '+kind,eq(key(),key(kind=kind)))
    deny('zero revision',a('fm_view_ok',view(rev=0)))
    deny('zero content version',a('fm_view_ok',view(ver=0)))
    deny('file requires byte extent',a('fm_view_ok',view(length=None)))
    yes('directory explicitly has no byte extent',a('fm_view_ok',view(key(kind='FMDirectory'),length=None)))
    deny('directory not a byte stream',a('fm_view_ok',view(key(kind='FMDirectory'))))
    yes('matching expected version can commit',a('fm_save',m,m,Y,Y))
    for n,cur in [('replacement',view(key(gen=7))),('same size edit',view(rev=2,ver=2)),('changed version',view(ver=2)),('changed size',view(length=11)),('foreign realm',view(key(realm=9))),('different object',view(key(obj=6))),('directory',view(key(kind='FMDirectory'),length=None)),('artifact',view(key(kind='FMModule')))]:
        deny('save conflict '+n,a('fm_save',m,cur,Y,Y))
    deny('save needs native write evidence',a('fm_save',m,m,N,Y))
    deny('save requires serialized commit check',a('fm_save',m,m,Y,N))
    deny('even equal artifact observations cannot admit write',a('fm_save',view(key(kind='FMModule')),view(key(kind='FMModule')),Y,Y))
    yes('no disclosure on admission denial',eq(a('fm_observe',m,N),'FMRefused'))
    yes('invalid view never disclosed',eq(a('fm_observe',view(rev=0),Y),'FMRefused'))
    yes('law observation cannot substitute any view','∀(x : FMView). ((fm_observe(x,of_yes())=FMObserved(x)) ∨ (fm_observe(x,of_yes())=FMRefused))')
    yes('law save implies exact same version and identity','∀(x : FMView). (∀(y : FMView). (fm_save(x,y,of_yes(),of_yes()) → x=y))')
    f='observation'
    root='d_one()'; fs='fm_path_fs()'; pview=view(key(obj=2,gen=1))
    def path(d=root,e='d_cap()',actor='d_actor()',v='d_value()',name='d_literal_11()',s=fs,realm=8,rev=2,auth=Y,settled=Y):
        return a('fm_path',d,e,actor,v,name,s,u(realm),u(rev),auth,settled)
    yes('existing FS composition validates',a('sf_invariant',fs))
    yes('DR stat returns exact committed FS length and revision',eq(path(),obs(pview)))
    yes('DR missing distinct from denied',eq(path(name='d_literal_41()'),'FMMissing'))
    yes('directory reports no byte extent',eq(path(d='d_two()',name='d_literal_12()',rev=3),obs(view(key('FMDirectory',obj=3,gen=1),rev=3,ver=3,length=None))))
    yes('lookup without STAT refused end to end',eq(path(e='d_lookup_only()'),'FMRefused'))
    for label,e,actor,v,name,auth in [
        ('wrong actor','d_cap()','d_bad_actor_27()','d_value()','d_literal_11()',Y),
        ('foreign value','d_cap()','d_actor()','d_child_value()','d_literal_11()',Y),
        ('forged selector','d_cap()','d_actor()','d_value()','d_literal_11()',N),
        ('invalid name','d_cap()','d_actor()','d_value()','d_literal_17()',Y),
        ('missing name without authority','d_cap()','d_actor()','d_value()','d_literal_41()',N)]:
        yes(label+' actual DR132 STAT refuses',eq(a('dr_lookup',root,e,actor,v,name,u(5),auth),'DRDenied'))
    for label,result,realm,settled in [('unsettled',a('DRFound','d_literal_43()'),8,N),('zero realm',a('DRFound','d_literal_43()'),0,Y),('DR denial','DRDenied',8,Y)]:
        yes(label+' projection refused',eq(a('fm_path_result',root,result,fs,u(realm),settled),'FMRefused'))
    yes('stale directory revision refused',eq(path(rev=1),'FMRefused'))
    yes('different actual backing file refused',eq(a('fm_path_result',root,a('DRFound','d_literal_43()'),'sf_initial()',u(8),Y),'FMRefused'))
    for field,val in BACKING_CASES:
        # Exercise the exact validated DRFound result with just one mismatched
        # backing field; the full real path route is exercised above.
        candidate='fm_bad_'+field+'()'
        yes('path result rejects inconsistent backing '+field,eq(a('fm_path_result',root,a('DRFound','d_literal_43()'),candidate,u(8),Y),'FMRefused'))
    f='handles'
    s='sf_published_fixture()'; reader='fm_reader()'; t='fm_reader_token()'
    old=view(); new=view(rev=2,ver=2)
    def grant(m=old,actor=reader,token=t,verdict=V):
        return a('FMHandleGrant',m,actor,token,verdict)
    def handle(state=s,actor=reader,token=t,realm=8,g=None,auth=Y,settled=Y):
        return a('fm_handle',state,actor,token,u(realm),g or grant(),auth,settled)
    yes('FS129 published fixture keeps current head',a('fm_fs_head',s))
    yes('current head is new revision',eq(a('fm_fs_view',s,u(2),u(8)),new))
    yes('retained reader observes old revision even when length matches',eq(handle(),obs(old)))
    yes('older retained version is not latest',no(eq(old,new)))
    yes('original reader before edit',eq(handle(state='sf_reader_a()'),obs(old)))
    for n,kw in [('metadata grant names head not pin',{'g':grant(new)}),('revoked grant',{'g':grant(verdict=I)}),('unknown grant',{'g':grant(verdict=U)}),('foreign realm',{'realm':9}),('stale epoch',{'token':a('FSToken',u(0),u(2),u(12))}),('stale session',{'token':a('FSToken',u(0),u(1),u(13))}),('forged handle',{'auth':N}),('unsettled observation',{'settled':N}),('closed handle',{'state':'sf_initial()'}),('reclaimed version',{'state':'sf_refunded_fixture()'}),('new actor grant mismatch',{'g':grant(actor='d_actor()')}),('new token grant mismatch',{'g':grant(token=a('FSToken',u(1),u(1),u(12)))})]:
        yes(n,eq(handle(**kw),'FMRefused'))
    f='observation'
    def mkdir(d=root,cap='d_cap()',q='d_literal_59()',auth=Y):
        return a('fm_mkdir',d,cap,'d_actor()','d_value()',q,auth)
    yes('mkdir delegates existing DR132 mutation admission',mkdir())
    deny('mkdir without create authority',mkdir(cap='d_lookup_only()'))
    deny('mkdir stale revision',mkdir(d='d_two()'))
    deny('mkdir unauthenticated',mkdir(auth=N))
    deny('ordinary creation is not mkdir',mkdir(q=a('DRRequest','DRCreateFile',u(1),u(1),'d_literal_12()',u(2),u(2))))
    f='routing'
    def route(op='FMStatPath',rev=2,parent=1,rootid=1,walkroot=1,status='NAOK',absolute=Y,rv=Y,cv=Y,same=Y,ambient=N,linkfree=Y,verified=V):
        return a('FMRoute',op,a('NAWalk',u(walkroot),u(parent),u(0),u(rev),u(1),status),u(rootid),absolute,rv,cv,same,ambient,linkfree,verified)
    def routed(r=None,trailing=N,name='d_literal_11()',d=root,e='d_cap()',auth=Y):
        return a('fm_routed_path',d,e,'d_actor()','d_value()',name,fs,u(8),r or route(),trailing,auth,Y)
    yes('stat via TC139 resolved parent',eq(routed(),obs(pview)))
    yes('lstat same verified native path admitted',a('fm_route_ok',root,'d_cap()',route(op='FMLstatPath')))
    yes('relative path authorized cwd',a('fm_route_ok',root,'d_cap()',route(absolute=N)))
    for label,kw in [('unknown operation',{'op':'FMUnsupportedPath'}),('stale walk',{'rev':1}),('wrong parent',{'parent':9}),('wrong root',{'walkroot':2}),('failed walk',{'status':'NADenied'}),('unprovisioned root',{'rv':N}),('ambient host path',{'ambient':Y}),('relative path missing cwd',{'absolute':N,'cv':N}),('relative path wrong root',{'absolute':N,'same':N}),('symlink unsupported',{'linkfree':N}),('unknown resolver evidence',{'verified':U})]:
        deny(label+' rejects resolver grant',a('fm_route_ok',root,'d_cap()',route(**kw)))
    yes('trailing separator rejects regular file',eq(a('fm_route_result',obs(pview),Y),'FMRefused'))
    yes('trailing separator accepts real directory',eq(a('fm_route_result',obs(view(key('FMDirectory',obj=3,gen=1),rev=3,ver=3,length=None)),Y),obs(view(key('FMDirectory',obj=3,gen=1),rev=3,ver=3,length=None))))
    def selfdir(r=None,e='d_cap()',auth=Y,settled=Y):
        return a('fm_self_directory',root,e,'d_actor()','d_value()',u(8),r or route(),auth,settled)
    yes('delegated root itself may be observed',eq(selfdir(),obs(view(key('FMDirectory',obj=1,gen=1),rev=2,ver=2,length=None))))
    yes('root itself still requires STAT',eq(selfdir(e='d_lookup_only()'),'FMRefused'))
    yes('root itself requires current resolver',eq(selfdir(r=route(rev=1)),'FMRefused'))
    yes('forged root query rejected',eq(selfdir(auth=N),'FMRefused'))
    yes('unsettled root query rejected',eq(selfdir(settled=N),'FMRefused'))
    f='artifact'
    def manifest(anchor=1,inst=2,obj=5,gen=6,role=2,profile=4,size=10176,image=101,meta=102,deps=103,prov=104):
        return a('SL110Artifact',*map(u,(anchor,inst,obj,gen)),f'bvconst({role},8)',*map(u,(profile,size,image,meta,deps,prov)))
    def stored_state(phase=3,selected=5,selected_gen=6,charge=11000,revision=7,role=2,boot=9):
        return a('AS110State',*map(u,(phase,9,30,4,10176,charge,10,0,0,0,9,boot,20000,77,revision,selected,selected_gen,8,6,1,2,5,6)),f'bvconst({role},8)',*map(u,(4,10176,101,102,103,104)))
    def access(anchor=1,inst=2,owner=31,inc=4,boot=9,op=3,obj=5,gen=6,verdict=V):
        return a('AS110Access',*map(u,(anchor,inst,owner,inc,boot,op,obj,gen)),verdict)
    sm=view(key('FMStoredImage'),rev=6,ver=6,length=10176)
    def stored(s=None,ac=None,mf=None,realm=8,verified=V,settled=Y):
        return a('fm_stored',s or stored_state(),ac or access(),mf or manifest(),u(realm),verified,settled)
    yes('AS110 read-authorized exact selected stored envelope',eq(stored(),obs(sm)))
    yes('different reader independent of original uploader',eq(stored(ac=access(owner=99)),obs(sm)))
    yes('selection revision not immutable artifact version',eq(stored(s=stored_state(revision=99)),obs(sm)))
    yes('role 1 abstract store metadata distinct from role 2',eq(stored(s=stored_state(role=1),mf=manifest(role=1)),obs(view(key('FMStoredModule'),rev=6,ver=6,length=10176))))
    for field in ('anchor','inst','obj','gen','role','profile','size','image','meta','deps','prov'):
        val=1 if field=='role' else 999
        yes('manifest mismatch '+field,eq(stored(mf=manifest(**{field:val})),'FMRefused'))
    for field,val in [('phase',1),('phase',2),('phase',0),('selected',9),('selected_gen',9),('charge',10175),('boot',10)]:
        yes(f'artifact state {field} {val}',eq(stored(s=stored_state(**{field:val})),'FMRefused'))
    for field,val in [('anchor',8),('inst',8),('owner',0),('inc',0),('boot',8),('op',2),('obj',8),('gen',8),('verdict',I),('verdict',U)]:
        yes(f'artifact read scope {field} {val}',eq(stored(ac=access(**{field:val})),'FMRefused'))
    yes('artifact verification unknown',eq(stored(verified=U),'FMRefused'))
    yes('artifact verification revoked',eq(stored(verified=I),'FMRefused'))
    yes('artifact unsettled cut',eq(stored(settled=N),'FMRefused'))
    yes('artifact zero realm',eq(stored(realm=0),'FMRefused'))
    module=view(key('FMModule'),rev=7,ver=6,length=10)
    def receipt(m=module,producer=a('FMPublisher',u(30),u(4)),custodian=a('FMPublisher',u(31),u(5)),content=21,inputs=22,admission=23,policy=24,charge=20):
        return a('FMReceipt',m,producer,custodian,*map(u,(content,inputs,admission,policy,charge)))
    r=receipt()
    def pub(rec=r,actual=r,authority=V,current=V,ro=Y,retained=Y,settled=Y):
        return a('fm_publication',rec,actual,authority,current,ro,retained,settled)
    yes('producer and custodian need not be same',eq(pub(),obs(module)))
    for field,val in [('m',view(key('FMModule',gen=7),rev=7,ver=7)),('producer',a('FMPublisher',u(32),u(4))),('custodian',a('FMPublisher',u(32),u(5))),('content',99),('inputs',99),('admission',99),('policy',99),('charge',19)]:
        yes('exact receipt mismatch '+field,eq(pub(actual=receipt(**{field:val})),'FMRefused'))
    for n,kw in [('authority unknown',{'authority':U}),('receipt stale',{'current':I}),('mutable storage',{'ro':N}),('custody missing',{'retained':N}),('unsettled',{'settled':N})]:
        yes(n,eq(pub(**kw),'FMRefused'))
    for field,val in [('charge',9),('content',0),('inputs',0),('admission',0),('policy',0),('m',view()),('producer',a('FMPublisher',u(0),u(4))),('custodian',a('FMPublisher',u(31),u(0)))]:
        bad=receipt(**{field:val})
        yes('invalid receipt '+field,eq(pub(rec=bad,actual=bad),'FMRefused'))
    wrong_version=receipt(m=view(key('FMModule'),rev=7,ver=7))
    yes('immutable receipt generation and version must agree',eq(pub(rec=wrong_version,actual=wrong_version),'FMRefused'))
    yes('copy exact module bytes is still an ordinary file',eq(a('fm_copy_bytes',r,file(),u(8),Y,Y,Y),obs(view())))
    for n,ff,auth,exact,commit in [('different extent',file(length=11),Y,Y,Y),('no copy authority',file(),N,Y,Y),('bytes not exact',file(),Y,N,Y),('not committed',file(),Y,Y,N),('directory target',file(kind=1),Y,Y,Y)]:
        yes(n,eq(a('fm_copy_bytes',r,ff,u(8),auth,exact,commit),'FMRefused'))
    def export(role=2,live=V,ro=Y,exact=Y,layout=Y,mapped=V,retained=V,ordered=Y,charge=Y,borrowed=Y):
        return a('fm_link_export',u(role),live,ro,exact,layout,mapped,retained,ordered,charge,borrowed)
    yes('existing CS110 independent linked export admissible',export())
    for n,kw in [('module not linked image',{'role':1}),('no current receipt',{'live':I}),('not read only',{'ro':N}),('different bytes',{'exact':N}),('bad geometry',{'layout':N}),('unknown mapping',{'mapped':U}),('unretained dependencies',{'retained':I}),('dependency order changed',{'ordered':N}),('uncharged',{'charge':N}),('not borrowed exact receipt',{'borrowed':N})]:
        deny('CS110 still rejects '+n,export(**kw))
    for op in ('FMChmod','FMFchmod','FMFchown','FMFutimens','FMTransferCustody','FMMakeExecutable'):
        yes('immutable receipt unaffected by '+op,eq(a('fm_compat_receipt',r,op,u(MAX),Y),r))
        yes('all stored metadata and charge unaffected by '+op,a('as110_same',a('fm_compat_stored',stored_state(),op,u(MAX),Y),stored_state()))
    f='time'
    def tm(m=None,role='FMModified',e=None,settled=Y):
        return a('fm_time',m or view(),role,e or time(),settled)
    yes('trusted bound committed modification time',eq(tm(),clock()))
    zero=clock(0,0)
    yes('Unix epoch is a genuine known time not missing sentinel',eq(tm(e=time(c=zero)),zero))
    yes('max selected signed seconds and nanos boundary',eq(tm(e=time(c=clock(SIGNED_MAX,999999999))),clock(SIGNED_MAX,999999999)))
    for label,bad in [('unknown clock','FMNoTime'),('invalid nsec',clock(nano=1000000000)),('overflow sec',clock(SIGNED_MAX+1)),('zero clock source',clock(source=0)),('zero sample identity',clock(sample=0))]:
        yes(label,eq(tm(e=time(c=bad)),'FMNoTime'))
    for n,kw in [('wrong field',{'e':time(role='FMAccessed')}),('stale version',{'e':time(m=view(rev=2,ver=2))}),('other incarnation',{'e':time(m=view(key(gen=7)))}),('wrong scope',{'e':time(m=view(key(realm=7)))}),('unknown evidence',{'e':time(verdict=U)}),('revoked evidence',{'e':time(verdict=I)}),('unsettled cut',{'settled':N}),('invalid view',{'m':view(rev=0)})]:
        yes(n,eq(tm(**kw),'FMNoTime'))
    yes('known access time independent of modification',eq(tm(role='FMAccessed',e=time(role='FMAccessed',c=clock(1700000001))),clock(1700000001)))
    yes('fractional order',a('fm_time_before',clock(nano=1),clock(nano=2)))
    yes('seconds dominate fractional order',a('fm_time_before',clock(sec=1,nano=999999999),clock(sec=2,nano=0)))
    deny('same wall time not strictly earlier',a('fm_time_before',clock(),clock()))
    deny('unknown time not compared to Unix epoch',a('fm_time_before','FMNoTime',clock()))
    deny('clock rollback does not order by revision',a('fm_time_before',clock(sec=9),clock(sec=8)))
    # Both versions can have a genuinely equal timestamp; they still conflict.
    yes('equal wall time can belong to distinct committed versions',eq(tm(),tm(m=view(rev=2,ver=2),e=time(m=view(rev=2,ver=2)))))
    deny('same timestamp edit still conflicts',a('fm_save',view(),view(rev=2,ver=2),Y,Y))
    f='compatibility'
    def projection(m=None,r=None,id=None,h=384,mt=None,at=None,mapped=Y,settled=Y):
        m=m or view()
        return a('fm_stat',r or obs(m),id or ident(m),u(h),mt or time(m),at or time(m,'FMAccessed',clock(1700000001)),mapped,settled)
    sr=a('FMStatOK',stat())
    yes('regular file read/write hints and exact size',eq(projection(),sr))
    yes('internal wall source/sample not exported',eq(projection(mt=time(c=clock(source=9,sample=999))),sr))
    yes('empty file projects zero length',eq(projection(m=view(length=0)),a('FMStatOK',stat(size=0))))
    d=view(key('FMDirectory'),length=None)
    yes('directory classification with no byte extent convention',eq(projection(m=d),a('FMStatOK',stat(mode=16384+384,size=0))))
    yes('maximum off_t exactly representable',eq(projection(m=view(length=SIGNED_MAX)),a('FMStatOK',stat(size=SIGNED_MAX))))
    for n,kw in [('overflow off_t',{'m':view(length=SIGNED_MAX+1)}),('zero inode',{'id':ident(ino=0)}),('zero device',{'id':ident(dev=0)}),('wrong mapping',{'id':ident(view(key(gen=99)))}),('unverified mapping',{'mapped':N}),('setuid bit',{'h':2048}),('execute bit',{'h':64}),('special mode bit',{'h':4096}),('foreign mode mask',{'h':MAX}),('unsettled',{'settled':N}),('artifact not automatically namespace regular',{'m':view(key('FMModule'))}),('stored artifact not ordinary file',{'m':view(key('FMStoredImage'))})]:
        yes(n,eq(projection(**kw),'FMStatDenied'))
    for n,kw in [('no mtime',{'mt':time(c='FMNoTime')}),('no atime',{'at':time(role='FMAccessed',c='FMNoTime')}),('mtime stale',{'mt':time(m=view(rev=2,ver=2))}),('atime unknown',{'at':time(role='FMAccessed',verdict=U)})]:
        yes(n,eq(projection(**kw),'FMStatUnavailable'))
    yes('no such file',eq(projection(r='FMMissing'),'FMStatMissing'))
    yes('unauthorized is not absent',eq(projection(r='FMRefused'),'FMStatDenied'))
    yes('stale absence not disclosed',eq(projection(r='FMMissing',settled=N),'FMStatDenied'))
    i=ident()
    yes('same object across edit same device and inode',a('fm_id_pair',i,ident(view(rev=2,ver=2))))
    deny('same object cannot change inode',a('fm_id_pair',i,ident(ino=35)))
    deny('generation replacement cannot reuse identity',a('fm_id_pair',i,ident(view(key(gen=7)))))
    yes('generation replacement gets new identity',a('fm_id_pair',i,ident(view(key(gen=7)),ino=35)))
    deny('foreign realm cannot share exported pair',a('fm_id_pair',i,ident(view(key(realm=9)))))
    yes('same inode in different mapped device is distinct',a('fm_id_pair',i,ident(view(key(realm=9)),dev=13)))
    for op in ('FMChmod','FMFchmod','FMFchown','FMFutimens','FMTransferCustody','FMMakeExecutable'):
        for writable in (Y,N):
            yes(f'{op} with writable={writable} unsupported',eq(a('fm_compat_decide',op,u(MAX),writable),'FMUnsupported'))
        yes('ordinary file metadata unchanged '+op,eq(a('fm_compat_file',file(),op,u(MAX),Y),file()))
        yes('view unchanged '+op,eq(a('fm_compat_state',view(),op,u(MAX),Y),view()))
    f='resources'
    def budget(owner=200,glob=300,entries=3,result=64):return a('FMBudget',*map(u,(owner,glob,entries,result)))
    def usage(owner=136,glob=236,entries=2,work=5):return a('FMUsage',*map(u,(owner,glob,entries,work)))
    def reservation(id=1,bytes=64,entry=N):return a('FMReservation',u(id),u(bytes),entry)
    idle=a('FMIdle',usage()); hold=a('FMReserved',usage(200,300,2,4),reservation())
    def reserve(l=idle,p=None,r=None,admitted=Y,fresh=Y):
        return a('fm_reserve',l,p or budget(),r or reservation(),admitted,fresh)
    yes('exact configurable owner and global bound',eq(reserve(),hold))
    yes('larger explicit profile selected',eq(reserve(p=budget(1000,2000,20,256),r=reservation(bytes=128)),a('FMReserved',usage(264,364,2,4),reservation(bytes=128))))
    yes('exact map slot reserved and charged',eq(reserve(r=reservation(entry=Y)),a('FMReserved',usage(200,300,3,4),reservation(entry=Y))))
    for n,kw in [('owner cap',{'p':budget(owner=199)}),('global cap',{'p':budget(glob=299)}),('result cap',{'p':budget(result=63)}),('map full',{'p':budget(entries=2),'r':reservation(entry=Y)}),('zero work',{'l':a('FMIdle',usage(work=0))}),('zero reservation',{'r':reservation(bytes=0)}),('zero request ID',{'r':reservation(id=0)}),('overflow addition',{'p':budget(MAX,MAX,3,MAX),'r':reservation(bytes=MAX)}),('over-accounted usage',{'l':a('FMIdle',usage(owner=250))}),('denied',{'admitted':N}),('replayed reservation ID',{'fresh':N})]:
        yes(n+' no charge',eq(reserve(**kw),kw.get('l',idle)))
    yes('in flight reserve not repeated',eq(reserve(l=hold),hold))
    def release(l=hold,r=None,q=Y,deleted=Y,verified=V):
        return a('fm_release',l,r or reservation(),q,deleted,verified)
    released=a('FMIdle',usage(work=4))
    yes('exact confirmed retirement refunds charge not spent work',eq(release(),released))
    yes('duplicate release has no effect',eq(release(l=released),released))
    for n,kw in [('wrong reservation',{'r':reservation(id=2)}),('wrong bytes',{'r':reservation(bytes=63)}),('in flight',{'q':N}),('not deleted',{'deleted':N}),('unknown provider',{'verified':U}),('revoked provider',{'verified':I})]:
        yes(n+' no refund',eq(release(**kw),hold))
    def buf(extent=64,rights=3,plain=Y,gen=1):
        return a('OFBuffer',a('CPPointer','cf_id(100)',u(1),u(0),u(extent),u(0),u(rights)),'cf_id(100)',u(gen),u(extent),plain)
    def deliver(l=hold,r=None,res=sr,b=None,encoded=64,required=64,custody=Y,current=V,bound=None):
        return a('fm_deliver',l,r or reservation(),a('FMCompletion',bound or r or reservation(),res,u(required)),b or buf(),u(encoded),custody,current)
    yes('valid output span exact complete result',eq(deliver(),a('FMWritten',stat())))
    for n,kw in [('no reservation',{'l':idle}),('wrong reservation',{'r':reservation(id=2)}),('wrong completion receipt',{'bound':reservation(id=2)}),('short encoded result',{'encoded':63}),('overlong result',{'encoded':65,'required':65}),('zero result',{'encoded':0,'required':0}),('short buffer',{'b':buf(extent=63)}),('read-only buffer',{'b':buf(rights=1)}),('pointer cell region',{'b':buf(plain=N)}),('stale allocation',{'b':buf(gen=2)}),('missing custody',{'custody':N}),('unknown authority at disclosure',{'current':U}),('revoked authority at disclosure',{'current':I}),('missing',{'res':'FMStatMissing'}),('denied',{'res':'FMStatDenied'}),('unavailable',{'res':'FMStatUnavailable'}),('map charge not output scratch',{'l':a('FMReserved',usage(200,300,3,4),reservation(entry=Y)),'r':reservation(entry=Y)})]:
        yes(n+' leaves output unchanged',eq(deliver(**kw),'FMUnchanged'))
    return rows

def render(f, rows, hostile=False):
    extra = 'import "anka110_file_metadata_fixtures.kleis"\n' if f in ('observation','handles','routing') else ''
    return f'// FM150 {f}; generated, formal only.\nimport "{PREFIX}{f}_core.kleis"\n'+extra+'\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}FM150 {f} {i:03d}: {name}" {{\n    assert({no(expr) if hostile else expr})\n}}\n'
        for i,(name,expr) in enumerate(rows,1))

def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    fixture_path=ROOT/'theories'/(PREFIX+'fixtures.kleis')
    fixture_content=fixtures()
    if args.check:
        if fixture_path.read_text()!=fixture_content:raise SystemExit('stale generated fixture: '+str(fixture_path))
    else:fixture_path.write_text(fixture_content)
    for f,rows in all_rows().items():
        assert rows and len(set(n for n,e in rows))==len(rows)
        for hostile in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=content:raise SystemExit('stale generated witnesses: '+str(path))
            else:path.write_text(content)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
