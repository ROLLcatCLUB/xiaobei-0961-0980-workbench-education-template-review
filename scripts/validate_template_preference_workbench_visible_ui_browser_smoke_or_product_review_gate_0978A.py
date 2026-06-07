import argparse, json, zipfile, hashlib
from pathlib import Path
CODE='0978A'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_BROWSER_SMOKE_OR_PRODUCT_REVIEW_GATE'
SLUG='template_preference_workbench_visible_ui_browser_smoke_or_product_review_gate_0978A'
EXPECTED_STATUS='GATE_PASS'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0978A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_BROWSER_SMOKE_OR_PRODUCT_REVIEW_GATE_CHECKS_OK'
FALSE_KEYS=['backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'scoring_created', 'export_created', 'deploy_created', 'sidecar_file_modified', 'sidecar_file_rewritten', 'sidecar_file_deleted', 'absolute_path_used', 'parent_traversal_used', 'provider_packet_created', 'memory_candidate_created', 'active_memory_created', 'approved_context_preview_created', 'route_created', 'endpoint_created', 'runtime_import_created', 'runtime_adapter_created', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_consumption_performed', 'new_ui_apply_performed', 'new_frontend_modification_performed']
APPLY_KEYS=['visible_ui_apply_performed','workbench_ui_modified','frontend_modified','frontend_workbench_index_modified','index_html_modified','presentation_component_created','visible_card_created','visible_panel_created','workbench_visible_binding_created']
def load_json(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/'reports'/PREFIX.rstrip('_')
    if reports.exists(): return reports
    ext_root=root.parent/'xiaobei-core-external-reports'
    matches=sorted(ext_root.glob(PREFIX+'*')) if ext_root.exists() else []
    if matches: return matches[-1]
    raise SystemExit('external report dir missing for '+PREFIX)
def assert_flags(obj,label):
    bad_false=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad_false: raise AssertionError(label+' forbidden flags not false: '+str(bad_false))
    bad_true=[k for k in APPLY_KEYS if obj.get(k) is not True]
    if bad_true: raise AssertionError(label+' inherited apply flags not true: '+str(bad_true))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/(SLUG+'.json')); result=load_json(external/(SLUG+'_result.json')); checklist=load_json(external/(SLUG+'_checklist.json')); manifest=load_json(external/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]: assert_flags(obj,label)
    if contract.get('final_status')!=EXPECTED_STATUS or result.get('final_status')!=EXPECTED_STATUS: raise AssertionError('status mismatch')
    source=load_json(root/'outputs/template_preference_workbench_ui_0977F/real_apply_v0_seal_0977F.json')
    if source.get('final_status')!='SEALED': raise AssertionError('0977F not sealed')
    html=root/'frontend/workbench/index.html'
    if not html.exists(): raise AssertionError('workbench missing')
    text=html.read_text(encoding='utf-8',errors='ignore')
    for marker in ['data-template-preference-recommendations="0977C"','disabled aria-disabled="true"']:
        if marker not in text: raise AssertionError('html marker missing: '+marker)
    screenshot=root/'outputs/template_preference_workbench_ui_0978B/browser_smoke_0978B.png'
    if not screenshot.exists() or screenshot.stat().st_size<=0: raise AssertionError('screenshot missing')
    if CODE in ['0978C','0978D','0978E','0978F']:
        br=load_json(root/'outputs/template_preference_workbench_ui_0978C/browser_smoke_result_0978C.json')
        if br.get('screenshot_exists') is not True or br.get('dom_marker_checks_pass') is not True: raise AssertionError('browser result mismatch')
        if br.get('first_viewport_visible') is not False: raise AssertionError('expected first viewport caveat')
        assert_flags(br,'browser_result')
    if CODE in ['0978D','0978E','0978F']:
        pr=load_json(root/'outputs/template_preference_workbench_ui_0978D/product_review_gate_0978D.json')
        if pr.get('final_status')!='HOLD_FOR_PLACEMENT_REPAIR': raise AssertionError('product review mismatch')
        assert_flags(pr,'product_review')
    if CODE in ['0978E','0978F']:
        rd=load_json(root/'outputs/template_preference_workbench_ui_0978E/rollback_or_repair_decision_0978E.json')
        if rd.get('repair_next') is not True or rd.get('rollback_now') is not False: raise AssertionError('repair decision mismatch')
        assert_flags(rd,'repair_decision')
    if CODE=='0978F':
        seal=load_json(root/'outputs/template_preference_workbench_ui_0978F/browser_smoke_v0_seal_0978F.json')
        if seal.get('final_status')!='SEALED_WITH_PRODUCT_CAVEAT' or seal.get('next_stage')!='0979A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_SCOPE_CONTRACT': raise AssertionError('seal mismatch')
        assert_flags(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file',SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
