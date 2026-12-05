"""RM118 exact runtime succession binding; contains no mutation or trust discovery."""
from common import exact, need, digest, uint, hash_value, MAX

PROFILE = 'anka-runtime-migration-v1'


def validate(m):
    exact(m, {'schema','profile','origin','previous','next','record','policy',
              'version','serial','attempts','lane','selection'})
    need(type(m['schema']) is int and m['schema'] == 1 and m['profile'] == PROFILE,
         'runtime_migration_profile')
    for key in ('origin','previous','next','record','policy','lane','selection'):
        digest(m[key])
    uint(m['version'],1,MAX-1);uint(m['serial']);uint(m['attempts'])
    need(m['previous'] != m['next'], 'runtime_migration_unchanged')
    return m


def selected(profile, original_runtime):
    """Caller must authenticate the fixed host selection and actual executable.

    This preserves the enrollment-time draft. It is not a permission grant: the
    worker must still obtain current provider authorization for the exact policy.
    """
    digest(original_runtime)
    m = profile.get('runtime_migration')
    if m is None:
        need(profile['runtime'] == original_runtime, 'runtime_origin_changed')
    else:
        validate(m)
        need(m['origin'] == original_runtime and m['next'] == profile['runtime'] and
             m['record'] == hash_value(profile['record']), 'runtime_migration_binding')
