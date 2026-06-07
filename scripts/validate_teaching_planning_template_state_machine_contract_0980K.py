import argparse
import json
import zipfile
from pathlib import Path


CODE = "0980K"
TITLE = "TEACHING_PLANNING_TEMPLATE_STATE_MACHINE_CONTRACT"
STAGE_ID = f"{CODE}_{TITLE}"
SLUG = "teaching_planning_template_state_machine_contract_0980K"
MARKER = "ALL_0980K_TEACHING_PLANNING_TEMPLATE_STATE_MACHINE_CONTRACT_CHECKS_OK"

FALSE_KEYS = [
    "backend_modified",
    "provider_called",
    "provider_context_injection",
    "memory_read",
    "memory_write",
    "registry_written",
    "database_written",
    "endpoint_created",
    "formal_export_created",
    "real_schedule_written",
]

REQUIRED_STAGE_KEYS = [
    "planning_type",
    "basic_info",
    "schedule_preview",
    "conflict_check",
    "work_plan",
    "auto_scheduling",
]

REQUIRED_FIELD_KEYS = [
    "semester",
    "grade_subject",
    "weekly_lessons",
    "activity_weeks",
]

OUTPUT_SECTION_LABELS = [
    "教学工作计划",
    "课务日程表",
    "单元课时分配",
    "校历与活动周",
]

EXCLUDED_OUTPUT_LABELS = [
    "教师阅读版",
    "材料清单",
    "评价建议表",
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def assert_false_flags(obj: dict, label: str) -> None:
    bad = [key for key in FALSE_KEYS if obj.get(key) is not False]
    if bad:
        raise AssertionError(f"{label} unsafe flags not false: {bad}")


def assert_clean_entries(entries: list[str]) -> None:
    for entry in entries:
        if "\\" in entry or entry.startswith("/") or ".." in Path(entry).parts:
            raise AssertionError(f"unclean zip entry: {entry}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    contract_path = root / f"docs/foundation/{SLUG}.json"
    md_path = root / f"docs/foundation/{SLUG}.md"
    report_path = root / f"docs/audit/{SLUG}_report.md"
    result_path = root / f"docs/audit/{SLUG}_result.json"
    checklist_path = root / f"docs/audit/{SLUG}_checklist.json"
    manifest_path = root / f"docs/audit_packages/{SLUG}_manifest.json"
    zip_path = root / f"docs/audit_packages/{SLUG}.zip"

    for path in [contract_path, md_path, report_path, result_path, checklist_path, manifest_path]:
        if not path.exists():
            raise AssertionError(f"required artifact missing: {path}")

    contract = load_json(contract_path)
    result = load_json(result_path)
    checklist = load_json(checklist_path)
    manifest = load_json(manifest_path)

    if contract.get("stage_id") != STAGE_ID or result.get("stage_id") != STAGE_ID or checklist.get("stage_id") != STAGE_ID:
        raise AssertionError("stage id mismatch")
    if contract.get("final_status") != "CONTRACT_PASS" or result.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("final status must be CONTRACT_PASS")
    if contract.get("scope") != "template_state_machine_contract_only":
        raise AssertionError("scope must be contract only")
    if contract.get("next_stage_requires_explicit_decision") is not True:
        raise AssertionError("next stage must require explicit decision")

    stage_keys = [item.get("stage_key") for item in contract.get("stage_sequence", [])]
    if stage_keys != REQUIRED_STAGE_KEYS:
        raise AssertionError(f"stage sequence mismatch: {stage_keys}")

    fields = {item.get("field_key"): item for item in contract.get("fields", [])}
    for key in REQUIRED_FIELD_KEYS:
        if fields.get(key, {}).get("required") is not True:
            raise AssertionError(f"required field missing or not required: {key}")
    textbook = fields.get("textbook_catalog", {})
    if textbook.get("required") is not False or textbook.get("knowledge_base_link_allowed_later") is not True:
        raise AssertionError("textbook_catalog must be optional and knowledge-base linkable later")

    readiness = contract.get("readiness_rule", {})
    if readiness.get("required_field_count") != 4 or readiness.get("readiness_badge_format") != "X/4":
        raise AssertionError("readiness rule mismatch")
    if readiness.get("missing_required_action_label") != "待补充" or readiness.get("ready_action_label") != "生成课务安排":
        raise AssertionError("action labels mismatch")
    if readiness.get("optional_fields_excluded_from_required_count") is not True:
        raise AssertionError("optional fields must be excluded from required count")

    visual = contract.get("visual_state_rules", {})
    if visual.get("missing_required", {}).get("dot_tone") != "orange":
        raise AssertionError("missing required dot tone must be orange")
    if visual.get("filled_required", {}).get("dot_tone") != "green":
        raise AssertionError("filled required dot tone must be green")
    if visual.get("agent_thinking_preview", {}).get("visible_by_default") is not False:
        raise AssertionError("agent thinking preview must be hidden by default")

    demo_states = [item.get("state_key") for item in contract.get("demo_states", [])]
    if demo_states != ["empty", "filled", "preview", "review"]:
        raise AssertionError("demo state sequence mismatch")

    output_labels = [item.get("label") for item in contract.get("output_sections", [])]
    if output_labels != OUTPUT_SECTION_LABELS:
        raise AssertionError(f"output section labels mismatch: {output_labels}")
    excluded_labels = [item.get("label") for item in contract.get("excluded_output_sections", [])]
    if excluded_labels != EXCLUDED_OUTPUT_LABELS:
        raise AssertionError(f"excluded output labels mismatch: {excluded_labels}")

    forbidden = set(contract.get("agent_forbidden_actions", []))
    for action in [
        "formal_output_without_teacher_confirmation",
        "provider_call",
        "provider_context_injection",
        "memory_store_write",
        "real_schedule_write",
    ]:
        if action not in forbidden:
            raise AssertionError(f"forbidden action missing: {action}")

    boundary = contract.get("implementation_boundary", {})
    if boundary.get("contract_only") is not True:
        raise AssertionError("implementation boundary must be contract only")
    for key in ["backend_modified", "provider_called", "memory_write", "database_written", "real_schedule_written"]:
        if boundary.get(key) is not False:
            raise AssertionError(f"boundary flag must be false: {key}")
    assert_false_flags(result, "result")

    js_semester = (root / "frontend/workbench/workbench_semester_schedule_planning_v1.js").read_text(encoding="utf-8", errors="ignore")
    js_focus = (root / "frontend/workbench/workbench_focus_workspace_v1.js").read_text(encoding="utf-8", errors="ignore")
    html = (root / "frontend/workbench/index.html").read_text(encoding="utf-8", errors="ignore")
    if 'required: false' not in js_semester or 'textbookCatalog' not in js_semester:
        raise AssertionError("current UI evidence must keep textbookCatalog optional")
    if 'setDemoState' not in js_semester or 'data-planning-demo-state' not in js_focus:
        raise AssertionError("demo state evidence missing")
    if 'agentThinkingPreviewVisible' not in js_focus:
        raise AssertionError("agent thinking hidden-by-default switch missing")
    if 'stageThinkingPulseOrange' not in html:
        raise AssertionError("orange thinking pulse style missing")
    marker_start = js_focus.find("function planningPreviewDemo")
    marker_end = js_focus.find("function prepMapSteps", marker_start)
    if marker_start < 0 or marker_end < 0:
        raise AssertionError("planningPreviewDemo function snippet missing")
    planning_preview_demo = js_focus[marker_start:marker_end]
    for label in OUTPUT_SECTION_LABELS:
        if label not in planning_preview_demo:
            raise AssertionError(f"output section missing in UI evidence: {label}")
    for label in EXCLUDED_OUTPUT_LABELS:
        if label in planning_preview_demo:
            raise AssertionError(f"excluded output section still present in planning UI evidence: {label}")

    entries = manifest.get("zip_entries", [])
    if manifest.get("zip_entry_count") != 7 or len(entries) != 7:
        raise AssertionError("zip entry count must be 7")
    assert_clean_entries(entries)
    missing = [entry for entry in entries if not (root / entry).exists()]
    if missing:
        raise AssertionError(f"manifest entries missing on disk: {missing}")
    if not zip_path.exists():
        raise AssertionError("zip missing")
    with zipfile.ZipFile(zip_path, "r") as archive:
        names = archive.namelist()
    if sorted(names) != sorted(entries):
        raise AssertionError("zip/manifest mismatch")

    print(MARKER)


if __name__ == "__main__":
    main()
