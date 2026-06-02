---
name: ampa-prrd-trdd-kanban
description: "MEMBER (programmer)'s role in the PRRD / TRDD / Kanban workflow. Use when this agent is the assignee of a TRDD in dev or testing — implementing code, running tests, recording commit SHAs, bouncing back from test failures, signalling completion."
allowed-tools: "Bash(python3:*), Bash(get-prrd.py:*), Bash(findprrd.py:*), Bash(findtrdd.py:*), Bash(kanban.py:*), Bash(git:*), Read, Edit, Write, Grep, Glob"
metadata:
  author: "Emasoft"
  version: "1.0.0"
---

## Overview

This is the MEMBER (programmer)'s role-specific layer of the PRRD /
TRDD / Kanban model. MEMBER is the implementer: when ORCHESTRATOR sets
`assignee:` and moves a TRDD to `dev`, MEMBER owns that TRDD's movement
through `dev → testing → ai_review` (and back to `dev` on test failure,
up to the project's `test-failures` threshold). One MEMBER per session;
many MEMBERs may work different TRDDs in parallel. For universal
mechanics, see the `prrd-trdd-kanban` skill in `ai-maestro-plugin`.

## Prerequisites

- The universal `prrd-trdd-kanban` skill (ai-maestro-plugin) for shared
  mechanics and the exempt-operations reference.
- A PRRD and `design/tasks/` TRDDs already established for the project.
- SERENA MCP for code navigation while implementing.
- A TRDD assigned to this session (`assignee: <member-session>`,
  `column: dev`), received via an AMP notification routed through COS.

## Instructions

1. Read the assigned TRDD frontmatter and body completely.
2. Check `relevant-rules:` and cite each with `get-prrd.py --cite <N>`;
   add any missing rule numbers to `relevant-rules:`.
3. If `delivery: pull-request`, create the feature branch
   `git checkout -b feature/TRDD-<id8>-<slug>`, then set
   `feature-branch:` in the TRDD and bump `updated:`.
4. Implement to the TRDD's acceptance criteria.
5. Stage and commit with the TRDD short-ref in the message
   (`git commit -m "feat: <change> (TRDD-<id8>)"`), then append the SHA
   to `implementation-commits:`.
6. Set `column: testing`, bump `updated:`, and run the union of
   `test-requirements:` and `audit-requirements:`; pipe output to
   `reports/member/<TS>-tests-<id8>.log`.
7. On pass: set `last-test-result: pass`, `last-test-at: <iso>`,
   `column: ai_review`, then AMP-send up the chain.
8. On fail: set `last-test-result: fail`, increment `test-failures:`,
   append a `## Test failure post-mortem <N>` section, set
   `column: dev`, fix, and re-iterate from step 5.

Exempt (no MANAGER approval): `dev → testing`, `testing → ai_review` on
pass, `testing → dev` on fail (mechanical bounce), recording
`implementation-commits`, appending post-mortems, setting
`feature-branch`, filing PRRD proposals via `prrd-edit.py propose`.
Non-exempt (request approval via COS): requesting a PR merge, changing a
TRDD's `task-type` or `release-via`, marking the TRDD `failed`.

## Output

- Commits whose messages carry the TRDD short-ref (and PRRD rule when
  relevant), with SHAs recorded in `implementation-commits:`.
- Test run logs and `last-test-result:` / `last-test-at:` fields.
- Column moves: `dev → testing`, `testing → dev` on failure,
  `testing → ai_review` on pass.

## Error Handling

- When `test-failures:` reaches the project threshold (default 5), stop
  iterating, write a `## Escalation note` in the TRDD body, and AMP-send
  ORCH (via COS) requesting reassignment or re-design. Wait for ORCH to
  escalate to ARCH or reassign before resuming.
- When `ai_review` rejects, treat findings as TRDD updates, implement,
  re-test, and re-submit. NEVER remove a test that surfaces a real bug —
  the test is the spec.

## Examples

- Assigned a `pull-request` TRDD: read it, cite PRRD S64.3, branch
  `feature/TRDD-1a2b3c4d-add-cache`, implement, commit
  `feat: add request cache (TRDD-1a2b3c4d, PRRD S64.3)`, record the SHA,
  move to `testing`, tests pass, move to `ai_review`.
- Tests fail at attempt 2: set `last-test-result: fail`, bump
  `test-failures:` to 2, append `## Test failure post-mortem 2`, move
  back to `dev`, fix the defect, re-commit, re-run.

## Resources

For the shared workflow mechanics and the exempt-operations reference,
consult the universal `prrd-trdd-kanban` skill bundled in
`ai-maestro-plugin`; its exempt-operations reference is the authority on
which transitions need MANAGER approval. The MEMBER persona lives in the
`ai-maestro-programmer-agent-main-agent` agent definition.
