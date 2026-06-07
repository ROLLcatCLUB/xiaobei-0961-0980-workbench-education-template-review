import argparse, json, sys, zipfile
from pathlib import Path

CODE = '0961B'
TITLE = 'PRESET_LIBRARY_WORKBENCH_VISIBLE_PREVIEW_VIEWMODEL_SCHEMA_CONTRACT'
SLUG = 'preset_library_workbench_visible_preview_viewmodel_schema_contract_0961B'
EXPECTED_STATUS = 'CONTRACT_PASS'
PREFIX = f"{CODE}_{TITLE}_"
MARKER = 'ALL_0961B_PRESET_LIBRARY_WORKBENCH_VISIBLE_PREVIEW_VIEWMODEL_SCHEMA_CONTRACT_CHECKS_OK'
FALSE_KEYS = ['visible_preview_apply_performed', 'visible_ui_apply_performed', 'real_visible_preview_created', 'real_workbench_binding_created', 'workbench_binding_store_written', 'index_html_modified', 'frontend_runtime_modified', 'frontend_modified', 'backend_modified', 'runtime_modified', 'endpoint_created', 'route_created', 'import_created', 'server_modified', 'component_grid_behavior_changed', 'real_registry_entry_created', 'registry_store_written', 'preset_library_store_written', 'provider_called', 'retrieval_enabled', 'provider_context_injection', 'memory_store_written', 'memory_read', 'memory_write', 'active_preset_scheme_created', 'published_preset_scheme_created', 'agent_published', 'agent_activated', 'ordinary_teacher_activated', 'admin_publish_performed', 'admin_activation_performed']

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
    bad = [k for k in FALSE_KEYS if obj.get(k) is not False]
    if bad:
        raise AssertionError(f"{label} forbidden flags not false: {bad}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--external-dir", default=None)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    external = find_external(root, args.external_dir).resolve()
    contract = load_json(root / "docs/foundation" / f"{SLUG}.json")
    result = load_json(external / f"{SLUG}_result.json")
    checklist = load_json(external / f"{SLUG}_checklist.json")
    manifest = load_json(external / f"{SLUG}_manifest.json")
    if contract.get("final_status") != EXPECTED_STATUS or result.get("final_status") != EXPECTED_STATUS:
        raise AssertionError("final_status mismatch")
    for label, obj in [("contract", contract), ("result", result), ("checklist", checklist)]:
        assert_false_flags(obj, label)
    if contract.get("visible_preview_candidate_count") != 1 or contract.get("excluded_count") != 5:
        raise AssertionError("candidate/excluded count mismatch")
    if contract.get("next_stage_requires_explicit_decision") is not True:
        raise AssertionError("next_stage_requires_explicit_decision must be true")
    if CODE in ["0961B","0961C","0961D","0961E"]:
        schema = load_json(root / "docs/foundation/preset_library_workbench_visible_preview_viewmodel_schema_0961B.json")
        required = schema.get("required", [])
        for key in ["visible_preview_candidate_id","source_workbench_binding_candidate_id","route_created","import_created","index_html_modified","frontend_runtime_modified"]:
            if key not in required:
                raise AssertionError(f"schema missing {key}")
    if CODE in ["0961C","0961D","0961E"]:
        candidates = load_json(root / "outputs/preset_library_workbench_visible_preview_0961C/readonly_visible_preview_viewmodel_candidates_0961C.json")
        preflight = load_json(root / "outputs/preset_library_workbench_visible_preview_0961C/readonly_visible_preview_mount_preflight_0961C.json")
        excluded = load_json(root / "outputs/preset_library_workbench_visible_preview_0961C/excluded_visible_preview_candidates_0961C.json")
        if candidates.get("visible_preview_candidate_count") != 1 or len(candidates.get("candidates", [])) != 1:
            raise AssertionError("visible preview candidate count mismatch")
        if excluded.get("excluded_count") != 5 or len(excluded.get("excluded", [])) != 5:
            raise AssertionError("excluded count mismatch")
        assert_false_flags(candidates, "candidate_output")
        assert_false_flags(preflight, "mount_preflight")
        for item in candidates.get("candidates", []):
            if item.get("readonly") is not True or item.get("mount_preview_only") is not True:
                raise AssertionError("candidate not readonly mount preview")
            for key in ["route_created","import_created","index_html_modified","frontend_runtime_modified","backend_endpoint_created","provider_call_allowed","memory_write_allowed","registry_store_write_allowed"]:
                if item.get(key) is not False:
                    raise AssertionError(f"candidate flag not false: {key}")
    entries = manifest.get("zip_entries", [])
    if not entries:
        raise AssertionError("manifest zip_entries empty")
    if [n for n in entries if chr(92) in n or n.startswith("/") or ".." in Path(n).parts]:
        raise AssertionError("manifest contains unclean zip paths")
    zip_path = external / manifest.get("zip_file", f"{SLUG}_review_package.zip")
    if zip_path.exists():
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = zf.namelist()
        if [n for n in names if chr(92) in n or n.startswith("/") or ".." in Path(n).parts]:
            raise AssertionError("zip contains unclean paths")
        if sorted(names) != sorted(entries):
            raise AssertionError("zip/manifest mismatch")
    else:
        for entry in entries:
            if not (root / entry).exists():
                raise AssertionError(f"zip missing and extracted entry missing: {entry}")
    print(MARKER)

if __name__ == "__main__":
    main()
