import argparse, hashlib, json, zipfile
from pathlib import Path
CODE='0976B'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PATCH_CANDIDATE_CONTRACT'
SLUG='template_preference_workbench_visible_ui_patch_candidate_contract_0976B'
EXPECTED_STATUS='CONTRACT_PASS'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0976B_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PATCH_CANDIDATE_CONTRACT_CHECKS_OK'
FALSE_KEYS=['visible_ui_apply_performed', 'workbench_ui_modified', 'frontend_modified', 'frontend_workbench_index_modified', 'index_html_modified', 'workbench_route_created', 'presentation_component_created', 'visible_card_created', 'visible_panel_created', 'runtime_consumption_performed', 'sidecar_runtime_read_performed', 'agent_read_performed', 'workbench_read_performed', 'runtime_import_created', 'runtime_adapter_created', 'route_created', 'endpoint_created', 'backend_modified', 'runtime_modified', 'server_modified', 'provider_called', 'provider_context_injection', 'retrieval_enabled', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'real_store_created', 'preference_store_written', 'draft_preference_committed', 'teacher_profile_written', 'user_preference_store_written', 'registry_store_written', 'active_preset_scheme_created', 'published_preset_scheme_created', 'student_data_read', 'feishu_read', 'env_secret_read', 'real_classroom_log_read', 'formal_generation_created', 'scoring_created', 'export_created', 'deploy_created', 'sidecar_file_modified', 'sidecar_file_rewritten', 'sidecar_file_deleted', 'absolute_path_used', 'parent_traversal_used', 'workbench_visible_binding_created', 'presentation_route_created', 'provider_packet_created', 'memory_candidate_created', 'active_memory_created', 'approved_context_preview_created']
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
def visible_text_has_placeholder(patch):
    panel=patch.get('panel',{})
    visible=[panel.get('title',''), panel.get('description','')]
    for card in panel.get('cards',[]):
        visible += [card.get('title',''), card.get('subtitle',''), card.get('status_label','')]
        visible.append(card.get('primary_action',{}).get('label',''))
        visible += [a.get('label','') for a in card.get('secondary_actions',[])]
    return any('????' in str(x) for x in visible)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/(SLUG+'.json')); result=load_json(external/(SLUG+'_result.json')); checklist=load_json(external/(SLUG+'_checklist.json')); manifest=load_json(external/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]: assert_false(obj,label)
    if contract.get('final_status')!=EXPECTED_STATUS or result.get('final_status')!=EXPECTED_STATUS: raise AssertionError('status mismatch')
    source_a=load_json(root/'docs/foundation/template_preference_workbench_visible_ui_apply_scope_contract_0976A.json')
    if source_a.get('final_status')!='CONTRACT_PASS': raise AssertionError('0976A mismatch')
    target=root/'frontend/workbench/index.html'
    if not target.exists(): raise AssertionError('workbench missing')
    if 'data-card="presetLibraryReadonly"' not in target.read_text(encoding='utf-8',errors='ignore'): raise AssertionError('anchor missing')
    if CODE in ['0976C','0976D','0976E','0976F']:
        patch_path=root/'outputs/template_preference_workbench_ui_0976C/visible_ui_patch_candidate_0976C.json'
        patch=load_json(patch_path); sha=hashlib.sha256(patch_path.read_bytes()).hexdigest()
        if patch.get('patch_candidate_created') is not True or patch.get('visible_ui_apply_performed') is not False: raise AssertionError('patch boundary mismatch')
        if patch.get('text_quality_repaired') is not True or patch.get('question_mark_placeholder_remaining') is not False: raise AssertionError('text repair mismatch')
        if visible_text_has_placeholder(patch): raise AssertionError('visible placeholder text remains')
        if len(patch.get('panel',{}).get('cards',[]))!=2: raise AssertionError('card count mismatch')
        assert_false(patch,'patch')
        if contract.get('patch_candidate_sha256') and contract.get('patch_candidate_sha256')!=sha: raise AssertionError('patch sha mismatch')
    if CODE in ['0976D','0976E','0976F']:
        smoke=load_json(root/'outputs/template_preference_workbench_ui_0976D/visible_ui_patch_candidate_smoke_0976D.json')
        if smoke.get('all_checks_pass') is not True or any(v is not True for v in smoke.get('checks',{}).values()): raise AssertionError('smoke failed')
        assert_false(smoke,'smoke')
    if CODE in ['0976E','0976F']:
        gate=load_json(root/'outputs/template_preference_workbench_ui_0976E/real_apply_gate_0976E.json')
        if gate.get('real_ui_apply_allowed_now') is not False or gate.get('real_ui_apply_contract_allowed_next') is not True: raise AssertionError('gate mismatch')
        assert_false(gate,'gate')
    if CODE=='0976F':
        seal=load_json(root/'outputs/template_preference_workbench_ui_0976F/visible_ui_patch_candidate_v0_seal_0976F.json')
        if seal.get('final_status')!='SEALED' or seal.get('next_stage')!='0977A_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_REAL_APPLY_CONTRACT': raise AssertionError('seal mismatch')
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
