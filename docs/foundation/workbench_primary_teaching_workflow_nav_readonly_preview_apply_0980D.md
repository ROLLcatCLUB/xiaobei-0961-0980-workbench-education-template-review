# 0980D WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_READONLY_PREVIEW_APPLY

0980D applies the 0980C primary teaching workflow navigation contract as a visible readonly preview in `frontend/workbench/index.html`.

The topbar center now shows five teacher-facing business domains:

- 教学规划
- 课堂设计
- 课堂实施
- 评价复盘
- 方案资源

The old visible primary label `任务列表` was removed from the workbench entry file and the focus workspace helper.

The lower context render strip now represents the current business context:

`课堂设计 / 新课设计`

with secondary steps:

`业务选择 -> 新课设计 -> 模板方案 -> 字段补充 -> 候选修改 -> 成果预览`

This is a readonly preview apply. It does not create a real workflow registry, does not bind backend routes, does not call provider, and does not write memory, database, field scheme registry, scoring, export, or deploy paths.

Next stage:

`0980E_WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_BROWSER_SMOKE_AND_SEAL`

`next_stage_requires_explicit_decision=true`
