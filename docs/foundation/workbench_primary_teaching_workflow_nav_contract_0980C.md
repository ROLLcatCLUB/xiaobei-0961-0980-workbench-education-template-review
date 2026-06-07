# 0980C WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_CONTRACT

0980C defines the primary teaching workflow navigation contract for the Xiaobei Workbench topbar.

The temporary topbar label `任务列表` is not a valid primary menu. The topbar should represent teacher-facing business domains:

1. `教学规划`
2. `课堂设计`
3. `课堂实施`
4. `评价复盘`
5. `方案资源`

The dropdown menu only selects the work type inside the current domain. The lower context render strip shows the current context, secondary menu, progress, and next required teacher action. The main workspace renders detailed cards, scheme recommendations, fields, candidates, revisions, and package previews.

This stage is contract-only. It does not modify `frontend/workbench/index.html`, does not create runtime handlers, and does not call provider, memory, registry, database, endpoint, scoring, export, or deploy paths.

Next stage:

`0980D_WORKBENCH_PRIMARY_TEACHING_WORKFLOW_NAV_READONLY_PREVIEW_APPLY`

`next_stage_requires_explicit_decision=true`
