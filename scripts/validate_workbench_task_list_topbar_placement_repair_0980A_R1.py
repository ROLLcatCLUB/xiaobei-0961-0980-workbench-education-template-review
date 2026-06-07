import argparse,json,zipfile
from pathlib import Path
CODE='0980A_R1'; TITLE='WORKBENCH_TASK_LIST_TOPBAR_PLACEMENT_REPAIR'; SLUG='workbench_task_list_topbar_placement_repair_0980A_R1'; PREFIX=CODE+'_'+TITLE+'_'; MARKER='ALL_0980A_R1_WORKBENCH_TASK_LIST_TOPBAR_PLACEMENT_REPAIR_CHECKS_OK'
FALSE_KEYS=['backend_modified', 'provider_called', 'provider_context_injection', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'route_created', 'endpoint_created', 'active_field_scheme_created', 'template_registry_written', 'teacher_profile_written', 'student_data_read', 'feishu_read', 'env_secret_read', 'scoring_created', 'export_created', 'deploy_created', 'template_recommendation_interaction_enabled', 'template_preference_written']
def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def ext(root, explicit):
    if explicit: return Path(explicit)
    r=root/'reports'/PREFIX.rstrip('_')
    if r.exists(): return r
    e=root.parent/'xiaobei-core-external-reports'; m=sorted(e.glob(PREFIX+'*')) if e.exists() else []
    if m: return m[-1]
    raise SystemExit('external report dir missing')
def assert_false(o,l):
    bad=[k for k in FALSE_KEYS if o.get(k) is not False]
    if bad: raise AssertionError(l+' flags not false '+str(bad))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--external-dir'); a=ap.parse_args(); root=Path(a.root).resolve(); ex=ext(root,a.external_dir).resolve()
    c=load(root/'docs/foundation'/(SLUG+'.json')); r=load(ex/(SLUG+'_result.json')); ck=load(ex/(SLUG+'_checklist.json')); mf=load(ex/(SLUG+'_manifest.json'))
    for l,o in [('contract',c),('result',r),('checklist',ck)]: assert_false(o,l)
    if c.get('final_status')!='PLACEMENT_REPAIR_PASS' or r.get('final_status')!='PLACEMENT_REPAIR_PASS': raise AssertionError('status mismatch')
    html=(root/'frontend/workbench/index.html').read_text(encoding='utf-8',errors='ignore'); js=(root/'frontend/workbench/workbench_focus_workspace_v1.js').read_text(encoding='utf-8',errors='ignore')
    for s in ['data-task-list-top-slot="0980A_R1"','0980A-R1-task-list-top-slot','data-open="tasks"']:
        if s not in html: raise AssertionError('html missing '+s)
    if 'title.textContent = "' not in js or 'title.textContent = componentNameForState(currentState)' in js: raise AssertionError('right title not repaired')
    if 'titleBlock.insertAdjacentHTML("beforeend", componentSwitcher())' in js: raise AssertionError('right dropdown still inserted')
    shot=root/'outputs/workbench_task_list_context_slot_0980A_R1/browser_smoke_0980A_R1_fixed.png'
    if not shot.exists() or shot.stat().st_size<=0: raise AssertionError('screenshot missing')
    entries=mf.get('zip_entries',[])
    if len(entries)!=mf.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if '\\' in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zp=ex/mf.get('zip_file',SLUG+'_review_package.zip')
    if not zp.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zp,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
