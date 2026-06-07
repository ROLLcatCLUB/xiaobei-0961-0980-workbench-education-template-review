import argparse,json,zipfile
from pathlib import Path
CODE='0980B'; TITLE='WORKBENCH_CONTEXT_RENDER_SLOT_VIEWMODEL_CONTRACT'; SLUG='workbench_context_render_slot_viewmodel_contract_0980B'; PREFIX=CODE+'_'+TITLE+'_'; MARKER='ALL_0980B_WORKBENCH_CONTEXT_RENDER_SLOT_VIEWMODEL_CONTRACT_CHECKS_OK'
FALSE_KEYS=['visible_ui_apply_performed', 'frontend_modified', 'backend_modified', 'provider_called', 'provider_context_injection', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'route_created', 'endpoint_created', 'active_field_scheme_created', 'template_registry_written', 'teacher_profile_written', 'student_data_read', 'feishu_read', 'env_secret_read', 'scoring_created', 'export_created', 'deploy_created', 'template_recommendation_interaction_enabled', 'template_preference_written', 'runtime_adapter_created', 'new_button_enabled', 'new_click_handler_created']
RENDER_TYPES=['task_candidate', 'template_recommendation', 'field_progress', 'candidate_revision', 'package_status', 'permission_notice']
def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def ext(root, explicit):
    if explicit: return Path(explicit)
    r=root/'reports'/PREFIX.rstrip('_')
    if r.exists(): return r
    rm=sorted((root/'reports').glob(PREFIX+'*')) if (root/'reports').exists() else []
    if rm: return rm[-1]
    e=root.parent/'xiaobei-core-external-reports'; m=sorted(e.glob(PREFIX+'*')) if e.exists() else []
    if m: return m[-1]
    raise SystemExit('external report dir missing')
def assert_false(o,l):
    bad=[k for k in FALSE_KEYS if o.get(k) is not False]
    if bad: raise AssertionError(l+' flags not false '+str(bad))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir'); a=ap.parse_args(); root=Path(a.root).resolve(); ex=ext(root,a.external_dir).resolve()
    contract=load(root/'docs/foundation'/(SLUG+'.json')); schema=load(root/'docs/foundation/workbench_context_render_slot_viewmodel_schema_0980B.json'); sample=load(root/'outputs/workbench_context_render_slot_0980B/context_render_slot_viewmodel_sample_0980B.json'); result=load(ex/(SLUG+'_result.json')); checklist=load(ex/(SLUG+'_checklist.json')); manifest=load(ex/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]: assert_false(obj,label)
    if contract.get('final_status')!='CONTRACT_PASS' or result.get('final_status')!='CONTRACT_PASS': raise AssertionError('status mismatch')
    source=load(root/'docs/foundation/workbench_task_list_topbar_placement_repair_0980A_R1.json')
    if source.get('final_status')!='PLACEMENT_REPAIR_PASS' or source.get('topbar_task_list_visible') is not True: raise AssertionError('0980A_R1 source mismatch')
    html=(root/'frontend/workbench/index.html').read_text(encoding='utf-8',errors='ignore'); js=(root/'frontend/workbench/workbench_focus_workspace_v1.js').read_text(encoding='utf-8',errors='ignore')
    if 'data-task-list-top-slot="0980A_R1"' not in html: raise AssertionError('topbar task list marker missing')
    if 'data-context-render-slot="0980A"' not in html and 'data-context-render-slot="0980A"' not in js: raise AssertionError('context slot marker missing')
    if schema.get('$id')!='workbench_context_render_slot_viewmodel_schema_0980B': raise AssertionError('schema id mismatch')
    if sample.get('slot_type')!='context_render_slot_viewmodel': raise AssertionError('sample slot type mismatch')
    got=[r.get('region_type') for r in sample.get('render_regions',[])]
    missing=[t for t in RENDER_TYPES if t not in got]
    if missing: raise AssertionError('missing render region types '+str(missing))
    policy=sample.get('interaction_policy',{})
    if policy.get('readonly') is not True or policy.get('provider_allowed') is not False or policy.get('memory_write_allowed') is not False or policy.get('template_registry_write_allowed') is not False or policy.get('requires_future_gate_for_actions') is not True: raise AssertionError('interaction policy unlocked')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if '\\' in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zp=ex/manifest.get('zip_file',SLUG+'_review_package.zip')
    if not zp.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zp,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
