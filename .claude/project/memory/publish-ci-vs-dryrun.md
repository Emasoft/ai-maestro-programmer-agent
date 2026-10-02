---
name: publish-ci-vs-dryrun
description: "publish.py --dry-run (or the local CPV gate) passed but GitHub CI went RED on CPV validation / why local-green is not CI-green for this plugin, and how to not get surprised at tag time / CI validate.yml failed only after the tag was pushed / reproduce the EXACT CI command (uvx cpv-remote-validate plugin . --strict) before tagging / uvx pulls the LATEST CPV from the git default branch, not the locally-installed CPV publish.py uses / a new CPV release surfaced findings my local dry-run never showed / RC-PIPELINE-DRIFT-001 warnings on the publish / is --force-templates allowed on the pipeline-canonical files (forbidden: it would downgrade the by-design architecture) / tags are immutable; roll FORWARD with another patch bump, never re-tag / CPV#142 CI-only validation failures on the standard ci.yml profile / this plugin has no ci.yml workflow, only validate.yml"
ocd: 2026-06-21
lmd: 2026-09-29
metadata:
  node_type: memory
  type: project
  tier: component
  functionality: architecture
publish-globally: false
---
^ATOM-PROF-CAN [desc: "Ships CPV's remote-validation profile: publish.py, cliff.toml, .markdownlint.json are profile-canonical; RC-PIPELINE-DRIFT-001 warnings advisory; --force-templates would downgrade the architecture.", keywords: RC-PIPELINE-DRIFT-001_warnings remote-validation_pipeline_profile profile-canonical_files by-design_architecture --force-templates_forbidden force-templates_downgrades_architecture cliff.toml_by-design markdownlint.json_profile-canonical CPV_validator_warnings_nonblocking 0_CRITICAL_0_MAJOR release.yml_notify-marketplace_ahead-of-canon, ocd: 2026-06-21, lmd: 2026-09-30]

This plugin ships the CPV **`remote-validation` pipeline profile** (CPV TRDD-02e1672b):
`scripts/publish.py`, the auto-generated `cliff.toml`, and `.markdownlint.json` are
**by-design profile-canonical**, and `.github/workflows/release.yml` +
`notify-marketplace.yml` are **ahead-of-canon** (extra hardening). CPV's validator
emits `RC-PIPELINE-DRIFT-001` WARNINGs for these but explicitly **forbids
`--force-templates`** on them — forcing the standard templates would DOWNGRADE the
by-design architecture (e.g. re-vendor the CPV validators this plugin deliberately
removed). The drift WARNINGs are advisory/non-blocking; the plugin validates
`0 CRITICAL / 0 MAJOR / 0 MINOR / 0 NIT` as-is, with 7 non-blocking WARNINGs.

^ATOM-CI-GREEN [desc: "Local-green is not CI-green: validate.yml's uvx pulls the LATEST CPV from git, so a CPV release after your local install can surface new CI findings (CPV#142 hit only the standard ci.yml profile).", keywords: local_green_not_CI_green dry-run_passed_but_CI_red validate.yml_uvx_pulls_latest_CPV uvx_from_git_not_local_CPV CPV_release_surfaced_new_findings CPV#142_CI-only_failures standard_ci.yml_profile no_ci.yml_workflow_only_validate.yml why_did_CI_fail_validation, ocd: 2026-06-21, lmd: 2026-09-30]

**The trap — local-green is NOT CI-green.** `.github/workflows/validate.yml` runs the gate as:

```
uvx --from git+https://github.com/Emasoft/claude-plugins-validation --with pyyaml \
    cpv-remote-validate plugin . --strict --verbose --report validation-report.md
```

That pulls the **LATEST** CPV from the git default branch — NOT the locally-installed
CPV that `publish.py --dry-run` uses. So a green local dry-run does **not** guarantee
green CI: a CPV release between your install and the CI run can surface new findings.
(CPV#142 documented 4 such CI-only failures for the *standard* `ci.yml` profile — none
affect this plugin, which uses `validate.yml` and has **no** `ci.yml`.)

^ATOM-REPRO-TAG [desc: "Reproduce the exact CI command locally before publish.py tags; tags are immutable — a post-tag CI failure rolls FORWARD with another patch bump, never a re-tag.", keywords: reproduce_exact_CI_command_before_tagging run_uvx_cpv-remote-validate_locally_confirm_VALID tags_are_immutable roll_FORWARD_never_re-tag patch_bump_after_CI_failure CLAUDE_PRIVATE_USERNAMES_not_set publish.py_tags_green_CI_verified v1.4.2_v1.4.3_reproduced_green, ocd: 2026-06-21, lmd: 2026-09-29]

**The fix — reproduce the EXACT CI command before tagging.** Run the `uvx …
cpv-remote-validate plugin . --strict` line above locally (no `CLAUDE_PRIVATE_USERNAMES`
— this plugin's CI does not set it) and confirm `VALID` / exit 0 BEFORE `publish.py`
tags. Tags are immutable; if CI fails post-tag you roll FORWARD with another patch
bump, you never re-tag. Verified 2026-06-21: v1.4.2 and v1.4.3 were both reproduced
green before tag → CI green.

## Governed by
- [[architecture]] — the publish pipeline is part of the project architecture hub.

## See also
- [[publish-changelog-generation]] — the OTHER publish.py gotcha (git-cliff `--unreleased -o` collapsed CHANGELOG history + a malformed cliff.toml template).
- [[publish-dependency-resolution-tag]] — the publish.py Step-12/13 tag gotcha ({name}--v{version} resolver tag pushed atomically).

## Notes and lessons learned
