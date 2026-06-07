import argparse, hashlib, json, zipfile
from pathlib import Path
CODE='0975C'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_PRESENTATION_VIEWMODEL_CANDIDATE_APPLY'
SLUG='template_preference_workbench_visible_presentation_viewmodel_candidate_apply_0975C'
EXPECTED_STATUS='PASS'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0975C_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_PRESENTATION_VIEWMODEL_CANDIDATE_APPLY_CHECKS_OK'
FALSE_KEYS=['visible_presentation_apply_performed', 'workbench_ui_modified', 'frontend_modified', 'frontend_workbench_index_modified', 'index_html_modified', 'workbench_route_created', 'presentation_component_created', 'visible_card_created', 'visible_panel_created', 'runtime_consumption_performed', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_import_created', 'runtime_adapter_created', 'route_created', 'endpoint_created', 'backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'scoring_created', 'export_created', 'deploy_created', 'sidecar_file_modified', 'sidecar_file_rewritten', 'sidecar_file_deleted', 'absolute_path_used', 'parent_traversal_used', 'workbench_visible_binding_created', 'presentation_route_created', 'provider_packet_created', 'memory_candidate_created', 'active_memory_created', 'approved_context_preview_created']
def load_json(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/'reports'/PREFIX.rstrip('_')
    if reports.exists(): return reports
    ext_root=root.parent/'xiaobei-core-external-reports'
    matches=sorted(ext_root.glob(PREFIX+'*')) if ext_root.exists() else []
    if matches: return matches[-1]
    raise SystemExit('external report dir missing for '+PREFIX)
def assert_false(obj,label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad: raise AssertionError(label+' forbidden flags not false: '+str(bad))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/(SLUG+'.json')); result=load_json(external/(SLUG+'_result.json')); checklist=load_json(external/(SLUG+'_checklist.json')); manifest=load_json(external/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]: assert_false(obj,label)
    if contract.get('final_status')!=EXPECTED_STATUS or result.get('final_status')!=EXPECTED_STATUS: raise AssertionError('status mismatch')
    source_a=load_json(root/'docs/foundation/template_preference_workbench_visible_presentation_scope_contract_0975A.json')
    if source_a.get('final_status')!='CONTRACT_PASS': raise AssertionError('0975A mismatch')
    if CODE in ['0975C','0975D','0975E','0975F']:
        vm_path=root/'outputs/template_preference_workbench_presentation_0975C/visible_presentation_viewmodel_candidate_0975C.json'
        vm=load_json(vm_path); sha=hashlib.sha256(vm_path.read_bytes()).hexdigest()
        if vm.get('viewmodel_candidate_created') is not True or vm.get('visible_presentation_apply_performed') is not False: raise AssertionError('viewmodel boundary mismatch')
        if len(vm.get('cards',[]))!=2 or any(c.get('readonly') is not True for c in vm.get('cards',[])): raise AssertionError('cards mismatch')
        if contract.get('viewmodel_sha256') and contract.get('viewmodel_sha256')!=sha: raise AssertionError('vm sha mismatch')
        assert_false(vm,'viewmodel')
    if CODE in ['0975D','0975E','0975F']:
        smoke=load_json(root/'outputs/template_preference_workbench_presentation_0975D/visible_presentation_viewmodel_smoke_0975D.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE in ['0975E','0975F']:
        gate=load_json(root/'outputs/template_preference_workbench_presentation_0975E/ui_apply_gate_0975E.json')
        if gate.get('ui_apply_allowed_now') is not False or gate.get('ui_apply_scope_allowed_next') is not True: raise AssertionError('gate mismatch')
        assert_false(gate,'ui_gate')
    if CODE=='0975F':
        seal=load_json(root/'outputs/template_preference_workbench_presentation_0975F/visible_presentation_candidate_v0_seal_0975F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0976A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_APPLY_SCOPE_CONTRACT': raise AssertionError('seal mismatch')
        assert_false(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file',SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
