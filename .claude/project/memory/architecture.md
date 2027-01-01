---
name: architecture
description: "how does ai-maestro-programmer-agent work — overview, the main parts (main agent, the ampa-* skills + kanban skill, the CPV-direct publish pipeline, the 3-pillars governance under design/), where the PRRD/TRDDs live"
ocd: 2026-06-16
lmd: 2027-01-01
metadata:
  node_type: memory
  type: project
  tier: hub
  functionality: architecture
  globs: ["agents/**", "skills/**", "scripts/**", "design/**", "docs/**"]
publish-globally: false
---
^ATOM-AMPA-ROLE [desc: "Claude Code plugin implementing the MEMBER (programmer) role in the AI Maestro fleet: takes an assigned TRDD through dev to ai_review; ships via the Emasoft/ai-maestro-plugins marketplace.", keywords: what_is_AMP ai-maestro-programmer-agent_role MEMBER_programmer_role AI_Maestro_fleet_plugin assigned_TRDD_dev_testing_ai_review opens_PR_after_pre-PR_gate multi-language_implementer Emasoft_ai-maestro-plugins_marketplace depends_on_ai-maestro-plugin, ocd: 2026-06-16, lmd: 2026-09-30]

ai-maestro-programmer-agent (AMPA) is a Claude Code plugin in the AI Maestro fleet.
It implements the MEMBER (programmer) role: a general-purpose, multi-language
implementer that takes an assigned TRDD through `dev → testing → ai_review`,
writes code + real tests, and opens a PR only after the ORCHESTRATOR's pre-PR
gate. It works standalone or orchestrated within the fleet. Distributed via the
`Emasoft/ai-maestro-plugins` marketplace (Layout A hub); depends on
`ai-maestro-plugin` (the 3-pillars scripts: PRRD, TRDD, kanban).

## Parts map
^ATOM-MAIN-AGNT [desc: "The AMPA main agent file: MEMBER persona, R6 v3 comms (direct AMOA + AMCOS edges), the min-approval-requirement ladder, and the three dialog loops (comprehension / raise-immediately / pre-PR gate).", keywords: main_agent_file MEMBER_persona R6_v3_communication_direct_edges AMOA_AMCOS min-approval-requirement_ladder three_dialog_loops comprehension_handshake in-dev_raise-immediately pre-PR_gate agents_ai-maestro-programmer-agent-main-agent.md, ocd: 2026-06-16, lmd: 2026-09-30]
- Main agent: `agents/ai-maestro-programmer-agent-main-agent.md` — MEMBER persona,
  R6 v3 comms (direct edges to AMOA + AMCOS), the min-approval-requirement ladder, the three dialog
  loops (comprehension handshake / in-dev raise-immediately / pre-PR gate).
^ATOM-AMPA-SKIL [desc: "The six ampa-* skills are the MEMBER-policy layer over the granular ama-* pillar skills: task execution, comms, GitHub ops, setup, handoff, kanban.", keywords: ampa_skills_list MEMBER_policy_layer ampa-task-execution ampa-orchestrator-communication ampa-github-operations ampa-project-setup ampa-handoff-management ampa-prrd-trdd-kanban ama-*_pillar_skills granular_pillar_skills, ocd: 2026-06-16, lmd: 2026-09-29]
- Skills: `ampa-task-execution`, `ampa-orchestrator-communication`,
  `ampa-github-operations`, `ampa-project-setup`, `ampa-handoff-management`,
  `ampa-prrd-trdd-kanban` (the MEMBER-policy layer over the granular ama-* pillar skills).
^ATOM-PUB-PIPE [desc: "The strict CPV-direct publish pipeline (scripts/publish.py: tests, lint, CPV --strict, bump, tag, push, release) + the process-ancestry pre-push gate; CI invokes uvx cpv-remote-validate.", keywords: publish_pipeline_strict CPV-direct_pipeline scripts_publish.py tests_lint_cpv_bump_tag_push_release process-ancestry_pre-push_gate no_vendored_validators uvx_cpv-remote-validate CI_invokes_cpv, ocd: 2026-06-16, lmd: 2026-09-29]
- Publish: the strict, CPV-direct pipeline `scripts/publish.py` (tests → lint →
  CPV `--strict` → bump → tag → push → release) + the process-ancestry pre-push
  gate. No vendored validators — CI/publish invoke `uvx … cpv-remote-validate`.
^ATOM-GOV-RULES [desc: "AMPA governance lives under design/: design/requirements/PRRD.md holds the golden G* / silver S* rules, and design/{proposals,tasks,refused,archived}/ is the 4-zone TRDD lifecycle.", keywords: where_PRRD_lives governance_design_folder design_requirements_PRRD.md golden_G_silver_S_rules 4-zone_TRDD_lifecycle design_proposals_tasks_refused_archived TRDD_folders_location, ocd: 2026-06-16, lmd: 2026-09-30]
- Governance: `design/requirements/PRRD.md` (golden G* / silver S* rules) + the
  4-zone `design/{proposals,tasks,refused,archived}/` TRDD lifecycle.
^ATOM-MEM-WIKI [desc: "AMPA uses the global janitor 3-scope wiki (no per-plugin memory): this page is the PROJECT-scope hub; the memory contract + scope routing live in the plugin's CLAUDE.md.", keywords: memory_system_three_scope_wiki janitor_global_wiki no_per-plugin_memory PROJECT_hub_page memory_contract_in_CLAUDE.md scope_routing_location 3-scope_wiki, ocd: 2026-06-16, lmd: 2026-09-30]
- Memory: the global janitor 3-scope wiki (this page is the PROJECT hub); the
  contract + scope routing live in `CLAUDE.md`.


^ATOM-O40H-ULC5 [desc: "amp-kanban-move accepts only the 22 board columns: start work is dev, never in_progress; amp-task-blocked and amp-task-done only message, they never move the card", keywords: kanban_card_never_moves_when_work_starts Invalid_task_status_in_progress amp-kanban-move_HTTP_error failed_to_move_task start_work_column_is_dev pending_or_in_progress_status_retired amp-task-blocked_does_not_move_the_card amp-task-done_does_not_move_the_card member_cannot_move_card_to_complete non-fatal_step_hides_a_permanent_failure which_column_may_a_programmer_move_to, type: project, ocd: 2027-01-01, lmd: 2027-01-01]

The ai-maestro server accepts only the 22 board columns (or a team's custom ids) in a status update and throws `Invalid task status` for anything else. The old names (`pending`, `in_progress`, `completed`) are mapped only when stored cards are loaded, never on an update. A programmer starts work with `amp-kanban-move <task-id> dev`. `amp-task-blocked` and `amp-task-done` only send a message, so a blocked card also needs `amp-kanban-move <task-id> blocked`. A move to `complete` is refused for the assignee. The skills said `in_progress` until 2027-01-01 (issue 7), and a test pinned that wrong value. The step is documented as non-fatal, so the failure would have stayed invisible. `test_kanban_moves_target_columns_a_member_may_enter` now checks every documented move.

## Applies to
- [[publish-ci-vs-dryrun]] — the CPV `remote-validation` publish profile + the
  local-green≠CI-green trap (CI pulls the latest CPV via `uvx`; reproduce the exact
  `cpv-remote-validate … --strict` command before tagging).
- (more component/aspect pages radiate here as created; wire the reciprocal
  `## Governed by` on each)

## See also
- (lateral links to other functionality hubs, once they exist)
- [[publish-changelog-generation]]

## Notes and lessons learned
