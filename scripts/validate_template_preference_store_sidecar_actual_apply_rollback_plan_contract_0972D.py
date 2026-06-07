import argparse, json, zipfile
from pathlib import Path
CODE='0972D'; TITLE='TEMPLATE_PREFERENCE_STORE_SIDECAR_ACTUAL_APPLY_ROLLBACK_PLAN_CONTRACT'; SLUG='template_preference_store_sidecar_actual_apply_rollback_plan_contract_0972D'; EXPECTED_STATUS='CONTRACT_PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0972D_TEMPLATE_PREFERENCE_STORE_SIDECAR_ACTUAL_APPLY_ROLLBACK_PLAN_CONTRACT_CHECKS_OK'; FALSE_KEYS=['sidecar_file_created', 'sidecar_file_written', 'actual_apply_performed', 'real_store_created', 'store_written', 'preference_store_written', 'draft_preference_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'memory_store_written', 'memory_read', 'memory_write', 'memory_candidate_created', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'database_connected', 'database_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'absolute_path_used', 'parent_traversal_used']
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
    if contract.get('scope')!='template_preference_store_sidecar_actual_apply_gate_only': raise AssertionError('scope mismatch')
    if contract.get('apply_allowed_now') is not False: raise AssertionError('apply now must be false')
    if CODE in ['0972B','0972C','0972D','0972E','0972F']:
        recheck=load_json(root/'outputs/template_preference_sidecar_0972B/actual_apply_preflight_recheck_0972B.json')
        if recheck.get('candidate_payload_record_count')!=2 or recheck.get('actual_apply_allowed_now') is not False: raise AssertionError('recheck mismatch')
        assert_false(recheck,'recheck')
    if CODE in ['0972C','0972D','0972E','0972F']:
        dec=load_json(root/'outputs/template_preference_sidecar_0972C/actual_apply_decision_gate_0972C.json')
        if dec.get('apply_allowed_now') is not False or dec.get('actual_apply_allowed_next') is not True: raise AssertionError('decision mismatch')
        assert_false(dec,'decision')
    if CODE in ['0972D','0972E','0972F']:
        rb=load_json(root/'outputs/template_preference_sidecar_0972D/actual_apply_rollback_plan_0972D.json')
        if rb.get('rollback_scope')!='synthetic_sidecar_file_only': raise AssertionError('rollback scope mismatch')
        assert_false(rb,'rollback')
    if CODE in ['0972E','0972F']:
        smoke=load_json(root/'outputs/template_preference_sidecar_0972E/actual_apply_gate_smoke_0972E.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0972F':
        seal=load_json(root/'outputs/template_preference_sidecar_0972F/actual_apply_gate_v0_seal_0972F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0973A_TEMPLATE_PREFERENCE_STORE_SIDECAR_ACTUAL_APPLY_OR_HOLD_SEAL': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
