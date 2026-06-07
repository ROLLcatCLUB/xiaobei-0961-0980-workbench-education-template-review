import argparse, json, zipfile
from pathlib import Path

CODE='0962C'
TITLE='WORKBENCH_PRESET_LIBRARY_VISIBLE_READONLY_APPLY_CONTRACT'
SLUG='workbench_preset_library_visible_readonly_apply_contract_0962C'
EXPECTED_STATUS='CONTRACT_PASS'
PREFIX=f"{CODE}_{TITLE}_"
MARKER='ALL_0962C_WORKBENCH_PRESET_LIBRARY_VISIBLE_READONLY_APPLY_CONTRACT_CHECKS_OK'
FALSE_KEYS=['visible_readonly_apply_performed', 'ui_patch_created', 'ui_patch_applied', 'visible_ui_apply_performed', 'real_visible_preview_created', 'real_workbench_binding_created', 'workbench_binding_store_written', 'index_html_modified', 'frontend_workbench_index_modified', 'frontend_runtime_modified', 'frontend_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'component_grid_behavior_changed', 'real_registry_entry_created', 'registry_store_written', 'preset_library_store_written', 'provider_called', 'retrieval_enabled', 'provider_context_injection', 'memory_store_written', 'memory_read', 'memory_write', 'active_preset_scheme_created', 'published_preset_scheme_created', 'agent_published', 'agent_activated', 'ordinary_teacher_activated', 'admin_publish_performed', 'admin_activation_performed']

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def find_external(root, explicit):
    if explicit:
        return Path(explicit)
    reports = root / "reports" / PREFIX.rstrip("_")
    if reports.exists():
        return reports
    ext_root = root.parent / "xiaobei-core-external-reports"
    matches = sorted(ext_root.glob(PREFIX + "*")) if ext_root.exists() else []
    if matches:
        return matches[-1]
    raise SystemExit(f"external report dir missing for {PREFIX}")

def assert_false_flags(obj, label):
    bad=[k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad:
        raise AssertionError(f"{label} forbidden flags not false: {bad}")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root", default="."); ap.add_argument("--external-dir", default=None); args=ap.parse_args()
    root=Path(args.root).resolve(); external=find_external(root,args.external_dir).resolve()
    contract=load_json(root/"docs/foundation"/f"{SLUG}.json"); result=load_json(external/f"{SLUG}_result.json"); checklist=load_json(external/f"{SLUG}_checklist.json"); manifest=load_json(external/f"{SLUG}_manifest.json")
    if contract.get("final_status") != EXPECTED_STATUS or result.get("final_status") != EXPECTED_STATUS: raise AssertionError("final_status mismatch")
    for label,obj in [("contract",contract),("result",result),("checklist",checklist)]: assert_false_flags(obj,label)
    if contract.get("target_file") != "frontend/workbench/index.html": raise AssertionError("target_file mismatch")
    if contract.get("next_stage_requires_explicit_decision") is not True: raise AssertionError("next_stage_requires_explicit_decision must be true")
    if CODE in ["0962B","0962C"]:
        scan=load_json(root/"outputs/workbench_preset_library_visible_apply_0962B/workbench_target_surface_scan_0962B.json")
        if scan.get("primary_target") != "frontend/workbench/index.html" or scan.get("apply_now") is not False: raise AssertionError("surface scan target/apply mismatch")
        if scan.get("observed_anchors",{}).get("component_grid_id") is not True: raise AssertionError("componentGrid anchor not detected")
    if CODE == "0962C":
        schema=load_json(root/"docs/foundation/workbench_preset_library_visible_readonly_apply_contract_schema_0962C.json"); preview=load_json(root/"outputs/workbench_preset_library_visible_apply_0962C/visible_readonly_apply_contract_preview_0962C.json")
        for key in ["target_file","mount_anchor","component_data_card","rollback_plan","index_html_modified","provider_called"]:
            if key not in schema.get("required",[]): raise AssertionError(f"schema missing {key}")
        assert_false_flags(preview,"apply_contract_preview")
        if preview.get("component_data_card") != "presetLibraryReadonly" or preview.get("requires_explicit_decision") is not True: raise AssertionError("contract preview mismatch")
    entries=manifest.get("zip_entries",[])
    if not entries: raise AssertionError("manifest zip_entries empty")
    if [n for n in entries if chr(92) in n or n.startswith("/") or ".." in Path(n).parts]: raise AssertionError("manifest contains unclean zip paths")
    zip_path=external/manifest.get("zip_file",f"{SLUG}_review_package.zip")
    if zip_path.exists():
        with zipfile.ZipFile(zip_path,"r") as zf: names=zf.namelist()
        if [n for n in names if chr(92) in n or n.startswith("/") or ".." in Path(n).parts]: raise AssertionError("zip contains unclean paths")
        if sorted(names)!=sorted(entries): raise AssertionError("zip/manifest mismatch")
    else:
        for entry in entries:
            if not (root/entry).exists(): raise AssertionError(f"zip missing and extracted entry missing: {entry}")
    print(MARKER)

if __name__=="__main__": main()
