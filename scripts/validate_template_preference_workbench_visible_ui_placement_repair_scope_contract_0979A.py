import argparse, json, zipfile, hashlib
from pathlib import Path
CODE='0979A'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_SCOPE_CONTRACT'
SLUG='template_preference_workbench_visible_ui_placement_repair_scope_contract_0979A'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0979A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_SCOPE_CONTRACT_CHECKS_OK'
FALSE_KEYS=['placement_repair_apply_performed', 'new_visible_ui_apply_performed', 'new_workbench_ui_modified', 'new_frontend_modified', 'new_frontend_workbench_index_modified', 'new_index_html_modified', 'backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'route_created', 'endpoint_created', 'runtime_import_created', 'runtime_adapter_created', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_consumption_performed', 'interaction_enabled', 'button_enabled', 'draft_preference_committed', 'teacher_profile_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'scoring_created', 'export_created', 'deploy_created']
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
    if contract.get('final_status')!='CONTRACT_PASS' or result.get('final_status')!='CONTRACT_PASS': raise AssertionError('status mismatch')
    if contract.get('scope')!='placement_repair_scope_contract_only_no_apply': raise AssertionError('scope mismatch')
    if contract.get('placement_repair_allowed_now') is not False: raise AssertionError('repair allowed now must be false')
    if contract.get('placement_patch_candidate_allowed_next') is not True: raise AssertionError('patch candidate next must be true')
    if contract.get('placement_real_apply_allowed_next') is not False: raise AssertionError('real apply next must be false')
    if contract.get('interaction_enablement_allowed_next') is not False: raise AssertionError('interaction must remain false')
    source=load_json(root/'outputs/template_preference_workbench_ui_0978F/browser_smoke_v0_seal_0978F.json')
    if source.get('final_status')!='SEALED_WITH_PRODUCT_CAVEAT' or source.get('first_viewport_visible') is not False: raise AssertionError('0978F source mismatch')
    html=root/'frontend/workbench/index.html'
    if not html.exists(): raise AssertionError('workbench missing')
    text=html.read_text(encoding='utf-8',errors='ignore')
    if 'data-template-preference-recommendations="0977C"' not in text: raise AssertionError('current recommendation dom missing')
    screenshot=root/'outputs/template_preference_workbench_ui_0978B/browser_smoke_0978B.png'
    if not screenshot.exists() or screenshot.stat().st_size<=0: raise AssertionError('screenshot missing')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file',SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
