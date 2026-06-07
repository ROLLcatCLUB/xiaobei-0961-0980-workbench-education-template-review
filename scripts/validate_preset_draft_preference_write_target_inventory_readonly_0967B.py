import argparse, json, zipfile
from pathlib import Path
CODE='0967B'; TITLE='PRESET_DRAFT_PREFERENCE_WRITE_TARGET_INVENTORY_READONLY'; SLUG='preset_draft_preference_write_target_inventory_readonly_0967B'; EXPECTED_STATUS='PASS'; PREFIX=f"{CODE}_{TITLE}_"; MARKER='ALL_0967B_PRESET_DRAFT_PREFERENCE_WRITE_TARGET_INVENTORY_READONLY_CHECKS_OK'; FALSE_KEYS=['write_apply_performed', 'draft_preference_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'real_preference_store_created', 'preference_store_written', 'registry_store_written', 'preset_library_store_written', 'memory_store_written', 'memory_read', 'memory_write', 'memory_candidate_created', 'provider_called', 'retrieval_enabled', 'provider_context_injection', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'active_preset_scheme_created', 'published_preset_scheme_created', 'ordinary_teacher_activated', 'agent_published', 'agent_activated', 'admin_publish_performed', 'admin_activation_performed', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created']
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
    if contract.get("scope")!='preset_draft_preference_write_apply_gate_only': raise AssertionError('scope mismatch')
    if contract.get('apply_allowed_now') is not False or contract.get('write_apply_allowed_next') is not False: raise AssertionError('apply boundary failed')
    if CODE in ['0967B','0967C','0967D','0967E','0967F']:
        inv=load_json(root/'outputs/preset_draft_preference_write_gate_0967B/write_target_inventory_0967B.json')
        if inv.get('candidate_write_target_found') is not False or inv.get('confirmed_preference_store_found') is not False: raise AssertionError('inventory should hold')
        assert_false(inv,'inventory')
    if CODE in ['0967C','0967D','0967E','0967F']:
        dec=load_json(root/'outputs/preset_draft_preference_write_gate_0967C/write_apply_decision_gate_0967C.json')
        if dec.get('final_decision')!='HOLD_NO_CONFIRMED_WRITE_TARGET' or dec.get('apply_allowed_now') is not False: raise AssertionError('decision mismatch')
        assert_false(dec,'decision')
    if CODE in ['0967E','0967F']:
        smoke=load_json(root/'outputs/preset_draft_preference_write_gate_0967E/write_gate_smoke_0967E.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE=='0967F':
        seal=load_json(root/'outputs/preset_draft_preference_write_gate_0967F/write_apply_gate_v0_seal_0967F.json')
        if seal.get('final_status')!='SEALED_WITH_HOLD' or seal.get('next_stage')!='0968A_PRESET_DRAFT_PREFERENCE_STORE_SCOPE_CONTRACT': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entry')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
