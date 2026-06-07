# 0980B WORKBENCH_CONTEXT_RENDER_SLOT_VIEWMODEL_CONTRACT

final_status: CONTRACT_PASS

0980B defines the viewmodel for the right-side context render slot. It separates:

- topbar task list: what the teacher wants to do;
- context render slot: current task, progress, secondary menus, next step;
- template recommendation region: only after a task is selected;
- template modification: future gated advanced/admin action only.

This is contract-only. It does not modify frontend, backend, provider, memory, database, routes, endpoints, registry, scoring, export, or deploy.

Next stage: 0980C_WORKBENCH_CONTEXT_RENDER_SLOT_READONLY_PREVIEW_APPLY
