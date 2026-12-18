#!/usr/bin/env python3
"""Reproducible capability-safe port of nano 9.3's pinned Unicode 17 tables."""
from __future__ import annotations
import argparse, hashlib, json, re, tarfile
from pathlib import Path
PIN='a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d'
CLASSES=('alnum','alpha','blank','cntrl','digit','graph','lower','print','punct','space','upper','xdigit')
def generate(archive,root):
    raw=archive.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('nano archive identity mismatch')
    out=root/'userspace/lib/unicode';out.mkdir(parents=True,exist_ok=True);records=[]
    with tarfile.open(archive) as tar:
        def read(name):
            item=tar.getmember('nano-9.3/'+name)
            if not item.isfile():raise ValueError('expected regular pinned source')
            data=tar.extractfile(item).read();records.append({'source':name,'sha256':hashlib.sha256(data).hexdigest()});return data.decode()
        def table(name):return re.sub(r'^#define .*\n','',read(name),flags=re.M)
        def bitmap(source,name):
            text=table(source);var=re.search(r'\n(u_\w+)\s*=\s*\{',text).group(1)
            count=int(re.search(r'int level1\[(\d+)\]',text).group(1))
            func='__anka_unicode_'+name
            text+='''
/* Anka port revision 1: typed components, original 32-bit bitmap payloads.
 * Offsets in the upstream initializer use the target sizeof values. */
int FUNC(int c){
 int a=0;int b=0;int word=0;
 if((c<0)||(1114111<c)||((55296<=c)&&(c<=57343))){return 0;}
 a=c>>16;if(COUNT<=a){return 0;}
 a=VAR.level1[a];if(a<0){return 0;}
 a=a-(1+COUNT)*sizeof(int)/sizeof(short);
 b=VAR.level2[a+((c>>9)&127)];if(b<0){return 0;}
 b=b-((1+COUNT)+sizeof(VAR.level2)/sizeof(int));
 word=VAR.level3[b+((c>>5)&15)];return (word>>(c&31))&1;
}
'''.replace('FUNC',func).replace('COUNT',str(count)).replace('VAR',var)
            (out/(name+'.c')).write_text(text)
        for name in CLASSES:bitmap('lib/unictype/ctype_'+name+'.h',name)
        bitmap('lib/uniwidth/width2.h','width2')
        for name in ('tolower','toupper'):
            text=table('lib/unicase/'+name+'.h').replace('u_mapping','anka_'+name)
            count=int(re.search(r'int level1\[(\d+)\]',text).group(1))
            text+='''
/* Anka port revision 1: component-relative indices retain the original map. */
int __anka_unicode_NAME(int c){int a=0;int b=0;
 if((c<0)||(1114111<c)||((55296<=c)&&(c<=57343))){return c;}
 a=c>>16;if(COUNT<=a){return c;}a=anka_NAME.level1[a];if(a<0){return c;}
 b=anka_NAME.level2[a+((c>>7)&511)];if(b<0){return c;}
 return c+anka_NAME.level3[b+(c&127)];
}
'''.replace('NAME',name).replace('COUNT',str(count))
            (out/(name+'.c')).write_text(text)
        text=table('lib/uniwidth/width0.h')
        text+='''
/* UTF-8 column policy: combining/format zero, pinned wide table two, otherwise
 * one. Ambiguous characters stay narrow; this is not a grapheme layout API. */
int __anka_unicode_width2(int c);
int __anka_unicode_width(int c){int index=0;int byte=0;
 if((c<0)||(1114111<c)||((55296<=c)&&(c<=57343))){return -1;}
 if((c>>9)<sizeof(nonspacing_table_ind)/sizeof(nonspacing_table_ind[0])){
  index=nonspacing_table_ind[c>>9];if(0<=index){byte=nonspacing_table_data[64*index+((c>>3)&63)];
   if(((byte>>(c&7))&1)!=0){if((0<c)&&(c<160)){return -1;}return 0;}}
 }else{if((c>>9)==(917504>>9)){if((917760<=c)&&(c<=917999)){return 0;}
  if(((917536<=c)&&(c<=917631))||(c==917505)){return 0;}}}
 if(__anka_unicode_width2(c)){return 2;}return 1;
}
'''
        (out/'width.c').write_text(text)
        for name in ['COPYING','COPYING.LIB']:
            candidates=[n for n in tar.getnames() if n.endswith('/'+name)]
            if candidates:
                (out/name).write_bytes(tar.extractfile(candidates[0]).read())
    manifest={'schema':1,'provider':'gnulib in GNU nano','upstream_version':'9.3','unicode_version':'17.0.0','archive_sha256':PIN,'anka_port_revision':1,'host_unicode_fallback':False,'bitmap_payload_bits':32,'sources':records,
              'generated':[{'path':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(out.glob('*.c'))]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    from anka_unicode_identity import write
    write(root)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args();generate(a.archive,a.root)
