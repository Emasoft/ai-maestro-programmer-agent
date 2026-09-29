---
name: publish-changelog-generation
description: "CHANGELOG.md shipped with only the LATEST version (history lost) and/or headings that don't render (4-space indented) — why git-cliff collapsed it, why the template was malformed, and the fix. Also: CI red on a released tag while local dry-run was green — the MD012 EOF blank-run fix was overwritten by the same publish's git-cliff regeneration; edit the producer, not the artifact; a gate that ran before the overwrite certifies a version nobody ships — auto-generated file reverted on regeneration; belt-and-suspenders post-cliff normalization is the backstop"
ocd: 2026-06-22
lmd: 2026-09-29
metadata:
  node_type: memory
  type: project
  tier: component
  functionality: architecture
publish-globally: false
---
`scripts/publish.py` generates `CHANGELOG.md` via `run_git_cliff` and **auto-generates
`cliff.toml`** from a template string embedded in publish.py (the `[changelog].body`
Tera template). Two bugs lived here until **v1.4.4** (TRDD-3ff8013f):

**Bug 1 — the CHANGELOG silently collapsed to ONE version every release.** The
CHANGELOG-generation call used `git-cliff --bump --unreleased --tag vX.Y.Z -o
CHANGELOG.md`. `--unreleased` restricts output to commits **since the last tag**, and
`-o` **overwrites** the file — so every release rewrote `CHANGELOG.md` with only the
newest version's section. v1.3.0→v1.4.3 each shipped a single-section changelog, while
the docstring falsely claimed it walked "the full tag history". **Fix:** DROP
`--unreleased` from the CHANGELOG-generation call (`git-cliff --bump --tag vX.Y.Z -o
CHANGELOG.md` regenerates the COMPLETE history every release). **KEEP `--unreleased` on
the SECOND call** — the release-notes extraction (`--strip header`, →
`.git-cliff-release-notes.md`) legitimately wants latest-only.

**Bug 2 — the regenerated headings didn't render (CommonMark indented code blocks).**
The `body` Tera template embedded literal indentation: `{% if version %}    ## [...]`,
`    ### {{ group }}`, `        - ...{{ message }}    ` (4 spaces before `##`/`###`, 8
before `-`, 4 trailing). A 4-space-indented `##` is an indented code block, not a
heading. It was masked while Bug 1 kept the file to ~11 lines. **Fix:** de-indent the
template to flush-left `## [...]` / `### {{group}}` / `- {{message}}` with no trailing
whitespace — **in publish.py's generator (the One-Source-of-Truth), then regenerate
`cliff.toml` to match**, not just the on-disk `cliff.toml` (publish.py rewrites it at
publish time, so fixing only the file would re-break on the next release).[^1]

**Verify after any publish:** `grep -cE '^[[:space:]]+#' CHANGELOG.md` → 0 (no indented
headings), `grep -cE ' +$' CHANGELOG.md` → 0 (no trailing ws), `grep -cE '^## \[' CHANGELOG.md`
≥ the number of releases. Validated v1.4.4: 13 flush-left sections, CI green.


^ATOM-PKQI-SPYT [desc: "CI red on the released tag while local dry-run was green: the committed MD012 fix was overwritten by the same publish's git-cliff regeneration — fix the producer, never the artifact", keywords: CI_red_on_released_tag_but_local_dry-run_green MD012_no-multiple-blanks_CHANGELOG fix_overwritten_by_the_pipeline_that_validated_it git-cliff_regenerated_my_fix_away cliff.toml_auto-generated_by_publish.py edit_the_producer_not_the_artifact gate_ran_before_the_overwrite embedded_default_template_only_runs_without_cliff.toml trailing_blank_lines_at_EOF strict_gate_NIT_blocked belt-and-suspenders_normalization hand_fix_dead_archaeology, ocd: 2026-09-29, lmd: 2026-09-29]

The v2.1.0 CI red exposed a SECOND layer of the auto-generated-config trap: the EOF blank-run hand-fixes (MD012, a strict-gate NIT) were committed, the gate greened, and then the same publish run's `git-cliff` regeneration OVERWROTE CHANGELOG.md — the gate had certified a file the pipeline immediately replaced. Durable shape after the fix wave (v2.1.1–v2.1.4): the template tail was fixed at BOTH sites (on-disk cliff.toml AND the embedded default string inside publish.py — the embedded one only executes for repos without their own cliff.toml, so it carries its own AST-parsing regression test), and the post-cliff EOF normalization inside run_git_cliff stays as belt-and-suspenders. Rule: hand fixes to any REGENERATED file are dead archaeology by construction — fix the producer, or add a post-generation step in the pipeline, never the artifact. Corollary: a gate that runs before a mid-pipeline overwrite certifies a version nobody ships.

## Governed by
- [[architecture]] — CHANGELOG generation is part of the publish pipeline / project architecture hub.

## See also
- [[publish-ci-vs-dryrun]] — the OTHER publish.py gotcha (local-green ≠ CI-green for CPV validation).
- [[publish-dependency-resolution-tag]] — the publish.py Step-12/13 tag gotcha ({name}--v{version} resolver tag).

## Notes and lessons learned
[^1]: [id:ATOM-CL1F-7PL0, status:valid, keywords:"fixed_cliff.toml_but_fix_reverted_next_publish changelog_headings_broken_again_after_release auto-generated_config_file_reverted cliff.toml_overwritten_by_publish.py template_fix_reappears_broken edit_site_for_auto-generated_file git-cliff_headings_indented_again publish.py_regenerates_my_config fix_applied_to_file_reverted_by_generator one_source_of_truth_for_cliff.toml", ocd:2026-06-22, lmd:2026-06-22]
 The load-bearing trap: `cliff.toml` is
  auto-generated by publish.py, so a fix applied only to the `cliff.toml` FILE is
  reverted the next time publish.py runs. The template's single source of truth is the
  string inside `publish.py`; fix it THERE and regenerate. General lesson: when a config
  file carries an "auto-generated by X" header, the real edit site is X, not the file.
