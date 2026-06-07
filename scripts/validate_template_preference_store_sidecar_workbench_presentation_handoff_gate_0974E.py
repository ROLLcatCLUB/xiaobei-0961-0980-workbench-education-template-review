import argparse, hashlib, json, zipfile
from pathlib import Path
CODE='0974E'
TITLE='TEMPLATE_PREFERENCE_STORE_SIDECAR_WORKBENCH_PRESENTATION_HANDOFF_GATE'
SLUG='template_preference_store_sidecar_workbench_presentation_handoff_gate_0974E'
EXPECTED_STATUS='GATE_PASS'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0974E_TEMPLATE_PREFERENCE_STORE_SIDECAR_WORKBENCH_PRESENTATION_HANDOFF_GATE_CHECKS_OK'
FALSE_KEYS=['runtime_consumption_performed', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_import_created', 'runtime_adapter_created', 'route_created', 'endpoint_created', 'frontend_modified', 'frontend_workbench_index_modified', 'backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'scoring_created', 'export_created', 'deploy_created', 'sidecar_file_modified', 'sidecar_file_rewritten', 'sidecar_file_deleted', 'absolute_path_used', 'parent_traversal_used', 'workbench_visible_binding_created', 'presentation_route_created', 'provider_packet_created', 'memory_candidate_created', 'active_memory_created', 'approved_context_preview_created']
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
    sidecar=root/'platform_core/template_preference_store_sidecar/template_preferences.v0.synthetic.json'
    if not sidecar.exists(): raise AssertionError('sidecar missing')
    sidecar_data=load_json(sidecar); sha=hashlib.sha256(sidecar.read_bytes()).hexdigest()
    if sidecar_data.get('synthetic_only') is not True or len(sidecar_data.get('records',[]))!=2: raise AssertionError('sidecar mismatch')
    if contract.get('source_sidecar_sha256')!=sha: raise AssertionError('sidecar sha mismatch')
    if CODE in ['0974C','0974D','0974E','0974F']:
        preview=load_json(root/'outputs/template_preference_sidecar_0974C/readonly_consumption_preview_0974C.json')
        if preview.get('readonly_consumption_preview_created') is not True or preview.get('local_mapper_read_performed') is not True: raise AssertionError('preview not created')
        if len(preview.get('records',[]))!=2: raise AssertionError('preview record mismatch')
        for r in preview.get('records',[]):
            if r.get('activation_allowed') is not False or r.get('provider_injection_allowed') is not False: raise AssertionError('preview boundary mismatch')
        assert_false(preview,'preview')
    if CODE in ['0974D','0974E','0974F']:
        smoke=load_json(root/'outputs/template_preference_sidecar_0974D/readonly_consumption_smoke_0974D.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE in ['0974E','0974F']:
        handoff=load_json(root/'outputs/template_preference_sidecar_0974E/workbench_presentation_handoff_gate_0974E.json')
        if handoff.get('workbench_presentation_allowed_now') is not False or handoff.get('workbench_presentation_allowed_next') is not True: raise AssertionError('handoff mismatch')
        assert_false(handoff,'handoff')
    if CODE=='0974F':
        seal=load_json(root/'outputs/template_preference_sidecar_0974F/readonly_consumption_v0_seal_0974F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0975A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_PRESENTATION_SCOPE_CONTRACT': raise AssertionError('seal mismatch')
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
