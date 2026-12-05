#!/usr/bin/env python3
"""Read-only, redacted inspection of the two planned Keycloak clients.

Authenticates with the existing private operator credential; only GET requests
follow authentication. Does not create, update, remove or restart anything.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import keycloak_enrollment as k


MAPPER_TYPES = {'oidc-audience-mapper', 'oidc-usermodel-attribute-mapper',
                'oidc-usersessionmodel-note-mapper', 'oidc-hardcoded-claim-mapper',
                'oidc-audience-resolve-mapper', 'oidc-full-name-mapper',
                'oidc-usermodel-property-mapper', 'oidc-usermodel-realm-role-mapper',
                'oidc-usermodel-client-role-mapper'}
CONFIG_KEYS = {'included.client.audience','included.custom.audience','access.token.claim',
               'id.token.claim','introspection.token.claim','userinfo.token.claim',
               'lightweight.claim','access.tokenResponse.claim','claim.name',
               'jsonType.label','user.session.note','user.attribute'}
FIELDS = {'id','name','protocol','protocolMapper','consentRequired','consentText','config'}


def comparison(actual, expected):
    if type(actual) is not type(expected): return 'wrong_type'
    return 'equal' if actual == expected else 'different'


def scalar(value):
    if value is None: return 'null'
    if value is False: return 'boolean_false'
    if value is True: return 'boolean_true'
    if type(value) is str:
        if value == '': return 'empty_string'
        if value == 'true': return 'string_true'
        if value == 'false': return 'string_false'
        return 'other_string_redacted'
    return 'other_type_redacted'


def mapper_report(actual, expected):
    if type(actual) is not list:
        return {'shape':'not_a_list'}
    rows=[]
    for m in actual[:32]:
        if type(m) is not dict:
            rows.append({'shape':'not_an_object'}); continue
        match=[e for e in expected if e['name']==m.get('name')]
        row={'type':m.get('protocolMapper') if m.get('protocolMapper') in MAPPER_TYPES else 'unrecognized_redacted',
             'matches_expected_name':len(match)==1,
             'fields_present':sorted(set(m)&FIELDS), 'unknown_field_count':len(set(m)-FIELDS),
             'consentRequired':scalar(m.get('consentRequired')), 'consentText':scalar(m.get('consentText'))}
        config=m.get('config')
        if type(config) is not dict:
            row['config_shape']='not_an_object'
        else:
            row['config_keys_present']=sorted(set(config)&CONFIG_KEYS)
            row['unknown_config_key_count']=len(set(config)-CONFIG_KEYS)
            desired=match[0]['config'] if len(match)==1 else {}
            row['expected_config']={key:comparison(config[key],value) if key in config else 'missing'
                                    for key,value in desired.items()}
            row['additional_config']={key:scalar(config[key]) for key in sorted(set(config)&CONFIG_KEYS-set(desired))}
        if len(match)==1:
            e=match[0]
            row['expected_fields']={key:comparison(m[key],value) if key in m else 'missing'
                                    for key,value in e.items() if key!='config'}
        rows.append(row)
    return {'count':len(actual),'expected_count':len(expected),'rows':rows,'truncated':len(actual)>32}


def report(root):
    v,plan=k.load(root)
    admin=k.Admin(root,v); admin.realm()
    rows=[]
    # Secret value is neither needed nor fetched to compare mapper configuration.
    for desired in k.clients(plan, 'not-used-for-diagnostics'):
        actual=admin.client(desired['clientId'])
        row={'client':desired['clientId'],'present':actual is not None}
        if actual is not None:
            row['selected_fields']={key:comparison(actual[key],value) if key in actual else 'missing'
                for key,value in desired.items() if key not in ('secret','protocolMappers','attributes')}
            row['selected_attributes']={key:comparison(actual.get('attributes',{}).get(key),value)
                                      for key,value in desired['attributes'].items()}
            row['mappers']=mapper_report(actual.get('protocolMappers',[]),desired['protocolMappers'])
        rows.append(row)
    return dict(schema=1,status='diagnostic',configuration_changed=False,containers_changed=False,
                secrets_included=False,clients=rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state',type=Path,default=Path('target/keycloak-login-01'))
    args=p.parse_args();os.umask(0o077)
    try:
        root=args.state.absolute()
        with k.locked(root):value=report(root)
        print(json.dumps(value,indent=2,sort_keys=True));return 0
    except Exception:
        print('Diagnostic unavailable; private state preserved. No raw response or credential printed.',file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())
