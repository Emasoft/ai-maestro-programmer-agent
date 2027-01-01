---
name: publish-dependency-resolution-tag
description: "a plugin that declares a version-constrained dependency on THIS one fails to install with 'no git tag satisfying <range>' against a repo full of tags / why, and the {name}--v{version} tag that fixes it / CC resolver filters dependency tags by the '{plugin-name}--v' prefix, so a plain v{version} tag never matches / dependency install fails with no satisfying tag even though the repo is visibly full of releases / looked like an upstream Claude Code bug; it is the plugin-dependencies spec requirement the publisher never met / publish.py Step 12 creates the resolver tag alongside v{version} and Step 13 pushes all three refs in one atomic git push / never run `claude plugin tag <name>` — its positional arg is a PATH, not a tag name, so it silently creates nothing / does the {name}--v{version} tag trigger a workflow (no: release.yml fires only on v*.*.*, validate.yml has no tag trigger) / dependency_resolution_tag() raises on a missing plugin.json name rather than push an unknown--v tag nobody can resolve / keep the version pin; the missing tag, not the pin, was the bug (ai-maestro-programmer-agent#26)"
ocd: 2026-07-15
lmd: 2026-10-05
metadata:
  node_type: memory
  type: project
  tier: component
  functionality: architecture
publish-globally: false
---
^ATOM-RESV-FILT [desc: "CC (>=2.1.110) resolves a version-constrained dependency by filtering the repo's tags to the {plugin-name}--v prefix and taking the highest tag satisfying the range.", keywords: CC_dependency_resolver_tag_filter plugin-name--v_prefix_filter version-constrained_plugin_dependency_resolution how_does_claude_code_resolve_dependency_tag highest_tag_satisfying_range name_from_dependency_manifest plain_v_version_tag_never_matches code.claude.com_plugin-dependencies, ocd: 2026-07-15, lmd: 2026-09-29]

Claude Code (≥ 2.1.110) resolves a **version-constrained plugin dependency** by listing the
dependency repo's git tags, **filtering to those whose name starts with `{plugin-name}--v`**
(the name comes from the dependency's manifest, not its repo/dir name), and taking the
highest one satisfying the declared range
(<https://code.claude.com/docs/en/plugin-dependencies.md>). A plain `v{version}` tag does
**not** match that filter.

^ATOM-NOTAG-SAT [desc: "A repo tagging only v{version} is unresolvable as a constrained dependency: dependents fail with 'no git tag satisfying <range>' against a repo full of tags — a spec requirement never met (#26).", keywords: no_git_tag_satisfying_range dependency_install_fails_no_satisfying_tag repo_full_of_tags_but_unresolvable looks_like_upstream_CC_bug spec_requirement_never_met ai-maestro-programmer-agent#26 fleet_down_a_day ai-maestro-plugin_unresolvable, ocd: 2026-07-15, lmd: 2026-09-30]

So a repo that tags releases only `v{version}` is **unresolvable** as a constrained
dependency: every dependent fails to install with `no git tag satisfying <range>` — against
a repo visibly full of tags. It looks like an upstream CC bug; it is a **spec requirement the
publisher never met**. This exact gap on `ai-maestro-plugin` grounded the AI-Maestro fleet
for a day (`ai-maestro-programmer-agent#26`).

^ATOM-DEP-TAGFX [desc: "The fix (v1.4.5, TRDD-UMRQ84S9, 12f64c5): publish.py Step 12 creates the {name}--v{version} tag alongside v{version} (both annotated) and Step 13 pushes all three refs in one atomic git push.", keywords: publish.py_Step_12_dependency_tag publish.py_Step_13_atomic_push fix_shipped_v1.4.5 TRDD-UMRQ84S9 commit_12f64c5 both_tags_annotated_same_release_notes_body git_push_atomic_origin_HEAD_three_refs resolver_tag_alongside_v_version, ocd: 2026-07-15, lmd: 2026-09-30]

**The fix (shipped v1.4.5, `TRDD-UMRQ84S9`, commit `12f64c5`):** `scripts/publish.py`
Step 12 creates the dependency tag **alongside** `v{version}` (both annotated, same
release-notes body) and Step 13 pushes all three refs in **one** transaction:
`git push --atomic origin HEAD v{version} {name}--v{version}`.

^ATOM-NAME-JSON [desc: "dependency_resolution_tag() reads the name STRICTLY from plugin.json and raises on a missing one — not detect_plugin_info(), whose 'unknown' fallback would push an unresolvable unknown--v tag.", keywords: dependency_resolution_tag_raises_on_missing_name name_read_strictly_from_plugin.json detect_plugin_info_unknown_fallback unknown--v1.4.5_unresolvable_tag missing_name_fails_loudly wrongly_named_fails_silently why_not_detect_plugin_info, ocd: 2026-07-15, lmd: 2026-09-30]

Load-bearing facts (each cost thought to get right):
- **The tag name is read STRICTLY from `.claude-plugin/plugin.json`** by
  `dependency_resolution_tag()`, which **raises** on a missing/blank name. It deliberately
  does NOT reuse `detect_plugin_info()`, whose `"unknown"` fallback would push a tag named
  `unknown--v1.4.5` — published, resolvable by nobody. A missing tag fails loudly; a
  wrongly-named one fails silently.
^ATOM-TAG-COEX [desc: "Both tags coexist by design: GitHub Releases and the marketplace notify chain read v{version}; only the Claude Code dependency resolver reads {name}--v{version}.", keywords: both_tags_coexist_by_design which_tag_reads_what GitHub_Releases_read_v_version marketplace_notify_chain_reads_v_version only_CC_resolver_reads_name--v_version two_tags_same_commit_purpose, ocd: 2026-07-15, lmd: 2026-09-30]
- **Both tags coexist by design.** GitHub Releases + the marketplace notify chain read
  `v{version}`; only the CC resolver reads `{name}--v{version}`.
^ATOM-NOTRIG-WF [desc: "The {name}--v{version} dep tag triggers NO workflow: release.yml fires only on v*.*.* and validate.yml has no tag trigger, so exactly one Release run fires (for v{version}).", keywords: does_dependency_tag_trigger_a_workflow release.yml_fires_only_on_v*.*.* validate.yml_no_tag_trigger exactly_one_Release_run_fires both_tags_on_origin_same_commit v1.4.5_push_verified_all_CI_green dep_tag_matches_neither_workflow, ocd: 2026-07-15, lmd: 2026-09-29]
- **The dep tag triggers NO workflow.** `release.yml` fires on `v*.*.*` and `validate.yml`
  has no tag trigger at all, so `ai-maestro-programmer-agent--v1.4.5` (starts with `a`)
  matches neither — exactly one Release run fires, for `v{version}`. Verified on the v1.4.5
  push: both tags on origin pointing at the same release commit, all three CI runs green.
^ATOM-CLI-TRAP [desc: "Never run claude plugin tag <name>: its positional arg is a PATH, not a tag name, so the call silently creates nothing (cost the fleet a day); tests/test_publish_dependency_tag.py pins it shut.", keywords: never_run_claude_plugin_tag claude_plugin_tag_positional_arg_is_a_PATH silently_creates_nothing trap_cost_the_fleet_a_day tests/test_publish_dependency_tag.py how_to_create_the_resolver_tag_manually, ocd: 2026-07-15, lmd: 2026-09-30]
- **Never `claude plugin tag <name>`** — that CLI's positional arg is a **path**, not a tag
  name, so the call silently creates nothing (the trap that cost the fleet the day).
  `tests/test_publish_dependency_tag.py` pins it shut.
^ATOM-PIN-STAYS [desc: "The version pin (^2.7.0) stays: #26's original 'drop the pin' advice was retracted — the pin protects from a breaking core release; the missing tag, not the pin, was always the bug.", keywords: keep_the_version_pin drop_the_pin_advice_retracted ^2.7.0_pin_protects_breaking_core_release the_missing_tag_not_the_pin_was_the_bug #26_original_diagnosis_wrong retracted_in_own_comments, ocd: 2026-07-15, lmd: 2026-09-29]
- **The version pin stays.** `#26`'s original "drop the pin" advice was **retracted** in its
  own comments; the pin (`^2.7.0`) protects this plugin from a breaking core release, and the
  missing **tag** — not the pin — was always the bug.

## See also
- [[publish-changelog-generation]] — the other publish.py Step-10/12 gotcha (git-cliff).
- [[publish-ci-vs-dryrun]] — why a local-green publish gate is not the same as CI-green.
- feedback-a-selector-silently-drops-inputs (USER scope) — the general form of [^1]: a resolver's "no matching X" against a store that visibly has X is a filter/naming mismatch to read out of the tool's own spec, not an upstream bug.

## Notes and lessons learned
[^1]: [ocd:2026-07-15 lmd:2026-07-15] The symptom (`no git tag satisfying <range>` on a repo
  full of tags) screams "upstream resolver bug" and the first fleet-wide diagnosis said
  exactly that, prescribing "drop the version pin". Both were wrong. Lesson: when a resolver
  reports "no matching X" against a store that visibly HAS X, suspect a **naming/filter**
  mismatch (the resolver is looking for a differently-shaped name) before an upstream bug —
  and read the tool's own spec for the exact name shape it filters on.
