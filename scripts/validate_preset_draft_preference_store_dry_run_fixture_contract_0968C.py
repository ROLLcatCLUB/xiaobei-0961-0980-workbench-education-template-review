import argparse, json, zipfile
from pathlib import Path
CODE='0968C'; TITLE='PRESET_DRAFT_PREFERENCE_STORE_DRY_RUN_FIXTURE_CONTRACT'; SLUG='preset_draft_preference_store_dry_run_fixture_contract_0968C'; EXPECTED_STATUS='CONTRACT_PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0968C_PRESET_DRAFT_PREFERENCE_STORE_DRY_RUN_FIXTURE_CONTRACT_CHECKS_OK'; FALSE_KEYS=['real_store_created', 'store_written', 'preference_store_written', 'draft_preference_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'preset_library_store_written', 'memory_store_written', 'memory_read', 'memory_write', 'memory_candidate_created', 'memory_candidate_promoted', 'retrieval_enabled', 'provider_called', 'provider_context_injection', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'database_connected', 'database_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'ordinary_teacher_activated', 'agent_published', 'agent_activated', 'admin_publish_performed', 'admin_activation_performed', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created']
def load_json(path): return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/"reports"/PREFIX.rstrip("_")
    if reports.exists(): return reports
    ext_root=root.parent/"xiaobei-core-external-reports"; matches=sorted(ext_root.glob(PREFIX+"*")) if ext_root.exists() else []
    if matches: return matches[-1]
    raise SystemExit(f"external report dir missing for {PREFIX}")
def assert_false(obj,label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad: raise AssertionError(f"{label} forbidden flags not false: {bad}")
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",default="."); ap.add_argument("--external-dir",default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/"docs/foundation"/f"{SLUG}.json"); result=load_json(external/f"{SLUG}_result.json"); checklist=load_json(external/f"{SLUG}_checklist.json"); manifest=load_json(external/f"{SLUG}_manifest.json")
    if contract.get("final_status")!=EXPECTED_STATUS or result.get("final_status")!=EXPECTED_STATUS: raise AssertionError("final_status mismatch")
    for label,obj in [("contract",contract),("result",result),("checklist",checklist)]: assert_false(obj,label)
    if contract.get('scope')!='template_preference_store_scope_v0_contract_only': raise AssertionError('scope mismatch')
    if contract.get('not_memory_store') is not True or contract.get('memory_handoff_allowed_now') is not False: raise AssertionError('memory boundary failed')
    if contract.get('real_store_created') is not False or contract.get('store_written') is not False: raise AssertionError('store boundary failed')
    if len(contract.get('supported_template_domains',[])) < 7: raise AssertionError('template domain coverage too narrow')
    if CODE in ['0968B','0968C','0968D','0968E','0968F']:
        schema=load_json(root/'docs/foundation/preset_draft_preference_store_record_schema_0968B.json')
        for key in ['record_id','template_domain','preference_status','real_store_created','store_written','memory_store_written']:
            if key not in schema.get('required',[]): raise AssertionError(f'schema missing {key}')
    if CODE in ['0968C','0968D','0968E','0968F']:
        fixtures=list((root/'samples/preset_draft_preference_store_0968C').glob('*.json'))
        if len(fixtures)!=4: raise AssertionError('fixture count mismatch')
    if CODE in ['0968D','0968E','0968F']:
        scope=load_json(root/'outputs/preset_draft_preference_store_0968D/store_scope_readonly_preview_0968D.json'); preview=load_json(root/'outputs/preset_draft_preference_store_0968D/store_record_preview_0968D.json')
        if scope.get('not_memory_store') is not True or scope.get('real_store_created') is not False: raise AssertionError('scope preview mismatch')
        if preview.get('record_preview_count')!=3 or preview.get('rejected_fixture_count')!=1: raise AssertionError('preview count mismatch')
        assert_false(scope,'scope_preview'); assert_false(preview,'record_preview')
    if CODE in ['0968E','0968F']:
        smoke=load_json(root/'outputs/preset_draft_preference_store_0968E/store_scope_smoke_0968E.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0968F':
        seal=load_json(root/'outputs/preset_draft_preference_store_0968F/store_scope_v0_seal_0968F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0969A_PRESET_DRAFT_PREFERENCE_STORE_WRITE_APPLY_GATE': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
