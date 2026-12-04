"""SU112 RSA holder certificate checks and signing for the hosted reference issuer."""
from datetime import datetime, timezone
from pathlib import Path
import re
import tempfile
import hosted as w
import issuance as s

EXTENSIONS = b'[holder]\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=clientAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n'


def public_csr(tool, csr):
    w.need(type(csr) is str and 0 < len(csr) < 8192, 17)
    w.need(re.fullmatch(r'-----BEGIN CERTIFICATE REQUEST-----\n[A-Za-z0-9+/=\n]+-----END CERTIFICATE REQUEST-----\n',csr) is not None,17)
    with tempfile.TemporaryDirectory(prefix='anka-csr-') as tmp:
        root=Path(tmp).resolve(); w.write_new(root/'request.pem',csr.encode('ascii'))
        w.openssl(tool,['req','-in',str(root/'request.pem'),'-verify','-noout'])
        pem=w.openssl(tool,['req','-in',str(root/'request.pem'),'-pubkey','-noout'])
        der=w.openssl(tool,['pkey','-pubin','-outform','DER'],pem)
        return pem,der


def custody(tool, public, message, signature):
    import preflight as kc
    sig=kc.unb64(signature); w.need(256 <= len(sig) <= 512,17)
    with tempfile.TemporaryDirectory(prefix='anka-custody-') as tmp:
        root=Path(tmp).resolve();w.write_new(root/'key.pem',public);w.write_new(root/'sig',sig)
        w.openssl(tool,['dgst','-sha256','-verify',str(root/'key.pem'),'-signature',str(root/'sig')],message)


def issue(tool, csr, ca, key, serial, start, end):
    s.uint(serial);s.uint(start);s.uint(end);w.need(start < end <= start+86400,17)
    with tempfile.TemporaryDirectory(prefix='anka-certificate-') as tmp:
        root=Path(tmp).resolve()
        for name,data in (('request.pem',csr.encode('ascii')),('ca.pem',ca),('ca.key',key),
                          ('index',b''),('serial',('%040X\n'%serial).encode())):
            w.write_new(root/name,data)
        # Absolute paths can contain spaces. Quoted OpenSSL configuration values
        # use only generated temporary paths and escape the two special characters.
        def quoted(path): return '"'+str(path).replace('\\','\\\\').replace('"','\\"')+'"'
        config=('[ca]\ndefault_ca=issuer\n[issuer]\ndatabase='+quoted(root/'index')+
                '\nserial='+quoted(root/'serial')+'\nnew_certs_dir='+quoted(root)+
                '\ncertificate='+quoted(root/'ca.pem')+'\nprivate_key='+quoted(root/'ca.key')+
                '\ndefault_md=sha256\npolicy=names\nunique_subject=no\ncopy_extensions=none\n'+
                'x509_extensions=holder\n[names]\ncommonName=supplied\n').encode()+EXTENSIONS
        w.write_new(root/'ca.cnf',config)
        def date(t):return datetime.fromtimestamp(t,timezone.utc).strftime('%Y%m%d%H%M%SZ')
        return w.openssl(tool,['ca','-batch','-notext','-config',str(root/'ca.cnf'),
                               '-startdate',date(start),'-enddate',date(end),'-in',str(root/'request.pem')])


def check(tool, certificate, ca, key_digest, serial, start, end, now):
    w.need(type(certificate) is bytes and 0 < len(certificate) < 8192 and start <= now < end,17)
    w.need(re.fullmatch(rb'-----BEGIN CERTIFICATE-----\n[A-Za-z0-9+/=\n]+-----END CERTIFICATE-----\n',certificate) is not None,17)
    with tempfile.TemporaryDirectory(prefix='anka-certificate-check-') as tmp:
        root=Path(tmp).resolve();w.write_new(root/'holder.pem',certificate);w.write_new(root/'ca.pem',ca)
        w.openssl(tool,['verify','-CAfile',str(root/'ca.pem'),'-purpose','sslclient',str(root/'holder.pem')])
        pub=w.openssl(tool,['x509','-in',str(root/'holder.pem'),'-pubkey','-noout'])
        der=w.openssl(tool,['pkey','-pubin','-outform','DER'],pub)
        w.need(w.digest(der)==key_digest,17)
        info=w.openssl(tool,['x509','-in',str(root/'holder.pem'),'-serial','-startdate','-enddate','-noout']).decode('ascii')
        values=dict(line.split('=',1) for line in info.splitlines())
        w.need(set(values)=={'serial','notBefore','notAfter'} and int(values['serial'],16)==serial,17)
        def date(v):return int(datetime.strptime(' '.join(v.split()),'%b %d %H:%M:%S %Y GMT').replace(tzinfo=timezone.utc).timestamp())
        w.need(date(values['notBefore'])==start and date(values['notAfter'])==end,17)
        text=w.openssl(tool,['x509','-in',str(root/'holder.pem'),'-text','-noout']).decode('ascii')
        w.need('CA:FALSE' in text and 'CA:TRUE' not in text and
               'TLS Web Client Authentication' in text and 'TLS Web Server Authentication' not in text and 'Certificate Sign' not in text,17)
        return w.digest(certificate)
