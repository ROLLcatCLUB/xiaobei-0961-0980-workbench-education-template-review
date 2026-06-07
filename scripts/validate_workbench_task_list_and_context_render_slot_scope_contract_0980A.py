import argparse, json, zipfile
from pathlib import Path
CODE='0980A'
TITLE='WORKBENCH_TASK_LIST_AND_CONTEXT_RENDER_SLOT_SCOPE_CONTRACT'
SLUG='workbench_task_list_and_context_render_slot_scope_contract_0980A'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0980A_WORKBENCH_TASK_LIST_AND_CONTEXT_RENDER_SLOT_SCOPE_CONTRACT_CHECKS_OK'
FALSE_KEYS=['backend_modified', 'provider_called', 'provider_context_injection', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'route_created', 'endpoint_created', 'active_field_scheme_created', 'template_registry_written', 'teacher_profile_written', 'student_data_read', 'feishu_read', 'env_secret_read', 'scoring_created', 'export_created', 'deploy_created', 'template_recommendation_interaction_enabled', 'template_preference_written']
def load_json(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/'reports'/PREFIX.rstrip('_')
    if reports.exists(): return reports
    ext=root.parent/'xiaobei-core-external-reports'
    matches=sorted(ext.glob(PREFIX+'*')) if ext.exists() else []
    if matches: return matches[-1]
    raise SystemExit('external report dir missing for '+PREFIX)
def assert_false(obj,label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad: raise AssertionError(label+' forbidden flags not false: '+str(bad))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir',default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/'docs/foundation'/(SLUG+'.json'))
    result=load_json(external/(SLUG+'_result.json'))
    checklist=load_json(external/(SLUG+'_checklist.json'))
    manifest=load_json(external/(SLUG+'_manifest.json'))
    for label,obj in [('contract',contract),('result',result),('checklist',checklist)]: assert_false(obj,label)
    if contract.get('final_status')!='CONTRACT_AND_MINIMAL_VISIBLE_APPLY_PASS': raise AssertionError('contract status mismatch')
    if result.get('final_status')!='CONTRACT_AND_MINIMAL_VISIBLE_APPLY_PASS': raise AssertionError('result status mismatch')
    html=(root/'frontend/workbench/index.html').read_text(encoding='utf-8', errors='ignore')
    js=(root/'frontend/workbench/workbench_focus_workspace_v1.js').read_text(encoding='utf-8', errors='ignore')
    css=(root/'frontend/workbench/workbench_compact_review_layout_v1.css').read_text(encoding='utf-8', errors='ignore')
    if 'data-open="tasks"' not in html: raise AssertionError('top task list tab missing')
    if 'data-workbench-task-status="0980A"' not in html: raise AssertionError('task status chip missing')
    if 'data-context-render-slot="0980A"' not in html: raise AssertionError('static context slot missing')
    if 'data-context-render-slot="0980A"' not in js: raise AssertionError('runtime context slot missing')
    if 'data-workbench-task-list-menu="0980A"' not in js: raise AssertionError('task list menu marker missing')
    if '\u5019\u9009\u4fee\u6539\u7ec4\u4ef6' in js or '\u5019\u9009\u4fee\u6539' in js: raise AssertionError('old candidate modify wording remains')
    if 'focus-render-slot-label' not in css: raise AssertionError('render slot css missing')
    shot=root/'outputs/workbench_task_list_context_slot_0980A/browser_smoke_0980A.png'
    if not shot.exists() or shot.stat().st_size<=0: raise AssertionError('screenshot missing')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if '\\' in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file', SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
