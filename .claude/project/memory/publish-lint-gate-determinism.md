---
name: publish-lint-gate-determinism
description: "publish.py suddenly fails the lint gate with dozens of ruff errors after no code change / why, and the fix / ruff check dozens of new errors none of them in my diff / is the lint gate broken or did I regress something (neither: the linter drifted) / unpinned uv run --with ruff resolved to a newer ruff whose default rule set expanded / BLE001 PLW1510 S110 EXE001 SIM PIE PLR errors appeared out of nowhere in the publish gate / 64 pre-existing lints in publish.py's intentional blind-excepts blocking a release / pin the ruff rule set in pyproject.toml [tool.ruff.lint] select E4 E7 E9 F / adopting ruff's stricter defaults would be a separate opt-in, this pin only restores determinism / sudden linter failure blocks a publish that passed clean under the older ruff"
ocd: 2026-07-24
lmd: 2026-10-05
metadata:
  node_type: memory
  type: project
  tier: component
publish-globally: false
---

^ATOM-RUFF-DRFT [desc: "publish.py's lint gate ran ruff UNPINNED, so defaults drifted: ruff 0.16.0 expanded them, surfacing 64 pre-existing lints and blocking a publish that passed under the older ruff.", keywords: publish.py_lint_gate_ruff_unpinned no_select_in_tool.ruff ruff_default_rule_set_drifts ruff_0.16.0_default_expansion BLE001_PLW1510_S110_EXE001_SIM_PIE_PLR 64_pre-existing_lints publish_blocked_under_newer_ruff uv_run_with_ruff_unpinned, ocd: 2026-07-24, lmd: 2026-09-29]

`scripts/publish.py`'s lint gate runs ruff **UNPINNED** (`uv run --with ruff ruff
check .`). `pyproject.toml`'s `[tool.ruff]` set only `line-length` with **no
`select`**, so the gate used ruff's *default* rule set — which **drifts across ruff
releases**. On 2026-07-24 `--with ruff` resolved to ruff 0.16.0, whose default
expanded to BLE001 / PLW1510 / S110 / EXE001 / SIM / PIE / PLR, surfacing **64
pre-existing tooling lints** (49 in publish.py's own intentional blind-excepts) and
blocking a publish that passed clean under the older ruff v1.4.5/v1.4.6 shipped with.
Under the shipped gate (`ruff check . --select E4,E7,E9,F`) the tree passes.

^ATOM-RUFF-SEL [desc: "The fix (TRDD-1TXG0EON, 459032f): pin [tool.ruff.lint] select E4,E7,E9,F in pyproject.toml — version-stable, NOT a relaxation (the standard v1.4.x gate); stricter defaults are a separate opt-in.", keywords: pin_ruff_rule_set_pyproject.toml tool.ruff.lint_select_E4_E7_E9_F TRDD-1TXG0EON commit_459032f ruff_gate_version_stable NOT_a_relaxation standard_v1.4.x_gate stricter_defaults_separate_opt-in restore_deterministic_lint_gate, ocd: 2026-07-24, lmd: 2026-09-30]

**Fix (TRDD-1TXG0EON, commit 459032f):** pin the shipped rule set explicitly —
`[tool.ruff.lint] select = ["E4", "E7", "E9", "F"]`. This restores the exact gate every
release met and makes it version-stable. It is NOT a relaxation (E4/E7/E9/F is the
standard v1.4.x passed); adopting ruff's stricter defaults would be a separate opt-in.

## See also

- debugging-methodology-verify-before-concluding-source-reading-emitters-versions-refs-version-pinning (USER scope) — the general form of [^1]: pin the rule set (or the tool build) a publish gate runs; a sudden mass lint failure after no code change is the linter's defaults drifting, not your regression.

## Notes and lessons learned

[^1]: [id:ATOM-RUFF-DRIFT01, status:valid, keywords:"publish_lint_gate_fails_after_no_code_change unpinned_ruff_default_drift ruff_check_dozens_of_errors", ocd:2026-07-24, lmd:2026-07-24]
  DO NOT treat a sudden lint-gate failure (many errors, none in your diff) as YOUR
  regression or "relax the gate", BECAUSE an UNPINNED linter in a publish/CI gate silently
  drifts — a new release with expanded defaults blocks builds that passed before. DO pin
  the intended rule set (or the tool version) so the gate is deterministic; verify with the
  historical default (`ruff check . --select E4,E7,E9,F`) before concluding it's your code.
