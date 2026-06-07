# 0979C TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_PATCH_CANDIDATE_APPLY

- final_status: PASS
- purpose: repair template preference recommendation placement so it is visible in the actual Workbench first viewport.
- boundary: readonly display only; no backend, provider, memory, database, route, endpoint, scoring, export, deploy, or interaction enablement.
- target_files: frontend/workbench/index.html, frontend/workbench/workbench_focus_workspace_v1.js
- next_stage: 0979D_TEMPLATE_PREFERENCE_WORKBENCH_VISIBLE_UI_PLACEMENT_REPAIR_REAL_APPLY
