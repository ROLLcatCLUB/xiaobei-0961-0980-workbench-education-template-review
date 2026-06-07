import argparse, json, zipfile, re
from pathlib import Path
CODE='0963C'
TITLE='WORKBENCH_PRESET_LIBRARY_VISIBLE_READONLY_APPLY_SEAL_OR_ROLLBACK'
SLUG='workbench_preset_library_visible_readonly_apply_seal_or_rollback_0963C'
EXPECTED_STATUS='SEALED'
PREFIX=f"{CODE}_{TITLE}_"
MARKER='ALL_0963C_WORKBENCH_PRESET_LIBRARY_VISIBLE_READONLY_APPLY_SEAL_OR_ROLLBACK_CHECKS_OK'
FALSE_KEYS=['route_created', 'import_created', 'backend_modified', 'runtime_modified', 'endpoint_created', 'server_modified', 'provider_called', 'retrieval_enabled', 'provider_context_injection', 'memory_store_written', 'memory_read', 'memory_write', 'registry_store_written', 'preset_library_store_written', 'real_registry_entry_created', 'active_preset_scheme_created', 'published_preset_scheme_created', 'agent_published', 'agent_activated', 'ordinary_teacher_activated', 'admin_publish_performed', 'admin_activation_performed', 'workbench_binding_store_written']

def load_json(path): return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def find_external(root, explicit):
    if explicit: return Path(explicit)
    reports=root/"reports"/PREFIX.rstrip("_")
    if reports.exists(): return reports
    ext_root=root.parent/"xiaobei-core-external-reports"
    matches=sorted(ext_root.glob(PREFIX+"*")) if ext_root.exists() else []
    if matches: return matches[-1]
    raise SystemExit(f"external report dir missing for {PREFIX}")
def assert_false(obj,label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad: raise AssertionError(f"{label} forbidden flags not false: {bad}")
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",default="."); ap.add_argument("--external-dir",default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/"docs/foundation"/f"{SLUG}.json"); result=load_json(external/f"{SLUG}_result.json"); checklist=load_json(external/f"{SLUG}_checklist.json"); manifest=load_json(external/f"{SLUG}_manifest.json")
    if contract.get("final_status")!=EXPECTED_STATUS or result.get("final_status")!=EXPECTED_STATUS: raise AssertionError("final_status mismatch")
    for label,obj in [("contract",contract),("result",result),("checklist",checklist)]: assert_false(obj,label)
    html=(root/"frontend/workbench/index.html").read_text(encoding="utf-8-sig")
    if html.count('data-card="presetLibraryReadonly"')!=1: raise AssertionError("presetLibraryReadonly occurrence mismatch")
    p=html.find('data-card="packageCheck"'); q=html.find('data-card="presetLibraryReadonly"'); r=html.find('<div class="extra-toggle"')
    if not (p!=-1 and q!=-1 and r!=-1 and p<q<r): raise AssertionError("card position mismatch")
    card=(root/"outputs/workbench_preset_library_visible_apply_0963A/applied_card_fragment_0963A.html").read_text(encoding="utf-8-sig")
    for snippet in ['data-card="presetLibraryReadonly"','data-preset-library-readonly="0963A"','section-title','section-text','component-actions']:
        if snippet not in card: raise AssertionError(f"card missing {snippet}")
    if card.count('data-fill=') != 2: raise AssertionError('expected exactly two data-fill actions')
    if '<script' in card.lower() or 'fetch(' in card or 'data-open=' in card: raise AssertionError("card unsafe executable/open action")
    if CODE in ["0963B","0963C"]:
        smoke=load_json(root/"outputs/workbench_preset_library_visible_apply_0963B/visible_readonly_apply_smoke_0963B.json")
        if smoke.get("all_checks_pass") is not True or any(v is not True for v in smoke.get("checks",{}).values()): raise AssertionError("smoke failed")
        assert_false(smoke,"smoke")
    entries=manifest.get("zip_entries",[])
    if [n for n in entries if chr(92) in n or n.startswith("/") or ".." in Path(n).parts]: raise AssertionError("unclean manifest path")
    zip_path=external/manifest.get("zip_file",f"{SLUG}_review_package.zip")
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,"r") as zf: names=zf.namelist()
        if sorted(names)!=sorted(entries): raise AssertionError("zip/manifest mismatch")
    print(MARKER)
if __name__=="__main__": main()
