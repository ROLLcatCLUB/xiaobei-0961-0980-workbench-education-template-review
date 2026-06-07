import argparse, json, zipfile
from pathlib import Path
CODE='0979B'
TITLE='TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_PATCH_CANDIDATE_CONTRACT'
SLUG='template_preference_workbench_visible_ui_placement_repair_patch_candidate_contract_0979B'
PREFIX=CODE+'_'+TITLE+'_'
MARKER='ALL_0979B_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_PATCH_CANDIDATE_CONTRACT_CHECKS_OK'
FALSE_KEYS=['backend_modified', 'provider_called', 'provider_context_injection', 'memory_read', 'memory_write', 'memory_store_written', 'database_connected', 'database_written', 'route_created', 'endpoint_created', 'runtime_adapter_created', 'active_field_scheme_created', 'published_preset_scheme_created', 'draft_preference_committed', 'teacher_profile_written', 'student_data_read', 'feishu_read', 'env_secret_read', 'scoring_created', 'export_created', 'deploy_created', 'interaction_enabled', 'click_action_enabled']
def load_json(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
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
    if contract.get('final_status')!='CONTRACT_PASS' or result.get('final_status')!='CONTRACT_PASS': raise AssertionError('status mismatch')
    html=(root/'frontend/workbench/index.html').read_text(encoding='utf-8', errors='ignore')
    js=(root/'frontend/workbench/workbench_focus_workspace_v1.js').read_text(encoding='utf-8', errors='ignore')
    if 'data-template-preference-placement-repair="0979D"' not in html: raise AssertionError('html marker missing')
    if 'data-template-preference-placement-repair="0979D"' not in js: raise AssertionError('runtime marker missing')
    if '<span class="btn ghost" aria-disabled="true" data-template-preference-visible-summary="0979D"' not in js: raise AssertionError('readonly span missing')
    if 'data-fill="????????' in js or 'data-fill="????????' in js: raise AssertionError('template recommendation became executable')
    if '0979B' in ('0979E','0979F'):
        shot=root/'outputs/template_preference_workbench_ui_0979E/browser_smoke_0979E_stable.png'
        if not shot.exists() or shot.stat().st_size <= 0: raise AssertionError('screenshot missing')
        if contract.get('first_viewport_visible') is not True: raise AssertionError('first viewport visibility not true')
    entries=manifest.get('zip_entries',[])
    if len(entries)!=manifest.get('zip_entry_count'): raise AssertionError('zip count mismatch')
    if [n for n in entries if '\\' in n or n.startswith('/') or '..' in Path(n).parts]: raise AssertionError('unclean zip entries')
    zip_path=external/manifest.get('zip_file', SLUG+'_review_package.zip')
    if not zip_path.exists(): raise AssertionError('zip missing')
    with zipfile.ZipFile(zip_path,'r') as zf: names=zf.namelist()
    if sorted(names)!=sorted(entries): raise AssertionError('zip manifest mismatch')
    print(MARKER)
if __name__=='__main__': main()
