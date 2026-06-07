import argparse, json, zipfile
from pathlib import Path
CODE='0966B'; TITLE='PRESET_DRAFT_PREFERENCE_CONFIRMATION_RECEIPT_SCHEMA_CONTRACT'; SLUG='preset_draft_preference_confirmation_receipt_schema_contract_0966B'; EXPECTED_STATUS='CONTRACT_PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0966B_PRESET_DRAFT_PREFERENCE_CONFIRMATION_RECEIPT_SCHEMA_CONTRACT_CHECKS_OK'; FALSE_KEYS=['provider_called', 'retrieval_enabled', 'provider_context_injection', 'memory_store_written', 'memory_read', 'memory_write', 'registry_store_written', 'preset_library_store_written', 'real_registry_entry_created', 'active_preset_scheme_created', 'published_preset_scheme_created', 'teacher_profile_written', 'draft_preference_written', 'draft_preference_committed', 'user_preference_store_written', 'agent_published', 'agent_activated', 'ordinary_teacher_activated', 'admin_publish_performed', 'admin_activation_performed', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'field_level_full_explanation_created', 'all_fields_explanation_created', 'formal_generation_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'memory_candidate_created']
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
    if contract.get("scope")!='preset_draft_preference_confirmation_receipt_candidate_only': raise AssertionError("scope mismatch")
    if contract.get("write_allowed_now") is not False or contract.get("draft_preference_written") is not False: raise AssertionError("write boundary failed")
    if CODE in ['0966B','0966C','0966D','0966E','0966F']:
        schema=load_json(root/'docs/foundation/preset_draft_preference_confirmation_receipt_schema_0966B.json')
        for key in ['confirmation_id','confirmation_status','write_allowed_now','write_allowed_next','draft_preference_written']:
            if key not in schema.get('required',[]): raise AssertionError(f'schema missing {key}')
    if CODE in ['0966C','0966D','0966E','0966F']:
        fixtures=list((root/'samples/preset_draft_preference_confirmation_0966C').glob('*.json'))
        if len(fixtures)!=3: raise AssertionError('fixture count mismatch')
    if CODE in ['0966D','0966E','0966F']:
        apply=load_json(root/'outputs/preset_draft_preference_confirmation_0966D/readonly_confirmation_receipt_candidates_0966D.json')
        if apply.get('confirmation_receipt_candidate_count')!=1 or apply.get('cancelled_count')!=1 or apply.get('blocked_action_count')!=1: raise AssertionError('receipt counts mismatch')
        if apply.get('write_allowed_now') is not False or apply.get('write_allowed_next_candidate_count')!=1: raise AssertionError('write gate counts mismatch')
        assert_false(apply,'apply')
    if CODE in ['0966E','0966F']:
        smoke=load_json(root/'outputs/preset_draft_preference_confirmation_0966E/confirmation_gate_smoke_0966E.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0966F':
        seal=load_json(root/'outputs/preset_draft_preference_confirmation_0966F/confirmation_gate_v0_seal_0966F.json')
        if seal.get('final_status')!='SEALED' or seal.get('write_allowed_now') is not False or seal.get('next_stage')!='0967A_PRESET_DRAFT_PREFERENCE_WRITE_APPLY_CONTRACT_OR_HOLD_GATE': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
