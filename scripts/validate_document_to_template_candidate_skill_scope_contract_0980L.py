import argparse
import json
import zipfile
from pathlib import Path


CODE = "0980L"
TITLE = "DOCUMENT_TO_TEMPLATE_CANDIDATE_SKILL_SCOPE_CONTRACT"
STAGE_ID = f"{CODE}_{TITLE}"
SLUG = "document_to_template_candidate_skill_scope_contract_0980L"
MARKER = "ALL_0980L_DOCUMENT_TO_TEMPLATE_CANDIDATE_SKILL_SCOPE_CONTRACT_CHECKS_OK"

FALSE_KEYS = [
    "write_allowed",
    "registry_write_allowed",
    "runtime_skill_registered",
    "backend_registry_modified",
    "frontend_modified",
    "active_template_created",
    "active_field_scheme_created",
    "template_store_written",
    "database_written",
    "provider_called",
    "provider_context_injection",
    "memory_read",
    "memory_write",
    "retrieval_enabled",
    "feishu_read",
    "feishu_write",
    "student_data_read",
    "env_secret_read",
    "endpoint_created",
    "formal_export_created",
]

REQUIRED_TEMPLATE_TYPES = [
    "teaching_work_plan",
    "semester_schedule_table",
    "unit_lesson_allocation",
    "lesson_plan",
    "material_list",
    "evaluation_sheet",
    "generic_teacher_template",
]

FORBIDDEN_SCAN_KEYS = [
    "student_name",
    "student_id",
    "student_work_original_image",
    "phone",
    "email",
    "feishu_token",
    "env_secret",
    "api_key",
    "provider_raw_prompt",
    "provider_raw_response",
    "memory_raw_record",
    "database_raw_record",
    "local_absolute_path",
    "server_path",
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def assert_clean_entries(entries: list[str]) -> None:
    for entry in entries:
        if "\\" in entry or entry.startswith("/") or ".." in Path(entry).parts:
            raise AssertionError(f"unclean zip entry: {entry}")


def assert_false_flags(obj: dict, label: str, keys: list[str] = FALSE_KEYS) -> None:
    bad = [key for key in keys if obj.get(key) is not False]
    if bad:
        raise AssertionError(f"{label} flags must be false: {bad}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    contract_path = root / f"docs/foundation/{SLUG}.json"
    schema_path = root / "docs/foundation/document_to_template_candidate_skill_schema_0980L.json"
    md_path = root / f"docs/foundation/{SLUG}.md"
    fixture_path = root / "samples/document_to_template_0980L/anonymized_teaching_work_plan_document_profile_0980L.json"
    template_candidate_path = root / "outputs/document_to_template_0980L/teaching_work_plan_template_candidate_0980L.json"
    prompt_candidate_path = root / "outputs/document_to_template_0980L/teaching_work_plan_prompt_candidate_0980L.json"
    report_path = root / f"docs/audit/{SLUG}_report.md"
    result_path = root / f"docs/audit/{SLUG}_result.json"
    checklist_path = root / f"docs/audit/{SLUG}_checklist.json"
    manifest_path = root / f"docs/audit_packages/{SLUG}_manifest.json"
    zip_path = root / f"docs/audit_packages/{SLUG}.zip"

    required_paths = [
        contract_path,
        schema_path,
        md_path,
        fixture_path,
        template_candidate_path,
        prompt_candidate_path,
        report_path,
        result_path,
        checklist_path,
        manifest_path,
    ]
    for path in required_paths:
        if not path.exists():
            raise AssertionError(f"required artifact missing: {path}")

    contract = load_json(contract_path)
    schema = load_json(schema_path)
    fixture = load_json(fixture_path)
    template_candidate = load_json(template_candidate_path)
    prompt_candidate = load_json(prompt_candidate_path)
    result = load_json(result_path)
    checklist = load_json(checklist_path)
    manifest = load_json(manifest_path)

    if contract.get("stage_id") != STAGE_ID or result.get("stage_id") != STAGE_ID:
        raise AssertionError("stage id mismatch")
    if contract.get("final_status") != "CONTRACT_PASS" or result.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("final status must be CONTRACT_PASS")
    if contract.get("skill", {}).get("skill_id") != "document_to_template_candidate":
        raise AssertionError("skill id mismatch")
    if contract.get("skill", {}).get("one_skill_per_card") is not False:
        raise AssertionError("skill must be unified, not one skill per card")
    if contract.get("skill", {}).get("template_type_drives_output") is not True:
        raise AssertionError("template type must drive output")
    if contract.get("next_stage_requires_explicit_decision") is not True:
        raise AssertionError("next stage must require explicit decision")

    supported = contract.get("supported_template_types", [])
    if supported != REQUIRED_TEMPLATE_TYPES:
        raise AssertionError(f"supported template types mismatch: {supported}")

    boundary = contract.get("safety_boundary", {})
    if boundary.get("contract_only") is not True:
        raise AssertionError("contract_only must be true")
    for key in FALSE_KEYS:
        if boundary.get(key) is not False:
            raise AssertionError(f"safety boundary flag must be false: {key}")

    if schema.get("schema_id") != "document_to_template_candidate_skill_schema_0980L":
        raise AssertionError("schema id mismatch")
    input_props = schema.get("input_schema", {}).get("properties", {})
    output_props = schema.get("output_schema", {}).get("properties", {})
    if input_props.get("write_allowed", {}).get("const") is not False:
        raise AssertionError("input write_allowed must be const false")
    if output_props.get("registry_write_allowed", {}).get("const") is not False:
        raise AssertionError("output registry_write_allowed must be const false")
    if output_props.get("active_template_created", {}).get("const") is not False:
        raise AssertionError("output active_template_created must be const false")
    for key in FORBIDDEN_SCAN_KEYS:
        if key not in schema.get("forbidden_registry_ids", []):
            raise AssertionError(f"forbidden registry id missing: {key}")

    if fixture.get("original_document_packaged") is not False:
        raise AssertionError("fixture must not package original document")
    if fixture.get("original_document_path_stored") is not False:
        raise AssertionError("fixture must not store original document path")
    if fixture.get("anonymized") is not True or fixture.get("derived_structure_only") is not True:
        raise AssertionError("fixture must be anonymized structure only")
    scan = fixture.get("forbidden_field_scan", {})
    bad_scan = [key for key in FORBIDDEN_SCAN_KEYS if scan.get(key) is not False]
    if bad_scan:
        raise AssertionError(f"forbidden field scan must be false: {bad_scan}")
    profiles = fixture.get("document_profile", {}).get("table_profiles", [])
    table_classes = [item.get("classified_as") for item in profiles]
    if table_classes != ["unit_content_table", "semester_schedule_table"]:
        raise AssertionError(f"table classification mismatch: {table_classes}")
    if fixture.get("classification_summary", {}).get("primary_template_type") != "teaching_work_plan":
        raise AssertionError("primary template type mismatch")

    if template_candidate.get("candidate_status") != "draft_template_candidate":
        raise AssertionError("template candidate must be draft")
    if template_candidate.get("teacher_review_status") != "pending_review":
        raise AssertionError("template candidate must be pending review")
    assert_false_flags(
        template_candidate,
        "template candidate",
        [
            "write_allowed",
            "registry_write_allowed",
            "active_template_created",
            "template_store_written",
            "provider_called",
            "provider_context_injection",
            "memory_write",
        ],
    )
    field_keys = [item.get("field_key") for item in template_candidate.get("field_schema_candidate", [])]
    for key in [
        "teaching_philosophy",
        "knowledge_and_skills_goal",
        "teaching_key_points",
        "student_learning_analysis",
        "unit_content_table",
        "semester_schedule_table",
    ]:
        if key not in field_keys:
            raise AssertionError(f"field schema candidate missing: {key}")
    if not template_candidate.get("out_of_scope_sections"):
        raise AssertionError("mixed lesson material must be routed out of scope")

    if prompt_candidate.get("candidate_status") != "draft_prompt_candidate":
        raise AssertionError("prompt candidate must be draft")
    if prompt_candidate.get("teacher_review_status") != "pending_review":
        raise AssertionError("prompt candidate must be pending review")
    assert_false_flags(
        prompt_candidate,
        "prompt candidate",
        [
            "write_allowed",
            "registry_write_allowed",
            "active_template_created",
            "provider_called",
            "provider_context_injection",
        ],
    )
    prompt_text = "\n".join(prompt_candidate.get("prompt_skeleton", []))
    for token in ["{school_year}", "{semester}", "{grade_subject}", "{unit_content_table}"]:
        if token not in prompt_text:
            raise AssertionError(f"prompt token missing: {token}")

    assert_false_flags(result, "result")
    if result.get("fixture_anonymized") is not True or result.get("forbidden_field_scan_pass") is not True:
        raise AssertionError("result fixture/scan status mismatch")
    if checklist.get("final_status") != "CONTRACT_PASS":
        raise AssertionError("checklist final status mismatch")

    registry_contract = load_json(root / "docs/contracts/workbench_skill_registry_v1.json")
    capability_contract = load_json(root / "docs/contracts/workbench_agent_capability_registry_v1.json")
    registry_defaults = registry_contract.get("skill_defaults", registry_contract.get("defaults", {}))
    if registry_defaults.get("write_allowed") is not False:
        raise AssertionError("existing skill registry default write_allowed must be false")
    if capability_contract.get("guard_rules", []) == []:
        raise AssertionError("existing capability registry guard rules missing")

    entries = manifest.get("zip_entries", [])
    if manifest.get("zip_entry_count") != 13 or len(entries) != 13:
        raise AssertionError("zip entry count must be 13")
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
