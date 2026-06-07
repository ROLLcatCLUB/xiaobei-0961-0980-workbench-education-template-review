# 0980K TEACHING_PLANNING_TEMPLATE_STATE_MACHINE_CONTRACT

0980K defines the contract behind the teaching planning template currently previewed in the Workbench.

This is a template state-machine contract, not a backend implementation. It turns the visible teaching planning card into rules that an Agent can later follow.

## Template Stages

`规划类型 -> 基础信息 -> 课务日程 -> 冲突检查 -> 工作计划 -> 自动排课`

## Basic Information Fields

- `semester` / 学期 / required
- `grade_subject` / 年级学科 / required
- `weekly_lessons` / 每周课时 / required
- `activity_weeks` / 活动周 / required
- `textbook_catalog` / 教材目录 / optional

`textbook_catalog` is optional because it can be supplied by teacher upload now, or linked from the knowledge base later.

## UX State Rules

- Required empty fields use orange border and orange status dot.
- Required filled fields use green border and green status dot.
- Optional fields use dashed neutral border and neutral status dot.
- The readiness badge shows only `X/4`.
- Before all required fields are filled, the action label is `待补充`.
- After all required fields are filled, the same action position becomes `生成课务安排`.
- The demo detail card may show preview rows, but preview content must not enter formal output before teacher confirmation.

## Agent Rules

The Agent may:

- Ask for missing required fields.
- Treat textbook catalog as optional.
- Recommend teacher upload or knowledge-base linking for textbook catalog.
- Generate readonly preview candidates after required fields are complete.
- Show progress, preview status, and waiting/thinking messages.

The Agent must not:

- Create formal output without teacher confirmation.
- Write a real schedule, database, registry, memory store, or export.
- Call provider or inject provider context in this stage.
- Treat optional textbook catalog as a hard gate.
- Auto-advance to active classroom execution or real scheduling.

## Output Sections

The teaching planning template output sections are:

1. `教学工作计划`
2. `课务日程表`
3. `单元课时分配`
4. `校历与活动周`

The following sections are explicitly excluded from this template:

- `教师阅读版`
- `材料清单`
- `评价建议表`

`材料清单` and `评价建议表` belong to lesson design or evaluation flows, not the teaching planning template.

## Current UI Evidence

Current Workbench files already contain the preview implementation:

- `frontend/workbench/workbench_semester_schedule_planning_v1.js`
- `frontend/workbench/workbench_focus_workspace_v1.js`
- `frontend/workbench/index.html`

0980K does not modify those UI semantics further. It records them as contract evidence for the next stage.

## Next Stage

`0980L_TEACHING_PLANNING_AGENT_STATE_MACHINE_READONLY_BINDING_GATE`

`next_stage_requires_explicit_decision=true`
