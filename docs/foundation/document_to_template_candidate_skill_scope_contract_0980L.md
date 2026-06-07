# 0980L DOCUMENT_TO_TEMPLATE_CANDIDATE_SKILL_SCOPE_CONTRACT

0980L defines a platform-level Agent skill for turning teacher-provided documents into template candidates.

This stage is a scope contract and review package. It does not register a runtime skill, does not write a template registry, and does not bind the skill to the Workbench UI.

## Skill Position

`document_to_template_candidate` is a unified capability-type skill.

It is not one skill per card. Cards are display surfaces; the skill is the reusable workflow behind them.

The skill may support multiple template types through `template_type`:

- `teaching_work_plan`
- `semester_schedule_table`
- `unit_lesson_allocation`
- `lesson_plan`
- `material_list`
- `evaluation_sheet`
- `generic_teacher_template`

## Workflow

The skill may:

1. Read a teacher-provided document that the teacher intentionally uploaded.
2. Extract document sections and tables.
3. Classify each part into template sections, output cards, or out-of-scope material.
4. Generate field schema candidates.
5. Generate template candidates.
6. Generate prompt candidates.
7. Mark uncertain sections and ask for teacher confirmation.

The skill must output candidates only.

## Candidate Outputs

The allowed outputs are:

- `document_structure_profile`
- `field_schema_candidate`
- `template_candidate`
- `prompt_candidate`
- `classification_report`
- `teacher_review_questions`

All outputs must keep:

- `write_allowed=false`
- `requires_teacher_confirmation=true`
- `registry_write_allowed=false`
- `active_template_created=false`

## Teacher Review Gate

The teacher must review before any candidate becomes a reusable template.

The teacher may:

- accept candidate
- revise candidate
- reject candidate
- hold for more evidence
- mark as personal template candidate
- mark as school template candidate
- mark as system preset candidate

None of these actions are performed in 0980L.

## Boundary

0980L must not:

- modify `docs/contracts/workbench_skill_registry_v1.json`
- modify `backend/xiaobei_ai/workbench_skill_registry.py`
- create a real template registry entry
- create an active field scheme
- create an active template
- bind to frontend Workbench UI
- call a provider
- inject provider context
- read Feishu data
- read student data
- read `.env`, token, or secret files
- write a database
- create an endpoint
- create a formal export
- modify 0980K UI files

## Fixture Note

The sample fixture is derived from a teacher-owned teaching work plan document, but the package stores only an anonymized structural profile and candidate output. It does not package the original document.

The fixture intentionally records that one source document can contain mixed material: teaching work plan, unit content table, schedule table, and lesson-reference spillover. The skill must not force all sections into one template.

## Relationship To 0980K

0980K defines the teaching-planning state machine. 0980L defines a reusable skill that can create candidate templates for 0980K and for future template surfaces.

The next stage may create a readonly extractor, but only after an explicit decision.

## Next Stage

`0980M_DOCUMENT_TO_TEMPLATE_CANDIDATE_READONLY_EXTRACTOR_APPLY`

`next_stage_requires_explicit_decision=true`
