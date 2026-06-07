# 0980L Document To Template Candidate Skill Scope Contract Report

## Result

`0980L_DOCUMENT_TO_TEMPLATE_CANDIDATE_SKILL_SCOPE_CONTRACT=CONTRACT_PASS`

0980L defines a unified platform-level skill:

`document_to_template_candidate`

The skill turns teacher-provided documents into field schema candidates, template candidates, and prompt candidates.

## Why Unified

The skill is not one skill per Workbench card. A card is a display surface. The reusable skill is the document-to-template workflow, while `template_type` selects the business target.

Supported template types include:

- `teaching_work_plan`
- `semester_schedule_table`
- `unit_lesson_allocation`
- `lesson_plan`
- `material_list`
- `evaluation_sheet`
- `generic_teacher_template`

## Fixture

The fixture stores an anonymized structure profile derived from a teacher-owned teaching work plan document.

The original document is not packaged, and the original local path is not stored.

The fixture confirms that a single document can contain mixed material:

- teaching work plan sections
- unit content table
- semester schedule table
- lesson-reference spillover

The skill must classify mixed material instead of forcing all content into one template.

## Boundary

No runtime registry was modified.

No backend registry was modified.

No Workbench UI was modified.

No template store, database, provider, memory store, endpoint, export, Feishu, or student-data path was used.

## Next Stage

`0980M_DOCUMENT_TO_TEMPLATE_CANDIDATE_READONLY_EXTRACTOR_APPLY`

`next_stage_requires_explicit_decision=true`
