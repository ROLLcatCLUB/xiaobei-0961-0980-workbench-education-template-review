import argparse, json, zipfile
from pathlib import Path
CODE='0965A'; TITLE='PRESET_DRAFT_PREFERENCE_SELECTION_GATE_SCOPE_CONTRACT'; SLUG='preset_draft_preference_selection_gate_scope_contract_0965A'; EXPECTED_STATUS='CONTRACT_PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0965A_PRESET_DRAFT_PREFERENCE_SELECTION_GATE_SCOPE_CONTRACT_CHECKS_OK'; FALSE_KEYS=['real_agent_runtime_modified', 'agent_runtime_modified', 'provider_called', 'retrieval_enabled', 'provider_context_injection', 'memory_store_written', 'memory_read', 'memory_write', 'registry_store_written', 'preset_library_store_written', 'real_registry_entry_created', 'active_preset_scheme_created', 'published_preset_scheme_created', 'active_field_scheme_created', 'published_field_scheme_created', 'teacher_profile_written', 'draft_preference_written', 'draft_preference_committed', 'user_preference_store_written', 'agent_published', 'agent_activated', 'ordinary_teacher_activated', 'admin_publish_performed', 'admin_activation_performed', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'field_level_full_explanation_created', 'all_fields_explanation_created', 'formal_generation_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read']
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
    if contract.get("scope")!='preset_draft_preference_selection_candidate_only': raise AssertionError("scope mismatch")
    if contract.get("draft_preference_written") is not False or contract.get("draft_preference_committed") is not False: raise AssertionError("draft preference write boundary failed")
    if CODE in ['0965B','0965C','0965D','0965E','0965F']:
        schema=load_json(root/'docs/foundation/preset_draft_preference_selection_schema_0965B.json')
        for key in ['selection_id','candidate_status','teacher_confirmation_required','draft_preference_written','next_allowed_action']:
            if key not in schema.get('required',[]): raise AssertionError(f'schema missing {key}')
    if CODE in ['0965C','0965D','0965E','0965F']:
        fixtures=list((root/'samples/preset_draft_preference_0965C').glob('*.json'))
        if len(fixtures)!=3: raise AssertionError('fixture count mismatch')
    if CODE in ['0965D','0965E','0965F']:
        apply=load_json(root/'outputs/preset_draft_preference_0965D/readonly_draft_preference_selection_candidates_0965D.json')
        if apply.get('selection_candidate_count')!=1 or apply.get('blocked_action_count')!=1 or apply.get('inspect_only_count')!=1: raise AssertionError('candidate counts mismatch')
        assert_false(apply,'apply')
        cand=apply.get('selection_candidates',[])
        if len(cand)!=1 or cand[0].get('teacher_confirmation_required') is not True: raise AssertionError('confirmation gate missing')
    if CODE in ['0965E','0965F']:
        smoke=load_json(root/'outputs/preset_draft_preference_0965E/draft_preference_selection_smoke_0965E.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0965F':
        seal=load_json(root/'outputs/preset_draft_preference_0965F/draft_preference_selection_v0_seal_0965F.json')
        if seal.get('final_status')!='SEALED' or seal.get('draft_preference_written') is not False: raise AssertionError('seal boundary failed')
        if seal.get('next_stage')!='0966A_PRESET_DRAFT_PREFERENCE_CONFIRMATION_GATE': raise AssertionError('next stage mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
