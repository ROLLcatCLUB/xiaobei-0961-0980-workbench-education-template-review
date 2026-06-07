import argparse
import json
import zipfile
from pathlib import Path

CODE = "0980D"
TITLE = "WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_READONLY_PREVIEW_APPLY"
STAGE_ID = f"{CODE}_{TITLE}"
SLUG = "workbench_primary_teaching_workflow_nav_readonly_preview_apply_0980D"
PREFIX = STAGE_ID + "_"
MARKER = "ALL_0980D_WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_READONLY_PREVIEW_APPLY_CHECKS_OK"

DOMAINS = [
    ("teaching_planning", "教学规划"),
    ("lesson_design", "课堂设计"),
    ("classroom_implementation", "课堂实施"),
    ("evaluation_reflection", "评价复盘"),
    ("scheme_resource", "方案资源"),
]

FALSE_KEYS = [
    "backend_modified",
    "runtime_modified",
    "provider_called",
    "provider_context_injection",
    "memory_read",
    "memory_write",
    "registry_written",
    "database_connected",
    "database_written",
    "route_created",
    "endpoint_created",
    "new_click_handler_created",
    "candidate_actions_made_executable",
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def external_dir(root: Path, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    reports = root / "reports"
    if reports.exists():
        matches = sorted(reports.glob(PREFIX + "*"))
        if matches:
            return matches[-1]
    external_root = root.parent / "xiaobei-core-external-reports"
    if external_root.exists():
        matches = sorted(external_root.glob(PREFIX + "*"))
        if matches:
            return matches[-1]
    raise SystemExit("external report dir missing")


def assert_false_flags(obj: dict, label: str) -> None:
    bad = [key for key in FALSE_KEYS if obj.get(key) is not False]
    if bad:
        raise AssertionError(f"{label} unsafe flags: {bad}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--external-dir")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    ext = external_dir(root, args.external_dir).resolve()

    contract = load_json(root / "docs/foundation/workbench_primary_teaching_workflow_nav_readonly_preview_apply_0980D.json")
    result = load_json(root / "outputs/workbench_primary_teaching_workflow_nav_0980D/readonly_preview_apply_result_0980D.json")
    report_result = load_json(ext / f"{SLUG}_result.json")
    checklist = load_json(ext / f"{SLUG}_checklist.json")
    manifest = load_json(ext / f"{SLUG}_manifest.json")
    source = load_json(root / "docs/foundation/workbench_primary_teaching_workflow_nav_contract_0980C.json")

    if source.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("0980C source contract must pass")
    if contract.get("stage_id") != STAGE_ID or result.get("stage_id") != STAGE_ID or report_result.get("stage_id") != STAGE_ID:
        raise AssertionError("stage id mismatch")
    if contract.get("final_status") != "READONLY_PREVIEW_APPLY_PASS" or result.get("final_status") != "READONLY_PREVIEW_APPLY_PASS":
        raise AssertionError("final status mismatch")
    if contract.get("next_stage_requires_explicit_decision") is not True:
        raise AssertionError("next stage must require explicit decision")

    for label, obj in [("contract", contract), ("result", result), ("report_result", report_result), ("checklist", checklist)]:
        assert_false_flags(obj, label)

    html = (root / "frontend/workbench/index.html").read_text(encoding="utf-8", errors="ignore")
    js = (root / "frontend/workbench/workbench_focus_workspace_v1.js").read_text(encoding="utf-8", errors="ignore")
    if "任务列表" in html or "任务列表" in js:
        raise AssertionError("old task list label must not remain in workbench entry/helper")
    if 'data-primary-teaching-workflow-nav="0980D"' not in html:
        raise AssertionError("0980D primary workflow nav marker missing")
    if 'data-context-render-slot="0980D"' not in html or 'data-context-render-slot="0980D"' not in js:
        raise AssertionError("0980D context render slot marker missing")
    for domain_id, label in DOMAINS:
        if f'data-workflow-domain="{domain_id}"' not in html:
            raise AssertionError(f"domain id missing: {domain_id}")
        if label not in html:
            raise AssertionError(f"domain label missing: {label}")
    if html.count('data-workflow-domain=') != 5:
        raise AssertionError("visible topbar domain count must be 5")
    if "课堂设计 / 新课设计" not in html and "课堂设计 / ${escapeHtml" not in js:
        raise AssertionError("active context strip label missing")
    if "implementation:'candidate'" not in html:
        raise AssertionError("readonly click map missing classroom implementation fallback")

    screenshot = root / "outputs/workbench_primary_teaching_workflow_nav_0980D/browser_smoke_0980D_topbar_workflow_nav.png"
    if not screenshot.exists() or screenshot.stat().st_size < 50000:
        raise AssertionError("browser smoke screenshot missing or too small")

    entries = manifest.get("zip_entries", [])
    if len(entries) != manifest.get("zip_entry_count"):
        raise AssertionError("zip entry count mismatch")
    if any("\\" in entry or entry.startswith("/") or ".." in Path(entry).parts for entry in entries):
        raise AssertionError("zip entries are not clean relative forward-slash paths")
    zip_path = ext / manifest.get("zip_file", f"{SLUG}_review_package.zip")
    if not zip_path.exists():
        raise AssertionError("zip missing")
    with zipfile.ZipFile(zip_path, "r") as archive:
        names = archive.namelist()
    if sorted(names) != sorted(entries):
        raise AssertionError("zip manifest mismatch")

    print(MARKER)


if __name__ == "__main__":
    main()
