#!/usr/bin/env python3
"""Private logical backup of the upgraded local Keycloak/PostgreSQL lab.

No service stops, restores, realm exports, configuration changes or database writes.
Run during a quiet operator window (no grants/configuration/role changes).
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys
import tarfile

import keycloak_enrollment as k


def save(path, value):
    k.w.write_new(path, (json.dumps(value, indent=2, sort_keys=True)+'\n').encode())


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024), b''):h.update(block)
    return h.hexdigest()


def snapshot(root):
    k.w.private_dir(root);files={}
    for path in sorted(root.rglob('*')):
        k.need(not path.is_symlink(), 'state_symlink')
        if path.is_dir():
            k.w.private_dir(path)
        else:
            # Backups may contain empty/readable metadata files as well as the
            # private pinned inputs already validated by k.load().
            fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
            try:
                before=os.fstat(fd)
                k.need(stat.S_ISREG(before.st_mode) and before.st_uid in (0,os.getuid()) and
                       not before.st_mode&0o022 and before.st_size<=k.w.MAX_FILE,'state_file_shape')
                with os.fdopen(os.dup(fd),'rb') as stream:raw=stream.read(k.w.MAX_FILE+1)
                mark=k.w.stamp(before)
                k.need(len(raw)==before.st_size and k.w.stamp(os.fstat(fd))==mark and
                       k.w.stamp(path.lstat())==mark,'state_file_changed')
                files[path.relative_to(root).as_posix()]=(raw,mark)
            finally:os.close(fd)
    return files


def selected(root):
    v,plan=k.load(root)
    database=k.inspect(v['name']+'-db');server=k.inspect(v['name']+'-server')
    k.owned(database,v,'database');k.new_server(server,root,v,plan)
    k.need(database['Id']==plan['database_id'], 'database_replaced')
    k.need(database['State']['Status']=='running' and server['State']['Status']=='running', 'services_not_running')
    return v,plan,database,server


def capture(argv, output, errors, source=None, timeout=600):
    # Child output goes to private files, never into the chat/terminal.
    fd=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    error_fd=os.open(errors,os.O_WRONLY|os.O_CREAT|os.O_APPEND|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as out, os.fdopen(error_fd,'ab') as err:
        if source is None:
            result=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=timeout)
        else:
            with source.open('rb') as incoming:
                result=subprocess.run(argv,stdin=incoming,stdout=out,stderr=err,timeout=timeout)
        out.flush();os.fsync(out.fileno())
    k.need(result.returncode==0,'backup_command_failed')


def state_archive(root, files, destination):
    with tarfile.open(destination,'x:gz') as archive:
        directories={'lab'}
        for name in files:
            directories.update(str(p) for p in (Path('lab')/name).parents if str(p)!='.')
        for name in sorted(directories,key=lambda x:(x.count('/'),x)):
            info=tarfile.TarInfo(name);info.type=tarfile.DIRTYPE;info.mode=0o700;archive.addfile(info)
        for name,(raw,mark) in files.items():
            info=tarfile.TarInfo('lab/'+name);info.size=len(raw);info.mode=0o600
            info.mtime=int(mark[6]/1000000000)
            archive.addfile(info,io.BytesIO(raw))


def backup(root, destination):
    # Lock serializes this backup with the lab upgrade operator, not arbitrary
    # external Admin Console actions. Avoid other administrative work during backup.
    with k.locked(root):
        v,plan,database,server=selected(root);files=snapshot(root)
        destination=destination.absolute()
        k.need(destination!=root and root not in destination.parents,'backup_inside_lab')
        repository=Path(__file__).resolve().parents[2]
        k.need(destination!=repository and repository not in destination.parents,'backup_inside_repository')
        k.need(not destination.exists() and not destination.is_symlink(),'destination_exists')
        k.w.directory_parents(destination);destination.mkdir(mode=0o700);k.w.sync_dir(destination.parent)
        k.w.write_new(destination/'INCOMPLETE',b'Backup is incomplete until COMPLETE.json exists.\n')
        errors=destination/'private-command-errors.log'
        print('Backup directory: '+str(destination),flush=True)
        db=v['name']+'-db'
        print('Saving PostgreSQL roles and database ...',flush=True)
        capture(['podman','exec',db,'pg_dumpall','--username=keycloak','--no-password','--globals-only'],
                destination/'postgres-globals.sql',errors)
        capture(['podman','exec',db,'pg_dump','--username=keycloak','--no-password',
                 '--format=custom','--dbname=keycloak'],destination/'keycloak.dump',errors)
        with (destination/'keycloak.dump').open('rb') as stream:
            k.need(stream.read(5)==b'PGDMP','invalid_dump_header')
        capture(['podman','exec','-i',db,'pg_restore','--list'],destination/'dump-contents.txt',errors,
                source=destination/'keycloak.dump')
        k.need((destination/'postgres-globals.sql').stat().st_size>0 and
               (destination/'dump-contents.txt').stat().st_size>0,'empty_backup')
        print('Saving private lab configuration and container metadata ...',flush=True)
        state_archive(root,files,destination/'keycloak-lab-state.tar.gz')
        save(destination/'containers-private.json',{'database':database,'keycloak':server})
        capture(['podman','volume','inspect',v['name']+'-db'],destination/'volume-private.json',errors)
        capture(['podman','network','inspect',v['name']],destination/'network-private.json',errors)
        capture(['podman','version','--format','json'],destination/'podman-version.json',errors)
        for kind in ('database','keycloak'):
            print('Saving pinned '+kind+' image (this can take several minutes) ...',flush=True)
            image=destination/(kind+'-image.tar')
            capture(['podman','save','--format','docker-archive','--output',str(image),v['images'][kind]],
                    destination/(kind+'-image-save.log'),errors,timeout=1800)
            k.need(image.is_file() and not image.is_symlink(),'image_archive_missing')
            image.chmod(0o600)
            with tarfile.open(image,'r:') as archive:
                k.need(archive.getmember('manifest.json').isfile(),'image_manifest_missing')
        # Preserve the exact operator implementation alongside the configuration.
        source=Path(__file__).resolve().parents[1]
        with tarfile.open(destination/'operator-scripts.tar.gz','x:gz') as archive:
            for path in sorted(source.rglob('*')):
                if '__pycache__' in path.parts or path.suffix in ('.pyc','.pyo'):continue
                k.need(not path.is_symlink(),'operator_source_symlink')
                if not path.is_file():continue
                raw=path.read_bytes();info=tarfile.TarInfo('scripts/'+path.relative_to(source).as_posix())
                info.size=len(raw);info.mode=0o600;archive.addfile(info,io.BytesIO(raw))
        final=selected(root)
        k.need(final[0:2]==(v,plan) and k.fingerprint(final[2])==k.fingerprint(database)
               and k.fingerprint(final[3])==k.fingerprint(server), 'containers_changed_during_backup')
        k.need(snapshot(root)==files,'lab_files_changed_during_backup')
        k.w.write_new(destination/'RECOVERY.txt',RECOVERY.encode())
        for path in destination.iterdir():
            k.need(stat.S_ISREG(path.lstat().st_mode),'backup_file_shape')
            path.chmod(0o600)
            with path.open('rb') as stream:os.fsync(stream.fileno())
        hashes={p.name:sha(p) for p in sorted(destination.iterdir()) if p.name!='INCOMPLETE'}
        save(destination/'COMPLETE.json',dict(schema=1,status='backup_created',
             captured_utc=datetime.now(timezone.utc).isoformat(),source_state=str(root),
             lab_name=v['name'],images=v['images'],files=hashes,
             database_format='pg_dump_custom',globals_included=True,images_included=True,
             validation='pg_restore_list_and_file_hashes',restore_drill_passed=False,
             encrypted_by_this_tool=False,anka_authority_snapshot=False))
        (destination/'INCOMPLETE').unlink();k.w.sync_dir(destination)
        print('Backup complete: '+str(destination),flush=True)
        print('Contains passwords/private keys. Keep outside Git on encrypted storage.')
        print('Dump structure checked; a full isolated restore has not been tested.')
        return destination


RECOVERY = '''PRIVATE KEYCLOAK / POSTGRESQL BACKUP

Check COMPLETE.json and absence of INCOMPLETE before treating this as complete.
Verify the SHA-256 values in COMPLETE.json before restoring. The dump was checked
using pg_restore --list; this is not a full restore drill or a proof that every
database object restores. Keep a copy on encrypted independent storage.

Contents: keycloak.dump (custom PostgreSQL dump), postgres-globals.sql (roles and
password hashes), private lab configuration tarball, image docker archives,
container/network/volume metadata, and the operator source scripts.

Recovery should first use an ISOLATED new network and EMPTY PostgreSQL volume,
with the saved PostgreSQL image loaded using podman load. Bootstrap that test
cluster with a different administrator name so restoring the keycloak role does
not conflict. Restore globals with psql --no-psqlrc --set ON_ERROR_STOP=on, then
use pg_restore --exit-on-error --create against the postgres database. Do not run
restore or --clean against the live database. Start the saved Keycloak image only
after the database is restored, using the upgraded saved environment and TLS
mounts, without --import-realm. Use an isolated test port during validation.

Unpack lab files privately (directory 0700, files 0600). Database credentials,
realm data, client secrets, passwords, TLS keys and CA keys are sensitive.
Do not upload this backup or commit it to Git.

The original lab manifest/upgrade plan pins old container IDs and host paths.
Recreated containers will not pass the existing upgrade helper unchanged. Their
new selection needs explicit operator-reviewed recovery; do not edit IDs/hashes
just to bypass that check. This backup does not automate that recovery or prove
independent anti-rollback protection.

Scope is the Keycloak/PostgreSQL lab. Separate Anka machine, credential issuer,
authority provider databases, root-installed selections and consumed boot attempts
are NOT a coordinated snapshot here. Do not roll back those systems together by
copying directories. Anka identity/authority recovery is a separate procedure.
Persistent PostgreSQL data is included; volatile server caches are not.
'''


def verify(directory):
    k.w.private_dir(directory)
    k.need(not (directory/'INCOMPLETE').exists(),'incomplete_backup')
    value=json.loads(k.w.read_file(directory/'COMPLETE.json')[0])
    k.need(value.get('schema')==1 and value.get('status')=='backup_created' and
           type(value.get('files')) is dict and bool(value['files']),'backup_manifest')
    k.need(set(p.name for p in directory.iterdir())==set(value['files'])|{'COMPLETE.json'},'backup_file_set')
    for name,digest in value['files'].items():
        k.need(type(name) is str and Path(name).name==name and name not in ('.','..') and
               type(digest) is str and len(digest)==64,'backup_manifest')
        path=directory/name
        k.need(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode),'backup_file_shape')
        k.need(sha(path)==digest,'backup_checksum_mismatch')
    print('Backup file integrity verified. This is not a full database restore test.')


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,default=Path('target/keycloak-login-01'))
    parser.add_argument('--output',type=Path)
    parser.add_argument('--verify',type=Path,help='Only check a completed backup and its file hashes.')
    args=parser.parse_args()
    destination=args.output or Path.home()/'AnkaBackups'/('keycloak-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+secrets.token_hex(3))
    try:
        if args.verify is not None:
            k.need(args.output is None,'arguments');verify(args.verify.absolute())
        else:backup(args.state.absolute(),destination)
        return 0
    except (Exception,KeyboardInterrupt) as error:
        reason=str(error) if isinstance(error,k.Refused) else 'operation_failed'
        print('Backup stopped: '+reason+'. Services were not stopped or changed.',file=sys.stderr)
        print('Keep any partial backup private; it is not complete without COMPLETE.json and with INCOMPLETE removed.',file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())
