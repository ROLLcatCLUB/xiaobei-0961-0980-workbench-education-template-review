import argparse, hashlib, json, zipfile
from pathlib import Path
CODE='0974A'
TITLE='TEMPLATE_PREFERENCE_STORE_SIDECAR_READONLY_RUNTIME_CONSUMPTION_GATE'
SLUG='template_preference_store_sidecar_readonly_runtime_consumption_gate_0974A'
PREFIX=f'{CODE}_{TITLE}_'
MARKER='ALL_0974A_TEMPLATE_PREFERENCE_STORE_SIDECAR_READONLY_RUNTIME_CONSUMPTION_GATE_CHECKS_OK'
FALSE_KEYS=[
 'runtime_consumption_performed','sidecar_runtime_read_performed','agent_read_performed','workbench_read_performed',
 'runtime_import_created','runtime_adapter_created','route_created','endpoint_created','frontend_modified',
 'frontend_workbench_index_modified','backend_modified','runtime_modified','server_modified','provider_called',
 'provider_context_injection','retrieval_enabled','memory_read','memory_write','memory_store_written','database_connected',
 'database_written','real_store_created','preference_store_written','draft_preference_committed','teacher_profile_written',
 'user_preference_store_written','registry_store_written','active_preset_scheme_created','published_preset_scheme_created',
 'student_data_read','feishu_read','env_secret_read','real_classroom_log_read','formal_generation_created','scoring_created',
 'export_created','deploy_created','sidecar_file_modified','sidecar_file_rewritten','sidecar_file_deleted','absolute_path_used',
 'parent_traversal_used'
]
def load_json(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/'reports'/PREFIX.rstrip('_')
    if reports.exists(): return reports
    ext_root=root.parent/'xiaobei-core-external-reports'
    matches=sorted(ext_root.glob(PREFIX+'*')) if ext_root.exists() else []
    if matches: return matches[-1]
    raise SystemExit(f'external report dir missing for {PREFIX}')
def assert_false(obj,label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad: raise AssertionError(f'{label} forbidden flags not false: {bad}')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/f'{SLUG}.json')
    output=load_json(root/'outputs/template_preference_sidecar_0974A/readonly_runtime_consumption_gate_0974A.json')
    result=load_json(external/f'{SLUG}_result.json')
    checklist=load_json(external/f'{SLUG}_checklist.json')
    manifest=load_json(external/f'{SLUG}_manifest.json')
    for label,obj in [('contract',contract),('output',output),('result',result),('checklist',checklist)]:
        assert_false(obj,label)
    if contract.get('final_status')!='CONTRACT_PASS' or result.get('final_status')!='GATE_PASS': raise AssertionError('status mismatch')
    if contract.get('decision')!='ALLOW_NEXT_CONTRACT_ONLY' or result.get('decision')!='ALLOW_NEXT_CONTRACT_ONLY': raise AssertionError('decision mismatch')
    if contract.get('readonly_runtime_consumption_allowed_now') is not False: raise AssertionError('allowed now must be false')
    if contract.get('readonly_runtime_consumption_allowed_next') is not True: raise AssertionError('allowed next must be true')
    if contract.get('next_stage')!='0974B_TEMPLATE_PREFERENCE_STORE_SIDECAR_READONLY_CONSUMPTION_CONTRACT': raise AssertionError('next_stage mismatch')
    if contract.get('next_stage_requires_explicit_decision') is not True: raise AssertionError('next gate mismatch')
    seal=load_json(root/'outputs/template_preference_sidecar_0973F/actual_apply_v0_seal_0973F.json')
    if seal.get('final_status')!='SEALED': raise AssertionError('source seal not sealed')
    sidecar_path=root/'platform_core/template_preference_store_sidecar/template_preferences.v0.synthetic.json'
    if not sidecar_path.exists(): raise AssertionError('sidecar missing')
    sidecar=load_json(sidecar_path)
    sha=hashlib.sha256(sidecar_path.read_bytes()).hexdigest()
    if sha!=seal.get('sidecar_file_sha256') or sha!=contract.get('source_sidecar_sha256'): raise AssertionError('sidecar sha mismatch')
    if len(sidecar.get('records',[]))!=2 or len(sidecar.get('records',[]))!=contract.get('source_sidecar_record_count'): raise AssertionError('record count mismatch')
    if sidecar.get('synthetic_only') is not True or sidecar.get('not_database') is not True: raise AssertionError('sidecar synthetic flags mismatch')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file',f'{SLUG}_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
