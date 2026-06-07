import argparse, json, zipfile, hashlib
from pathlib import Path
CODE='0977A'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_REAL_APPLY_CONTRACT'
SLUG='template_preference_workbench_visible_ui_real_apply_contract_0977A'
EXPECTED_STATUS='CONTRACT_PASS'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0977A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_REAL_APPLY_CONTRACT_CHECKS_OK'
FALSE_KEYS=['backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'scoring_created', 'export_created', 'deploy_created', 'sidecar_file_modified', 'sidecar_file_rewritten', 'sidecar_file_deleted', 'absolute_path_used', 'parent_traversal_used', 'provider_packet_created', 'memory_candidate_created', 'active_memory_created', 'approved_context_preview_created', 'route_created', 'endpoint_created', 'runtime_import_created', 'runtime_adapter_created', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_consumption_performed']
TRUE_AFTER_KEYS=['visible_ui_apply_performed','workbench_ui_modified','frontend_modified','frontend_workbench_index_modified','index_html_modified','presentation_component_created','visible_card_created','visible_panel_created','workbench_visible_binding_created']
HTML_MARKERS=['data-template-preference-panel="0977C"','data-template-preference-recommendations="0977C"','\u8bfe\u524d\u5907\u8bfe\u9ed8\u8ba4\u65b9\u6848','\u5b66\u671f\u89c4\u5212\u9ed8\u8ba4\u65b9\u6848','\u4f5c\u4e3a\u8349\u7a3f\u4f7f\u7528']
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
def assert_true_after(obj,label):
    if CODE in ['0977C','0977D','0977E','0977F']:
        bad=[k for k in TRUE_AFTER_KEYS if obj.get(k) is not True]
        if bad: raise AssertionError(label+' apply flags not true: '+str(bad))
def check_html(root):
    p=root/'frontend/workbench/index.html'
    if not p.exists(): raise AssertionError('workbench index missing')
    text=p.read_text(encoding='utf-8',errors='ignore')
    for marker in HTML_MARKERS:
        if marker not in text: raise AssertionError('html marker missing: '+marker.encode('unicode_escape').decode('ascii'))
    if 'disabled aria-disabled="true"' not in text: raise AssertionError('disabled action missing')
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/(SLUG+'.json')); result=load_json(external/(SLUG+'_result.json')); checklist=load_json(external/(SLUG+'_checklist.json')); manifest=load_json(external/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]:
        assert_false(obj,label); assert_true_after(obj,label)
    if contract.get('final_status')!=EXPECTED_STATUS or result.get('final_status')!=EXPECTED_STATUS: raise AssertionError('status mismatch')
    source=load_json(root/'outputs/template_preference_workbench_ui_0976F/visible_ui_patch_candidate_v0_seal_0976F.json')
    if source.get('final_status')!='SEALED': raise AssertionError('0976F not sealed')
    if CODE in ['0977C','0977D','0977E','0977F']:
        sha=check_html(root)
        if contract.get('target_file_sha256_after')!=sha: raise AssertionError('html sha mismatch')
        apply_result=load_json(root/'outputs/template_preference_workbench_ui_0977C/real_apply_result_0977C.json')
        if apply_result.get('disabled_action_present') is not True or apply_result.get('visible_text_quality_ok') is not True: raise AssertionError('apply result mismatch')
    if CODE in ['0977D','0977E','0977F']:
        smoke=load_json(root/'outputs/template_preference_workbench_ui_0977D/real_apply_smoke_0977D.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke'); assert_true_after(smoke,'smoke')
    if CODE in ['0977E','0977F']:
        rollback=load_json(root/'outputs/template_preference_workbench_ui_0977E/rollback_readiness_0977E.json')
        if rollback.get('final_status')!='PASS' or rollback.get('manual_rollback_required') is not True: raise AssertionError('rollback mismatch')
        assert_false(rollback,'rollback'); assert_true_after(rollback,'rollback')
    if CODE=='0977F':
        seal=load_json(root/'outputs/template_preference_workbench_ui_0977F/real_apply_v0_seal_0977F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0978A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_BROWSER_SMOKE_OR_PRODUCT_REVIEW_GATE': raise AssertionError('seal mismatch')
        assert_false(seal,'seal'); assert_true_after(seal,'seal')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if chr(92) in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file',SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
