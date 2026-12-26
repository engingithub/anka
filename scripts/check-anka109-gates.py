#!/usr/bin/env python3
"""Run Phase 10.9 through 11.0 formal gates; unchanged 10.7/10.8 gates are not repeated.

Positive assertions must pass and every hostile assertion must be explicitly
DISPROVED. Unknown, missing witnesses, import errors and timeouts fail closed.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

T1_PAIRS = ('anka109_recognition', 'anka109_enrollment', 'anka109_grant_admission')

T2_PAIRS = ('anka109_persistence', 'anka109_reboot')
BACKEND_PAIRS = ('anka110_durable_record',)
PROTOCOL_PAIRS = ('anka110_persistence_protocol',)
EVIDENCE_PAIRS = ('anka110_evidence_admission',)
PROVIDER_PAIRS = ('anka110_evidence_provider',)

GUARDED_PAIRS = ('anka110_guarded_transport',)

BINDER_PAIRS = ('anka110_peer_binder',)

VERIFIER_PAIRS = ('anka110_caller_verifier',)
STORAGE_VERIFIER_PAIRS = ('anka110_storage_verifier',)


INTERACTIVE_CONSOLE_PAIRS = ('anka110_interactive_console',)
SOCKET_CAPACITY_PAIRS = ('anka110_socket_capacity',)


OUTBOUND_SELECT_PAIRS = ('anka110_outbound_select',)
STORED_LAUNCH_PAIRS = ('anka110_stored_launch',)
ARTIFACT_STORAGE_PAIRS = ('anka110_artifact_storage',)
COMPILER_STORAGE_BINDING_PAIRS = ('anka110_compiler_storage_binding',)
ARTIFACT_TRANSFER_PAIRS = ('anka110_artifact_transfer',)
ARTIFACT_TRANSPORT_PAIRS = ('anka110_artifact_transport',)
GUEST_ARTIFACT_PAIRS = ('anka110_guest_artifact',)
STORED_RETRIEVAL_PAIRS = ('anka110_stored_retrieval',)
ARTIFACT_READ_PAIRS = ('anka110_artifact_read',)
GUEST_DOWNLOAD_PAIRS = ('anka110_guest_download',)
STORED_RESTART_PAIRS = ('anka110_stored_restart',)
SCALAR_READ_PAIRS = ('anka110_scalar_read',)
KEYCLOAK_ADAPTER_PAIRS = ('anka110_keycloak_adapter',)
SERIALIZED_AUTHORITY_PAIRS = ('anka110_serialized_authority',)
KEYCLOAK_CONTROL_PAIRS = ('anka110_keycloak_control',)
LOCAL_GRANTS_PAIRS = ('anka110_local_grants',)
BOOT_READINESS_PAIRS = ('anka110_boot_readiness',)
INSTALLATION_ENROLLMENT_PAIRS = ('anka110_installation_enrollment',)
ENROLLMENT_PROVIDER_PAIRS = ('anka110_enrollment_provider',)
SETUP_ENROLLMENT_PAIRS = ('anka110_setup_enrollment',)
PROVIDER_CHECKPOINT_PAIRS = ('anka110_provider_checkpoint',)
HOSTED_BOOT_PAIRS = ('anka110_hosted_boot',)
RUNTIME_MIGRATION_PAIRS = ('anka110_runtime_migration',)
COMPILER_TRACE_PAIRS = ('anka110_compiler_trace',)
ORDINARY_FILE_PAIRS = ('anka110_ordinary_files',)
FILE_SNAPSHOT_PAIRS = ('anka110_file_snapshots',)
GUEST_FILE_PAIRS = ('anka110_guest_files',)
FILE_TOOL_PAIRS = ('anka110_file_tools',)
DIRECTORY_PAIRS = ('anka110_directories',)
DIVISION_REMAINDER_PAIRS = ('anka110_division_remainder',)
CPU_DIVISION_PAIRS = ('anka110_cpu_division',)
STRING_FOUNDATION_PAIRS = ('anka110_strings_representation',
                           'anka110_strings_lifetime')
STRING_SEMANTICS_PAIRS = ('anka110_strings_literals', 'anka110_strings_lowering',
                          'anka110_strings_scanning', 'anka110_strings_search',
                          'anka110_strings_memory', 'anka110_strings_copy',
                          'anka110_strings_tokenize', 'anka110_strings_duplicate',
                          'anka110_strings_returns', 'anka110_strings_calls')
CHECKED_INTEGER_PAIRS = tuple('anka110_checked_integer_' + f for f in ('types', 'add', 'subtract', 'multiply', 'effects'))
NATIVE_EVENT_PAIRS = tuple('anka110_native_event_' + f for f in ('authority', 'resources', 'mailbox', 'control', 'delivery', 'cancellation', 'session'))
OBJECT_CAST_PAIRS = tuple('anka110_object_casts_' + f for f in ('types','values','access','gnu','calls','reuse','resources'))
CONST_STRING_PAIRS = tuple('anka110_const_strings_' + f for f in ('interfaces','qualifiers','calls','access','scanning','effects','cranelift','resources','pointers','records'))
BOOL_PAIRS = tuple('anka110_bool_' + f for f in ('tokens','preprocessing','surface','values','storage','calls','resources'))
INLINE_FUNCTION_PAIRS = tuple('anka110_inline_functions_' + f for f in ('specifiers','declarations','linkage','identity','calls','resources'))
BIT_FIELD_PAIRS = tuple('anka110_bit_fields_' + f for f in ('types','layout','values','access','effects','aggregates','metadata','resources'))
UCHAR_PAIRS = tuple('anka110_uchar_' + f for f in ('types', 'decode', 'encode', 'effects', 'configuration', 'resources'))
BYTE_ACCESS_PAIRS = tuple('anka110_byte_access_' + f for f in ('routing', 'authority', 'effects', 'scan', 'copy', 'resources'))
NLS_PAIRS = tuple('anka110_nls_' + f for f in ('surface', 'configuration', 'binding', 'catalog', 'lookup', 'resources'))
INTEGER_HEADER_PAIRS = tuple('anka110_integer_header_' + f for f in ('types', 'limits', 'constants', 'configuration', 'portability', 'resources'))
ARRAY_COUNT_PAIRS = tuple('anka110_array_count_' + f for f in ('shape', 'operand', 'lowering', 'resources', 'surface'))
FILE_METADATA_PAIRS = tuple('anka110_file_metadata_' + f for f in ('identity', 'observation', 'handles', 'routing', 'artifact', 'time', 'compatibility', 'resources'))
SESSION_AUTHORITY_PAIRS = tuple('anka110_session_authority_' + f for f in ('identity', 'membership', 'authority', 'attachment', 'receipts', 'lifecycle', 'operations', 'resources', 'ne147'))
SIGNAL_ADAPTER_PAIRS = tuple('anka110_signal_adapter_' + f for f in ('surface', 'routing', 'dispatch', 'interrupt', 'boundary'))
STDIO_FORMATTING_PAIRS = tuple('anka110_' + family for family in (
    'stdio_resources', 'stdio_streams', 'stdio_transfers', 'stdio_buffers',
    'format_syntax', 'format_arguments', 'format_output', 'format_unicode',
    'format_plans', 'stdio_publication'))
CALL_PAIRS = ('anka110_calls_signatures', 'anka110_calls_layout', 'anka110_calls_storage', 'anka110_calls_targets', 'anka110_calls_variadics', 'anka110_calls_resources', 'anka110_calls_metadata', 'anka110_calls_publication')
COMPACT_EMISSION_PAIRS = ('anka110_compact_layout', 'anka110_compact_patches', 'anka110_compact_relocations', 'anka110_compact_metadata', 'anka110_compact_linking', 'anka110_compact_resources', 'anka110_compact_fixed_point', 'anka110_compact_publication')
UNIONS_LOCALE_PAIRS = ('anka110_union_layout', 'anka110_union_access', 'anka110_union_copy', 'anka110_character_classes', 'anka110_locale_selection', 'anka110_multibyte_state', 'anka110_wide_character', 'anka110_union_locale_resources', 'anka110_unicode_tables', 'anka110_locale_handles')
CHECKED_ADDRESSING_PAIRS = ('anka110_checked_addressing', 'anka110_checked_mapping')
TARGET_HEADER_PAIRS = ('anka110_target_types', 'anka110_target_errno', 'anka110_target_configuration', 'anka110_line_syntax', 'anka110_line_locations', 'anka110_target_header_resources', 'anka110_target_header_publication')
PRODUCER_REUSE_PAIRS = ('anka110_producer_reuse',)
STATIC_STORAGE_PAIRS = ('anka110_static_symbols', 'anka110_static_storage', 'anka110_static_initialization', 'anka110_static_relocations', 'anka110_static_lifetime', 'anka110_static_publication', 'anka110_static_resources', 'anka110_static_transport')
NANO_ADAPTER_PAIRS = ('anka110_nano_paths', 'anka110_nano_directory_streams', 'anka110_nano_file_streams', 'anka110_nano_metadata', 'anka110_nano_declarators', 'anka110_nano_type_identity', 'anka110_nano_adapter_resources', 'anka110_nano_header_bindings')
CONTROL_FLOW_PAIRS = ('anka110_control_targets', 'anka110_control_loops', 'anka110_control_switch', 'anka110_control_conditional', 'anka110_control_updates', 'anka110_control_pointers', 'anka110_control_resources', 'anka110_control_parsing')
TYPE_INTEGER_PAIRS = ('anka110_types_model', 'anka110_types_declarations', 'anka110_types_literals', 'anka110_types_conversions', 'anka110_types_arithmetic', 'anka110_compiler_source_limits', 'anka110_compiler_source_transport')
PREPROCESSING_PAIRS = ('anka110_preprocessing_continuations', 'anka110_preprocessing_conditionals', 'anka110_preprocessing_expressions', 'anka110_preprocessing_macros', 'anka110_preprocessing_operators', 'anka110_preprocessing_headers', 'anka110_preprocessing_resources')
STRUCTURE_INTEGRATION_PAIRS = ('anka110_structures_transport', 'anka110_structures_bootstrap', 'anka110_structures_accounting')
STRUCTURE_PAIRS = ('anka110_structures_layout', 'anka110_structures_initialization', 'anka110_structures_copy', 'anka110_structures_lifetime', 'anka110_structures_modules', 'anka110_structures_resources') + STRUCTURE_INTEGRATION_PAIRS
COMPARISON_PAIRS = ('anka110_comparisons',)
STORAGE_PROFILE_PAIRS = ('anka110_storage_profiles',)
UNARY_MINUS_PAIRS = ('anka110_unary_minus',)
SUBSCRIPT_PAIRS = ('anka110_subscript',)
MAIN_ENTRY_PAIRS = ('anka110_main_entry',)
SHORT_CIRCUIT_PAIRS = ('anka110_short_circuit',)
BOOTSTRAP_TABLE_PAIRS = ('anka110_bootstrap_tables',)
COMPILER_COMMENT_PAIRS = ('anka110_compiler_comments',)
COMPILER_FOUNDATION_PAIRS = ('anka110_compiler_data_model',
                             'anka110_compiler_value_copy',
                             'anka110_compiler_abi_compatibility')
BOOT_IDENTITY_PAIRS = ('anka110_boot_identity',)
SETUP_HANDOFF_PAIRS = ('anka110_setup_handoff',)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kleis', default='kleis')
    parser.add_argument('--kleis-root', default=os.environ.get('KLEIS_ROOT'),
                        help='directory containing stdlib/prelude.kleis; also sets KLEIS_ROOT')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--only-t1', action='store_true', help='run recognition, enrollment and grant admission')
    selection.add_argument('--only-t2', action='store_true', help='run persistence and reboot')
    selection.add_argument('--only-backend', action='store_true', help='run the Phase 10.10 durable backend refinement')
    selection.add_argument('--only-protocol', action='store_true', help='run the Phase 10.10 bounded persistence protocol')
    selection.add_argument('--only-evidence', action='store_true', help='run trusted evidence admission refinement')
    selection.add_argument('--only-provider', action='store_true', help='run bounded evidence registry and serialized provider use')
    selection.add_argument('--only-guarded-transport', action='store_true', help='run E5 transport ownership and guarded reply gate')
    selection.add_argument('--only-peer-binder', action='store_true', help='run E7 connection-bound caller admission')
    selection.add_argument('--only-caller-verifier', action='store_true', help='run E9 caller verifier evidence derivation')
    selection.add_argument('--only-storage-verifier', action='store_true', help='run E11 storage server verification before send and at EOF')
    selection.add_argument('--only-interactive-console', action='store_true', help='Q06.4 protected interactive console semantics')
    selection.add_argument('--only-socket-capacity', action='store_true', help='run configurable typed socket capacity refinement')
    selection.add_argument('--only-outbound-select', action='store_true', help='active storage connection and write-half-close')
    selection.add_argument('--only-stored-launch', action='store_true', help='ordinary live and post-reboot durable-image launch')
    selection.add_argument('--only-artifact-storage', action='store_true', help='durable artifact staging, finalization and reference publication')
    selection.add_argument('--only-compiler-storage-binding', action='store_true', help='receipt-bound durable compiler artifact export')
    selection.add_argument('--only-artifact-transfer', action='store_true', help='bounded artifact upload framing and dispatch')
    selection.add_argument('--only-artifact-transport', action='store_true', help='serialized artifact TCP transport and guarded disclosure')
    selection.add_argument('--only-guest-artifact', action='store_true', help='CC2 guest artifact upload through typed socket and NIC')
    selection.add_argument('--only-stored-retrieval', action='store_true', help='bounded stored-envelope retrieval and fresh live-launch admission')
    selection.add_argument('--only-artifact-read', action='store_true', help='bounded artifact read wire framing and guarded disclosure')
    selection.add_argument('--only-guest-download', action='store_true', help='charged guest download, contiguous range assembly and private validation')
    selection.add_argument('--only-stored-restart', action='store_true', help='independent service/guest restart, durable boot admission and fresh stored launch')
    selection.add_argument('--only-scalar-read', action='store_true', help='scalar Read/Fetch payload equivalence, exact snapshots and guarded cleanup')
    selection.add_argument('--only-keycloak-adapter', action='store_true', help='Keycloak observation, exact holder/scope binding and strict current-use boundary')
    selection.add_argument('--only-serialized-authority', action='store_true', help='single-owner authority barriers, exact-use ordering, replay and recovery')
    selection.add_argument('--only-keycloak-control', action='store_true', help='closed Keycloak control probe, exact completion and recovery boundaries')
    selection.add_argument('--only-local-grants', action='store_true', help='external identity freshness and locally serialized grant admission/revocation')
    selection.add_argument('--only-boot-readiness', action='store_true', help='trusted bootstrap dependency readiness; no boot authorization or attempt consumption')
    selection.add_argument('--only-installation-enrollment', action='store_true', help='authenticated installation enrollment, rotation, recovery and exact publication; no boot authority')
    selection.add_argument('--only-enrollment-provider', action='store_true', help='independent enrollment provider authority, durable fencing, atomic CAS and read-only outcomes; no boot authority')
    selection.add_argument('--only-setup-enrollment', action='store_true', help='live login, local permission, exact machine credential issuance and one-use candidate handoff; no boot authority')
    selection.add_argument('--only-compiler-trace', action='store_true', help='bounded compiler trace configuration and provenance retirement')
    selection.add_argument('--only-cpu-division', action='store_true', help='TC133 checked CPU DIV/REM instruction refinement; formal only')
    selection.add_argument('--only-string-foundations', action='store_true', help='TC134 C byte-literal layout and authenticated bounded lifetime; formal only')
    selection.add_argument('--only-string-semantics', action='store_true', help='TC134 literal decoder/lowering and byte-string library semantics; formal only')
    selection.add_argument('--only-object-casts', action='store_true', help='TC160 protected explicit object-pointer conversions, formal only')
    selection.add_argument('--only-const-strings', action='store_true', help='TC159 const-correct string and memory interfaces, formal only')
    selection.add_argument('--only-bool', action='store_true', help='TC158 C23 bool, true and false keywords; formal only')
    selection.add_argument('--only-inline-functions', action='store_true', help='TC157 inline function specifiers and linkage; formal only')
    selection.add_argument('--only-bit-fields', action='store_true', help='TC156 protected scalar bit-fields; formal only')
    selection.add_argument('--only-uchar', action='store_true', help='TC154 Unicode character header and C32 conversions; formal only')
    selection.add_argument('--only-byte-access', action='store_true', help='BA155 protected byte access refinement; formal only')
    selection.add_argument('--only-nls', action='store_true', help='TC153 selected NLS interface and authority; formal only')
    selection.add_argument('--only-integer-header', action='store_true', help='TC152 truthful integer header exports; formal only')
    selection.add_argument('--only-array-count', action='store_true', help='TC151 checked fixed array counting; formal only')
    selection.add_argument('--only-file-metadata', action='store_true', help='FM150 native file metadata and artifact compatibility; formal only')
    selection.add_argument('--only-session-authority', action='store_true', help='SM149 protocol-independent session authority and NE147 refinement; formal only')
    selection.add_argument('--only-signal-adapter', action='store_true', help='SA148 user-space cooperative signal adapter; formal only')
    selection.add_argument('--only-native-events', action='store_true', help='NE147 native events and process control; formal only')
    selection.add_argument('--only-checked-integer', action='store_true', help='TC146 checked integer types, arithmetic and protected single evaluation; formal only')
    selection.add_argument('--only-stdio', action='store_true', help='TC145 protected stdio and checked formatting; formal only')
    selection.add_argument('--only-calls', action='store_true', help='TC144 call signatures, protected arguments, indirect calls and typed variadics; formal only')
    selection.add_argument('--only-compact-emission', action='store_true', help='TC143 four-byte emission, relocations, protected metadata and exact fixed-point contracts; formal only')
    selection.add_argument('--only-unions-locale', action='store_true', help='TC142 unions, byte/wide classification, locale and multibyte state; formal only')
    selection.add_argument('--only-checked-addressing', action='store_true', help='checked scalar addressing, full ranges and unambiguous mappings')
    selection.add_argument('--only-target-headers', action='store_true', help='TH141 target headers, errno, generated configuration, line control and policy; formal only')
    selection.add_argument('--only-producer-reuse', action='store_true', help='TC140 immutable producer reuse with fresh admission; formal only')
    selection.add_argument('--only-static-storage', action='store_true', help='TC140 globals/static storage, linkage, protected initialization and instance publication; formal only')
    selection.add_argument('--only-nano-adapters', action='store_true', help='TC139 file/directory adapter refinement, remaining declarators and selected budgets; formal only')
    selection.add_argument('--only-control-flow', action='store_true', help='TC138 loops, switch, conditional expressions, updates and selected compiler budgets; formal only')
    selection.add_argument('--only-types', action='store_true', help='TC137 types, declarations, integer semantics and configurable compiler source admission; formal only')
    selection.add_argument('--only-preprocessing', action='store_true', help='PP136 conditional, macro, splice, header and resource contracts; formal only')
    selection.add_argument('--only-structures-integration', action='store_true', help='TC135 concrete request, bootstrap propagation and complete scratch reservations; formal only')
    selection.add_argument('--only-structures', action='store_true', help='TC135 layouts, initialization, protected copies, lifetime, modules and resource policy; formal only')
    selection.add_argument('--only-strings', action='store_true', help='all TC134 string foundations and semantics; formal only')
    selection.add_argument('--only-division-remainder', action='store_true', help='TC133 signed int64 division/remainder, exception and evaluation contracts; formal only')
    selection.add_argument('--only-directories', action='store_true', help='DR132 protected directory namespace, enumeration and atomic publication; formal only')
    selection.add_argument('--only-file-tools', action='store_true', help='FT131 bounded supplied-capability cat and byte/newline wc; formal only')
    selection.add_argument('--only-guest-files', action='store_true', help='GF130 guest file handles, buffers, completions and cleanup; formal only')
    selection.add_argument('--only-file-snapshots', action='store_true', help='FS129 multi-handle snapshot and reclamation contracts; formal only')
    selection.add_argument('--only-ordinary-files', action='store_true', help='OF128 ordinary byte-file contracts; formal checks only')
    selection.add_argument('--only-comparisons', action='store_true', help='TC127 signed scalar greater-than comparisons')
    selection.add_argument('--only-storage-profiles', action='store_true', help='TC126 immutable storage profiles and atomic quota admission/refund')
    selection.add_argument('--only-unary-minus', action='store_true', help='TC125 scalar unary negation and protected operand rejection')
    selection.add_argument('--only-subscript', action='store_true', help='TC124 typed array subscripting and lvalue access')
    selection.add_argument('--only-main-entry', action='store_true', help='TC123 checked source/module-order-independent main entry')
    selection.add_argument('--only-short-circuit', action='store_true', help='TC122 short-circuit logical operators')
    selection.add_argument('--only-bootstrap-tables', action='store_true', help='BT121 explicit bootstrap table capacity')
    selection.add_argument('--only-compiler-comments', action='store_true', help='TC-1 comment scanner and include shielding')
    selection.add_argument('--only-compiler-foundations', action='store_true',
                           help='CF119 checked layouts, protected copying and ABI compatibility; formal only')
    selection.add_argument('--only-runtime-migration', action='store_true', help='reviewed runtime succession preserving enrollment and attempt history')
    selection.add_argument('--only-hosted-boot', action='store_true', help='hosted boot attempt consumption and admission')
    selection.add_argument('--only-boot-identity', action='store_true', help='full-width boot request, authority and durable-record identity refinement')
    selection.add_argument('--only-provider-checkpoint', action='store_true', help='full-width setup checkpoint and durable intent journal refinement')
    selection.add_argument('--only-setup-handoff', action='store_true', help='private live issuance handoff, exact identity/provider mapping and holder-bound access evidence; IE110 proposal only')
    parser.add_argument('--timeout', type=int, default=None,
                        help='seconds per theory file (default: 120; LG110/IE110/EP110/SU112/SU113 complete snapshots: 1800)')
    args = parser.parse_args()
    if args.timeout is not None and args.timeout <= 0:
        parser.error('--timeout must be positive')
    root = Path(__file__).resolve().parents[1]
    executable = str(Path(args.kleis).expanduser().resolve()) if '/' in args.kleis else args.kleis
    env = os.environ.copy()
    cwd = root
    if args.kleis_root:
        cwd = Path(args.kleis_root).expanduser().resolve()
        if not (cwd / 'stdlib/prelude.kleis').is_file():
            parser.error('--kleis-root/KLEIS_ROOT must contain stdlib/prelude.kleis')
        env['KLEIS_ROOT'] = str(cwd)
    all_ok = True
    pairs = (T1_PAIRS if args.only_t1 else T2_PAIRS if args.only_t2 else
             BACKEND_PAIRS if args.only_backend else PROTOCOL_PAIRS if args.only_protocol else
             EVIDENCE_PAIRS if args.only_evidence else PROVIDER_PAIRS if args.only_provider else GUARDED_PAIRS if args.only_guarded_transport else
             BINDER_PAIRS if args.only_peer_binder else VERIFIER_PAIRS if args.only_caller_verifier else
             STORAGE_VERIFIER_PAIRS if args.only_storage_verifier else
             INTERACTIVE_CONSOLE_PAIRS if args.only_interactive_console else
             SOCKET_CAPACITY_PAIRS if args.only_socket_capacity else
             OUTBOUND_SELECT_PAIRS if args.only_outbound_select else
             STORED_LAUNCH_PAIRS if args.only_stored_launch else
             ARTIFACT_STORAGE_PAIRS if args.only_artifact_storage else
             COMPILER_STORAGE_BINDING_PAIRS if args.only_compiler_storage_binding else
             ARTIFACT_TRANSFER_PAIRS if args.only_artifact_transfer else
             ARTIFACT_TRANSPORT_PAIRS if args.only_artifact_transport else
             GUEST_ARTIFACT_PAIRS if args.only_guest_artifact else
             STORED_RETRIEVAL_PAIRS if args.only_stored_retrieval else
             ARTIFACT_READ_PAIRS if args.only_artifact_read else
             GUEST_DOWNLOAD_PAIRS if args.only_guest_download else
             STORED_RESTART_PAIRS if args.only_stored_restart else
             SCALAR_READ_PAIRS if args.only_scalar_read else
             KEYCLOAK_ADAPTER_PAIRS if args.only_keycloak_adapter else
             SERIALIZED_AUTHORITY_PAIRS if args.only_serialized_authority else
             KEYCLOAK_CONTROL_PAIRS if args.only_keycloak_control else
             LOCAL_GRANTS_PAIRS if args.only_local_grants else
             BOOT_READINESS_PAIRS if args.only_boot_readiness else
             INSTALLATION_ENROLLMENT_PAIRS if args.only_installation_enrollment else
             ENROLLMENT_PROVIDER_PAIRS if args.only_enrollment_provider else
             SETUP_ENROLLMENT_PAIRS if args.only_setup_enrollment else
             COMPILER_TRACE_PAIRS if args.only_compiler_trace else
             CPU_DIVISION_PAIRS if args.only_cpu_division else
             OBJECT_CAST_PAIRS if args.only_object_casts else
             CONST_STRING_PAIRS if args.only_const_strings else
             BOOL_PAIRS if args.only_bool else
             INLINE_FUNCTION_PAIRS if args.only_inline_functions else
             BIT_FIELD_PAIRS if args.only_bit_fields else
             UCHAR_PAIRS if args.only_uchar else
             BYTE_ACCESS_PAIRS if args.only_byte_access else
             NLS_PAIRS if args.only_nls else
             INTEGER_HEADER_PAIRS if args.only_integer_header else
             ARRAY_COUNT_PAIRS if args.only_array_count else
             FILE_METADATA_PAIRS if args.only_file_metadata else
             SESSION_AUTHORITY_PAIRS if args.only_session_authority else
             SIGNAL_ADAPTER_PAIRS if args.only_signal_adapter else
             NATIVE_EVENT_PAIRS if args.only_native_events else
             CHECKED_INTEGER_PAIRS if args.only_checked_integer else
             STDIO_FORMATTING_PAIRS if args.only_stdio else
             CALL_PAIRS if args.only_calls else
             COMPACT_EMISSION_PAIRS if args.only_compact_emission else
             UNIONS_LOCALE_PAIRS if args.only_unions_locale else
             CHECKED_ADDRESSING_PAIRS if args.only_checked_addressing else
             TARGET_HEADER_PAIRS if args.only_target_headers else
             PRODUCER_REUSE_PAIRS if args.only_producer_reuse else
             STATIC_STORAGE_PAIRS if args.only_static_storage else
             NANO_ADAPTER_PAIRS if args.only_nano_adapters else
             CONTROL_FLOW_PAIRS if args.only_control_flow else
             TYPE_INTEGER_PAIRS if args.only_types else
             PREPROCESSING_PAIRS if args.only_preprocessing else
             STRUCTURE_INTEGRATION_PAIRS if args.only_structures_integration else
             STRUCTURE_PAIRS if args.only_structures else
             STRING_FOUNDATION_PAIRS if args.only_string_foundations else
             STRING_SEMANTICS_PAIRS if args.only_string_semantics else
             STRING_FOUNDATION_PAIRS + STRING_SEMANTICS_PAIRS if args.only_strings else
             DIVISION_REMAINDER_PAIRS if args.only_division_remainder else
             DIRECTORY_PAIRS if args.only_directories else
             FILE_TOOL_PAIRS if args.only_file_tools else
             GUEST_FILE_PAIRS if args.only_guest_files else
             FILE_SNAPSHOT_PAIRS if args.only_file_snapshots else
             ORDINARY_FILE_PAIRS if args.only_ordinary_files else
             COMPARISON_PAIRS if args.only_comparisons else
             STORAGE_PROFILE_PAIRS if args.only_storage_profiles else
             UNARY_MINUS_PAIRS if args.only_unary_minus else
             SUBSCRIPT_PAIRS if args.only_subscript else
             MAIN_ENTRY_PAIRS if args.only_main_entry else
             SHORT_CIRCUIT_PAIRS if args.only_short_circuit else
             BOOTSTRAP_TABLE_PAIRS if args.only_bootstrap_tables else
             COMPILER_COMMENT_PAIRS if args.only_compiler_comments else
             COMPILER_FOUNDATION_PAIRS if args.only_compiler_foundations else
             RUNTIME_MIGRATION_PAIRS if args.only_runtime_migration else
             HOSTED_BOOT_PAIRS if args.only_hosted_boot else
             BOOT_IDENTITY_PAIRS if args.only_boot_identity else
             PROVIDER_CHECKPOINT_PAIRS if args.only_provider_checkpoint else
             SETUP_HANDOFF_PAIRS if args.only_setup_handoff else
             T1_PAIRS + T2_PAIRS + BACKEND_PAIRS + PROTOCOL_PAIRS + EVIDENCE_PAIRS + PROVIDER_PAIRS + GUARDED_PAIRS + BINDER_PAIRS + VERIFIER_PAIRS + STORAGE_VERIFIER_PAIRS + SOCKET_CAPACITY_PAIRS + INTERACTIVE_CONSOLE_PAIRS + OUTBOUND_SELECT_PAIRS + STORED_LAUNCH_PAIRS + ARTIFACT_STORAGE_PAIRS + COMPILER_STORAGE_BINDING_PAIRS + ARTIFACT_TRANSFER_PAIRS + ARTIFACT_TRANSPORT_PAIRS + GUEST_ARTIFACT_PAIRS + STORED_RETRIEVAL_PAIRS + ARTIFACT_READ_PAIRS + GUEST_DOWNLOAD_PAIRS + STORED_RESTART_PAIRS + SCALAR_READ_PAIRS + KEYCLOAK_ADAPTER_PAIRS + SERIALIZED_AUTHORITY_PAIRS + KEYCLOAK_CONTROL_PAIRS + LOCAL_GRANTS_PAIRS + BOOT_READINESS_PAIRS + INSTALLATION_ENROLLMENT_PAIRS + ENROLLMENT_PROVIDER_PAIRS + SETUP_ENROLLMENT_PAIRS + SETUP_HANDOFF_PAIRS + PROVIDER_CHECKPOINT_PAIRS + BOOT_IDENTITY_PAIRS + RUNTIME_MIGRATION_PAIRS + HOSTED_BOOT_PAIRS + COMPILER_FOUNDATION_PAIRS + COMPILER_COMMENT_PAIRS + BOOTSTRAP_TABLE_PAIRS + SHORT_CIRCUIT_PAIRS + COMPILER_TRACE_PAIRS + SUBSCRIPT_PAIRS + MAIN_ENTRY_PAIRS + UNARY_MINUS_PAIRS + STORAGE_PROFILE_PAIRS + COMPARISON_PAIRS + ORDINARY_FILE_PAIRS + FILE_SNAPSHOT_PAIRS + GUEST_FILE_PAIRS + FILE_TOOL_PAIRS + DIRECTORY_PAIRS + DIVISION_REMAINDER_PAIRS + CPU_DIVISION_PAIRS + STRING_FOUNDATION_PAIRS + STRING_SEMANTICS_PAIRS + STRUCTURE_PAIRS + PREPROCESSING_PAIRS + TYPE_INTEGER_PAIRS + CONTROL_FLOW_PAIRS + NANO_ADAPTER_PAIRS + STATIC_STORAGE_PAIRS + PRODUCER_REUSE_PAIRS + TARGET_HEADER_PAIRS + CHECKED_ADDRESSING_PAIRS + UNIONS_LOCALE_PAIRS + COMPACT_EMISSION_PAIRS + CALL_PAIRS + STDIO_FORMATTING_PAIRS + CHECKED_INTEGER_PAIRS + NATIVE_EVENT_PAIRS + SIGNAL_ADAPTER_PAIRS + SESSION_AUTHORITY_PAIRS + FILE_METADATA_PAIRS + ARRAY_COUNT_PAIRS + INTEGER_HEADER_PAIRS + NLS_PAIRS + BYTE_ACCESS_PAIRS + UCHAR_PAIRS + BIT_FIELD_PAIRS + INLINE_FUNCTION_PAIRS + BOOL_PAIRS + CONST_STRING_PAIRS + OBJECT_CAST_PAIRS)
    for stem in pairs:
        for hostile in (False, True):
            path = root / 'theories' / (stem + ('_false_witnesses' if hostile else '') + '.kleis')
            try:
                source = path.read_text()
                names = re.findall(r'^example\s+"([^"]+)"', source, re.MULTILINE)
                if not names or len(names) != len(set(names)):
                    raise ValueError('missing or duplicate witness names')
                if stem in OBJECT_CAST_PAIRS:
                    print(f'TC160: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in CONST_STRING_PAIRS:
                    print(f'TC159: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in BOOL_PAIRS:
                    print(f'TC158: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in INLINE_FUNCTION_PAIRS:
                    print(f'TC157: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in BIT_FIELD_PAIRS:
                    print(f'TC156: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in UCHAR_PAIRS:
                    print(f'TC154: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in BYTE_ACCESS_PAIRS:
                    print(f'BA155: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in NLS_PAIRS:
                    print(f'TC153: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in INTEGER_HEADER_PAIRS:
                    print(f'TC152: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in ARRAY_COUNT_PAIRS:
                    print(f'TC151: checking {path.name} ({len(names)} witnesses)', flush=True)
                if stem in FILE_METADATA_PAIRS:
                    print(f'FM150: checking {path.name} ({len(names)} witnesses)', flush=True)
                result = subprocess.run([executable, 'test', str(path)], cwd=cwd, env=env,
                                        capture_output=True, text=True,
                                        timeout=args.timeout if args.timeout is not None else
                                        (1800 if stem in LOCAL_GRANTS_PAIRS + INSTALLATION_ENROLLMENT_PAIRS + ENROLLMENT_PROVIDER_PAIRS + SETUP_ENROLLMENT_PAIRS + SETUP_HANDOFF_PAIRS + PROVIDER_CHECKPOINT_PAIRS else 900 if stem in FILE_SNAPSHOT_PAIRS + GUEST_FILE_PAIRS + FILE_TOOL_PAIRS + DIRECTORY_PAIRS + FILE_METADATA_PAIRS + ARRAY_COUNT_PAIRS + INTEGER_HEADER_PAIRS + NLS_PAIRS + BYTE_ACCESS_PAIRS + UCHAR_PAIRS + BIT_FIELD_PAIRS + INLINE_FUNCTION_PAIRS + BOOL_PAIRS + CONST_STRING_PAIRS + OBJECT_CAST_PAIRS else 240 if stem in ORDINARY_FILE_PAIRS else 120))
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                print(f'FAIL: {path.name}: {error}', file=sys.stderr)
                all_ok = False
                continue
            output = result.stdout + result.stderr
            count = len(names)
            disproofs = output.count('Assertion disproved by Z3.')
            bad_diagnostic = re.search(r'Assertion (?:unknown|failed)|import error|parse error', output, re.I)
            if hostile:
                ok = (result.returncode == 1 and disproofs == count
                      and f'0/{count} examples passed ({count} failed)' in output
                      and not bad_diagnostic)
                detail = f'{disproofs}/{count} explicitly disproved'
            else:
                ok = (result.returncode == 0 and f'✅ {count} examples passed' in output
                      and not bad_diagnostic)
                detail = f'{count} positive witnesses'
            print(f'{"PASS" if ok else "FAIL"}: {path.name}: {detail}', flush=True)
            if not ok:
                print(f'Kleis exit status: {result.returncode}', file=sys.stderr, flush=True)
                print(output, flush=True)
            all_ok = all_ok and ok
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
