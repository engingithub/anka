import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import diagnose_keycloak_upgrade as d


class Checks(unittest.TestCase):
    def desired(self):return d.k.clients({'owner':'private-owner-marker'},'private-resource-secret')

    def test_exact_mapper_and_extra_false_default_are_distinguished(self):
        expected=self.desired()[1]['protocolMappers'];actual=copy.deepcopy(expected)
        actual[0]['id']='private-internal-id';actual[0]['config']['lightweight.claim']='false'
        value=d.mapper_report(actual,expected);row=value['rows'][0]
        self.assertTrue(all(x=='equal' for x in row['expected_config'].values()))
        self.assertEqual(row['additional_config'],{'lightweight.claim':'string_false'})
        self.assertNotIn('private-internal-id',json.dumps(value))

    def test_wrong_audience_and_missing_field_report_without_values(self):
        expected=self.desired()[1]['protocolMappers'];actual=copy.deepcopy(expected)
        actual[0]['config']['included.client.audience']='private-person-or-token'
        actual[0].pop('consentRequired')
        value=d.mapper_report(actual,expected);row=value['rows'][0]
        self.assertEqual(row['expected_config']['included.client.audience'],'different')
        self.assertEqual(row['expected_fields']['consentRequired'],'missing')
        self.assertNotIn('private-person-or-token',json.dumps(value))

    def test_unknown_mappers_fields_and_config_are_redacted(self):
        secret='secret-marker-never-print'
        actual=[{'name':secret,'protocolMapper':secret,secret:secret,
                 'config':{secret:secret,'claim.name':secret}}]
        value=d.mapper_report(actual,[])
        self.assertNotIn(secret,json.dumps(value))
        self.assertEqual(value['rows'][0]['unknown_config_key_count'],1)

    def test_report_only_reads_clients_after_admin_login(self):
        desired=self.desired()
        class Admin:
            def realm(self):pass
            def client(self,name):return next(x for x in desired if x['clientId']==name)
        with patch.object(d.k,'load',return_value=({}, {'owner':'private-owner-marker'})),patch.object(d.k,'Admin',return_value=Admin()):
            value=d.report(Path('/unused'))
        raw=json.dumps(value)
        self.assertNotIn('private-resource-secret',raw);self.assertNotIn('private-owner-marker',raw)
        self.assertEqual(len(value['clients']),2);self.assertFalse(value['configuration_changed'])

    def test_report_bounds_and_non_list_shape(self):
        self.assertEqual(d.mapper_report(None,[])['shape'],'not_a_list')
        value=d.mapper_report([{}]*100,[])
        self.assertEqual(len(value['rows']),32);self.assertTrue(value['truncated'])


if __name__=='__main__':unittest.main(verbosity=2)
