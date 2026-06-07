import argparse
import json
import zipfile
from pathlib import Path

CODE = "0980C"
TITLE = "WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_CONTRACT"
STAGE_ID = f"{CODE}_{TITLE}"
SLUG = "workbench_primary_teaching_workflow_nav_contract_0980C"
PREFIX = STAGE_ID + "_"
MARKER = "ALL_0980C_WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_CONTRACT_CHECKS_OK"

REQUIRED_DOMAIN_IDS = [
    "teaching_planning",
    "lesson_design",
    "classroom_implementation",
    "evaluation_reflection",
    "scheme_resource",
]

FALSE_KEYS = [
    "visible_ui_apply_performed",
    "frontend_modified",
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
    direct = [key for key in FALSE_KEYS if obj.get(key) is not False and key in obj]
    boundary = obj.get("boundary_policy", {})
    nested = [key for key in FALSE_KEYS if boundary.get(key) is not False and key in boundary]
    if direct or nested:
        raise AssertionError(f"{label} has unsafe true/nonfalse flags: {direct + nested}")


def assert_domains(contract: dict, sample: dict) -> None:
    domains = contract.get("primary_nav_domains", [])
    if len(domains) != 5:
        raise AssertionError("primary domain count must be exactly 5")
    ids = [domain.get("domain_id") for domain in domains]
    if ids != REQUIRED_DOMAIN_IDS:
        raise AssertionError(f"domain order mismatch: {ids}")
    labels = [domain.get("label") for domain in domains]
    if "任务列表" in labels:
        raise AssertionError("temporary task list label must not be a primary domain")
    for domain in domains:
        tasks = domain.get("dropdown_task_types", [])
        if len(tasks) < 5:
            raise AssertionError(f"domain {domain.get('domain_id')} has too few dropdown tasks")
        for task in tasks:
            if not task.get("task_type_id") or not task.get("context_strip_mode"):
                raise AssertionError("dropdown task missing stable id or context strip mode")
    sample_ids = [domain.get("domain_id") for domain in sample.get("topbar_primary_domains", [])]
    if sample_ids != REQUIRED_DOMAIN_IDS:
        raise AssertionError(f"sample domain order mismatch: {sample_ids}")


def assert_placement(contract: dict) -> None:
    placement = contract.get("placement_policy", {})
    if placement.get("maximum_primary_domain_count") != 5:
        raise AssertionError("maximum primary domain count must be 5")
    if "任务列表" not in placement.get("forbidden_topbar_labels", []):
        raise AssertionError("forbidden topbar label must include task list")
    if "dropdown_task_types" not in placement.get("dropdown_contains", []):
        raise AssertionError("dropdown policy missing task type selection")
    context_items = set(placement.get("context_render_strip_contains", []))
    required_context = {
        "selected_domain",
        "selected_task_type",
        "secondary_menu",
        "progress_steps",
        "current_required_teacher_input",
        "next_action_hint",
    }
    if not required_context.issubset(context_items):
        raise AssertionError("context render strip policy incomplete")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--external-dir")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    ext = external_dir(root, args.external_dir).resolve()

    contract = load_json(root / "docs/foundation/workbench_primary_teaching_workflow_nav_contract_0980C.json")
    schema = load_json(root / "docs/foundation/workbench_primary_teaching_workflow_nav_schema_0980C.json")
    sample = load_json(root / "outputs/workbench_primary_teaching_workflow_nav_0980C/primary_teaching_workflow_nav_registry_sample_0980C.json")
    result = load_json(ext / f"{SLUG}_result.json")
    checklist = load_json(ext / f"{SLUG}_checklist.json")
    manifest = load_json(ext / f"{SLUG}_manifest.json")
    source = load_json(root / "docs/foundation/workbench_context_render_slot_viewmodel_contract_0980B.json")

    if source.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("0980B source contract is not pass")
    if contract.get("stage_id") != STAGE_ID or result.get("stage_id") != STAGE_ID:
        raise AssertionError("stage id mismatch")
    if contract.get("final_status") != "CONTRACT_PASS" or result.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("status mismatch")
    if schema.get("$id") != "workbench_primary_teaching_workflow_nav_schema_0980C":
        raise AssertionError("schema id mismatch")
    if contract.get("next_stage") != "0980D_WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_READONLY_PREVIEW_APPLY":
        raise AssertionError("next stage mismatch")
    if contract.get("next_stage_requires_explicit_decision") is not True:
        raise AssertionError("next stage gate must require explicit decision")

    for label, obj in [("contract", contract), ("result", result), ("checklist", checklist), ("sample", sample)]:
        assert_false_flags(obj, label)
    assert_domains(contract, sample)
    assert_placement(contract)

    if sample.get("readonly") is not True or sample.get("ui_apply_performed") is not False:
        raise AssertionError("sample must be readonly and no-apply")
    if result.get("topbar_label_replacement_defined") is not True:
        raise AssertionError("result must define topbar label replacement")
    if result.get("nav_domain_count") != 5:
        raise AssertionError("result nav domain count mismatch")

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
