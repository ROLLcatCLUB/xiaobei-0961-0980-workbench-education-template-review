# 0980A WORKBENCH_TASK_LIST_AND_CONTEXT_RENDER_SLOT_SCOPE_CONTRACT

final_status: CONTRACT_AND_MINIMAL_VISIBLE_APPLY_PASS

This stage separates Workbench task selection from template scheme recommendation.

- Topbar task list answers what the teacher is preparing to do.
- Right-side context render slot answers current task, progress, next step, and future secondary menus.
- Template scheme recommendation stays separate and requires a future gate before interaction or modification.
- The top status chip is Workbench task status, not teacher identity status.

Boundaries: no backend, provider, memory, database, route, endpoint, scoring, export, deploy, template preference write, or template registry write.

Next stage: 0980B_WORKBENCH_CONTEXT_RENDER_SLOT_VIEWMODEL_CONTRACT
