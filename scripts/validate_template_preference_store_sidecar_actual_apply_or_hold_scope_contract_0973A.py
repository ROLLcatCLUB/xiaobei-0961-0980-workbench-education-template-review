import argparse, json, zipfile
from pathlib import Path
CODE='0973A'; TITLE='TEMPLATE_PREFERENCE_STORE_SIDECAR_ACTUAL_APPLY_OR_HOLD_SCOPE_CONTRACT'; SLUG='template_preference_store_sidecar_actual_apply_or_hold_scope_contract_0973A'; EXPECTED_STATUS='CONTRACT_PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0973A_TEMPLATE_PREFERENCE_STORE_SIDECAR_ACTUAL_APPLY_OR_HOLD_SCOPE_CONTRACT_CHECKS_OK'; FALSE_KEYS=['real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'memory_store_written', 'memory_read', 'memory_write', 'memory_candidate_created', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'database_connected', 'database_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'absolute_path_used', 'parent_traversal_used']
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
    if contract.get("final_status")!=EXPECTED_STATUS or result.get("final_status")!=EXPECTED_STATUS: raise AssertionError('final_status mismatch')
    for label,obj in [("contract",contract),("result",result),("checklist",checklist)]: assert_false(obj,label)
    if contract.get('scope')!='template_preference_store_sidecar_synthetic_actual_apply_only': raise AssertionError('scope mismatch')
    target=root/'platform_core/template_preference_store_sidecar/template_preferences.v0.synthetic.json'
    if CODE in ['0973C','0973D','0973E','0973F']:
        if not target.exists(): raise AssertionError('sidecar file missing after apply')
        sidecar=load_json(target)
        if sidecar.get('sidecar_version')!='template_preference_sidecar_v0' or len(sidecar.get('records',[]))!=2: raise AssertionError('sidecar content mismatch')
        assert_false(sidecar,'sidecar')
    if CODE in ['0973D','0973E','0973F']:
        smoke=load_json(root/'outputs/template_preference_sidecar_0973D/actual_apply_smoke_0973D.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0973F':
        seal=load_json(root/'outputs/template_preference_sidecar_0973F/actual_apply_v0_seal_0973F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0974A_TEMPLATE_PREFERENCE_STORE_SIDECAR_READONLY_RUNTIME_CONSUMPTION_GATE': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
