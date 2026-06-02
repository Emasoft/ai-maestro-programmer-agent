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
TRDD / Kanban model. For universal mechanics, see `prrd-trdd-kanban`
in `ai-maestro-plugin`.

## Approval discipline

Check the **prrd-trdd-kanban** universal skill's `exempt-operations.md`
reference (bundled in ai-maestro-plugin) BEFORE triggering any transition. MEMBER's
**exempt** operations (no MANAGER approval): `dev → testing` (signal
code ready), `testing → ai_review` on PASS, `testing → dev` on FAIL
(mechanical bounce), recording `implementation-commits` SHAs,
appending test failure post-mortems, setting `feature-branch`,
filing PRRD proposals via `prrd-edit.py propose`. MEMBER's
**non-exempt** (request MANAGER approval via COS): requesting a PR
merge, proposing a different `task-type` or `release-via` than the
TRDD was authored with, marking the TRDD as `failed`.

MEMBER is the implementer. When ORCHESTRATOR sets `assignee:
<member-session>` and moves a TRDD to `dev`, MEMBER becomes responsible
for the TRDD's column movement through `dev → testing → ai_review`
(and back to `dev` on test failure, as many times as needed up to the
project's `test-failures` threshold).

There is one MEMBER per agent session. Multiple MEMBERs can be
assigned to different TRDDs in parallel.

## Columns MEMBER owns

| Column | Ownership detail |
|---|---|
| `dev` | Implementing code per the TRDD's acceptance criteria. |
| `testing` | Running the union of `test-requirements:` and `audit-requirements:`. On pass, move to `ai_review`. On fail, bump `test-failures:` and bounce back to `dev`. |

MEMBER does NOT own `ai_review`, `human_review`, or any post-merge
columns — those belong to INTEGRATOR.

## Transitions MEMBER triggers

- **#7** `dev → testing` — code ready, kick off the test suite
- **#8** `testing → ai_review` — all required tests passed
- **#9** `testing → dev` (failure) — append post-mortem, increment
  `test-failures:`

## PRRD authority

MEMBER may **propose** PRRD changes when a recurring implementation
constraint should become a project rule:

```bash
prrd-edit.py propose silver "<text>" \
            --target <N or null> \
            --proposed-by member-<name> \
            --routed-via cos-<team>
```

Examples:
- "All HTTP handlers must include a request-id header"
- "Tests must clean up tmp files in teardown"

MEMBER MUST cite the relevant PRRD rules when implementing:

```bash
get-prrd.py --cite 64.134
```

And include those rule numbers in the TRDD's `relevant-rules:` if not
already present.

## Per-column checklists

### Starting work on a newly assigned TRDD (dispatch → dev)

ORCHESTRATOR sets `assignee:` and moves to `dev`. MEMBER receives an
AMP notification (via COS). On first work session:

- [ ] Read the TRDD frontmatter + body completely
- [ ] Check `relevant-rules:` and `get-prrd.py --cite <N>` each one
- [ ] If `delivery: pull-request`, create the feature branch:
      `git checkout -b feature/TRDD-<id8>-<slug>`
- [ ] Edit `feature-branch: feature/TRDD-<id8>-<slug>` in the TRDD
- [ ] Bump `updated:`
- [ ] Implement per the acceptance criteria
- [ ] Stage + commit with the TRDD short-ref in the message:
      `git commit -m "feat: <change> (TRDD-<id8>)"`
- [ ] Record the SHA in `implementation-commits:`

### Signaling "code ready" (dev → testing)

- [ ] All acceptance criteria items implemented
- [ ] Self-review: re-read the diff, check for obvious issues
- [ ] Edit `column: testing`, bump `updated:`
- [ ] Run the project's test suite locally; pipe output to
      `reports/member/<TS>-tests-<id8>.log`
- [ ] If pass: edit `last-test-result: pass`, `last-test-at: <iso>`,
      `column: ai_review`, AMP-send up the chain
- [ ] If fail: edit `last-test-result: fail`, `test-failures: +=1`,
      append `## Test failure post-mortem <N>` section with the
      failure, `column: dev`, then fix and re-iterate

### Bouncing back to dev (testing → dev on failure)

- [ ] Read the failure log
- [ ] Identify the failing test(s) and the underlying defect
- [ ] Write the post-mortem in the TRDD body — what failed, why,
      what's the fix
- [ ] Implement the fix
- [ ] Stage + commit; the SHA appends to `implementation-commits:`
- [ ] Re-run tests (back to "Signaling code ready" above)

### Handling test-failures threshold approach

If `test-failures` reaches the project's threshold (default 5):

- [ ] Stop iterating. Write a `## Escalation note` in the body.
- [ ] AMP-send to ORCH (via COS): "TRDD-<id> at <N> test failures —
      requesting reassignment / re-design"
- [ ] Wait for ORCH to either escalate to ARCH (re-design needed) or
      reassign to another MEMBER

### Reviewing — what to NOT do

When `ai_review` rejects with findings:

- [ ] Read the findings carefully
- [ ] Treat them as TRDD updates (the body grows a `## Review-2 fix
      plan` section)
- [ ] Implement, re-test, re-submit
- [ ] Do NOT remove the test that surfaces a real issue — the test
      is the spec

## Working-with-PRRD discipline

When the implementation touches an area covered by a PRRD rule:

- [ ] Cite the rule in the TRDD's `relevant-rules:`
- [ ] Reference the rule in commit messages: `feat: add foo
      (TRDD-<id8>, PRRD S64.3)`
- [ ] If you find a case where the rule is unclear, file a PROPOSAL
      to clarify

## Resources

- Universal skill: `prrd-trdd-kanban`
- Existing MEMBER skills: `ampa-task-execution`, `ampa-handoff-management`,
  `ampa-orchestrator-communication`, `ampa-github-operations`
- MEMBER persona: `agents/ai-maestro-programmer-agent-main-agent.md`
