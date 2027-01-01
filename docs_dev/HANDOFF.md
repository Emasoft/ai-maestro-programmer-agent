# Development handoff

Current as of 2027-01-01. Update this file when a statement in it stops being true; do not add dated copies.

## Set up a new clone

1. Turn on the pre-push guard: `git config core.hooksPath .githooks`. In a fresh clone it is off, and a plain `git push` then skips every release check. This setting replaces any global git hooks folder for this repository.
2. Install the publishing tools: `uv`, `gitleaks`, `git-cliff`, and `gh` (authenticated).
3. Install the project tools:

| Tool | Needed for | Source |
| --- | --- | --- |
| `trddgrep`, `prrdgrep`, `specgrep` | editing task cards, the PRRD and specs | `bin/` in Emasoft/3-pillars-tasks-management |
| `memgrep` | editing the project memory pages | `scripts/memgrep` in Emasoft/ai-maestro-janitor |
| `sanitize-reports` | every report, before it is committed (PRRD S8) | Emasoft/reports-sanitizer-plugin |

## Release

- `uv run python scripts/publish.py --patch` (or `--minor`, `--major`) is the only way to push. It scans for secrets, runs the tests, lint and CPV strict, bumps the version, tags, pushes and creates the release. `--dry-run` stops before the bump.
- `publish.py` rewrites `.githooks/pre-push` from a template inside the script, before the checks run. Change the template; an edit to the generated file is lost.
- CPV strict rejects a file that is both tracked and ignored.
- The working tree must be clean. Tools that commit or write files on their own can break a release.
- Secrets are scanned at publish, not at each commit: `.githooks/` has no `pre-commit`.

## Where the rules come from

- The normative 3-pillars spec is on the `governance-rules` branch of Emasoft/ai-maestro (spec 4.0.0). The default branch `main` still has 3.0.0, so a lookup there gives an old answer.
- The latest conformance audit is `reports/20261001_002959+0200-3pillars-v400-conformance-audit.md`: no findings, at commit ed239ca. The dead rule reference in its closing note is fixed.
- `.claude/rules/aimaestro-trdd-approval.md`, which the skills cite, is installed by the AI Maestro server in each registered agent's folder. It is not in this repository.

## Design limits worth knowing

- Skills must not run in a fork (`context: fork`). They depend on the agent's messaging identity, which a subagent does not have. `test_skill_does_not_fork_amp_coupled_procedure` enforces this.
- The kanban calls are optional and non-fatal, so a wrong column would fail without notice. `test_kanban_moves_target_columns_a_member_may_enter` checks every documented move.

## Open work

- Issue #7: a live run of the kanban integration. It needs a programmer agent that the owner imports through the AI Maestro dashboard. A plugin development session must never register itself (see the project memory page `not-an-ai-maestro-agent-no-self-registration`).
- Issue #31: setup of the cloud machine.
- Upstream: CPV false positives reported as claude-plugins-validation #404 and #420.
