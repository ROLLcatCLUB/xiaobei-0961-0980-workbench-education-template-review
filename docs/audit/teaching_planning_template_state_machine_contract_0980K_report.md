# 0980K Audit Report

`0980K_TEACHING_PLANNING_TEMPLATE_STATE_MACHINE_CONTRACT`

Result: `CONTRACT_PASS`

0980K records the teaching planning card as a template state-machine contract. It does not create a real Agent binding, backend route, registry entry, memory write, provider call, export, or real schedule write.

## Verified Contract Points

- Stage sequence is fixed as `规划类型 -> 基础信息 -> 课务日程 -> 冲突检查 -> 工作计划 -> 自动排课`.
- Required field count is `4`.
- `textbook_catalog` is optional and may later be linked from the knowledge base.
- Readiness badge format is `X/4`.
- Action label changes from `待补充` to `生成课务安排` only after required fields are complete.
- Field state text labels are not required; color and dot state may carry the status.
- Agent thinking strip is allowed as a future preview affordance, but hidden by default.
- Formal output requires teacher confirmation.
- Output section order is `教学工作计划 -> 课务日程表 -> 单元课时分配 -> 校历与活动周`.
- `教师阅读版`, `材料清单`, and `评价建议表` are excluded from the teaching planning template.

## Boundary

This stage is contract-only. It does not modify frontend runtime in 0980K and does not touch backend/provider/memory/endpoint/database/Feishu/scoring/export/deploy paths.

Next stage:

`0980L_TEACHING_PLANNING_AGENT_STATE_MACHINE_READONLY_BINDING_GATE`

`next_stage_requires_explicit_decision=true`
