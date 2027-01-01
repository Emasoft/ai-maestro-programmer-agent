# Memory scope-leak — PROJECT pages carrying machine/user-private data

The PROJECT memory scope (`<git-root>/.claude/project/memory/`) is git-tracked
and PUSHED, so it MUST NOT carry machine/user-private material. The pages below
carry a leak class that MAY belong in the LOCAL scope
(`~/.claude/projects/<slug>/memory/`, never pushed).

**VERIFY EACH MATCH BEFORE ACTING — these are SHAPE matches, not meaning
matches, and a false positive is COMMON.** Demoting a correctly-PROJECT page
removes it from the pushed corpus every contributor shares, so acting on an
unverified hit DESTROYS shared knowledge. Open the page, find the token, and
confirm it is genuinely machine/user-private. Known systematic collisions:

- `machine-host` fires on ANY `.local` suffix. Legitimate non-host senses seen
  in practice: scope/team placeholders (`default.local`, `myteam.local`,
  `org.local`) and the FILENAME `settings.local.json` — a page documenting that
  config file is flagged for naming its own subject.
- `pii:us_passport` is `[A-Z]` + 8 digits, which is also the shape of a
  governance/verdict id (`G20260731`) and of many date-suffixed ids. A corpus
  that mints ids in that shape collides with it systematically.

Only when the hit is REAL: demote the offending fact to LOCAL (move it, or
rewrite the page portable). If the hit is a false positive, leave the page
ALONE — do not 'fix' it, and do not delete the knowledge. The janitor only
SURFACES — it never edits a page (RULE 0), and neither should an agent acting
on an unverified match.

## Pages with leak candidates

- `.claude/project/memory/publish-changelog-generation.md` — high-entropy secret — demote to LOCAL scope

_Surfaced by the `memory-scope-leak` detector. Resolve by moving the private fact to the LOCAL scope (the harness `# Memory` dir), or by rewriting the PROJECT page to be portable (no usernames/paths/hosts/secrets). Re-run clears this once the leak is gone._
