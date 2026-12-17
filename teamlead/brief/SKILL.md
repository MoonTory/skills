---
name: brief
description: "The file formats that carry work between roles: the brief a worker starts from, the report it writes back, and the review of that report. Use when writing a brief for a Builder, Reviewer, Explorer, or Planner, when a Planner must return its plan as a brief, or when a worker must write the report or review a brief asks for. Grants no delegation authority."
---

# Brief

A worker starts without the conversation that led to its task. The brief is everything it knows, and the report is
everything the caller learns back. Both are files, so they survive a closed pane and a second reader can check them.

This skill defines formats only. It does not let any role spawn, delegate, or coordinate.

## The brief

Write one file per unit of work. Fill every section that applies; delete the ones that do not.

```markdown
# Brief: <the outcome in one line>

Role: build | review | explore | plan
Request: <the user request or decision this work traces to, quoted or linked>
Report to: <path of the file the worker writes>

## Outcome
What is true when the work is done. Then the non-goals.

## Use
How someone uses the result: the call site, the command, or the screen and its states. Write it as code or as
exact steps, not as a description.

## Scope
Owns:         paths this worker alone may edit
Do not touch: paths another worker or the caller owns
Commits:      none | by explicit path only

## Context
Facts the worker needs, each with a path. Decisions already made and who made them. Rules and traits to read
before editing.

## Checks
| # | Check | Proof | How | Pass when |
|---|-------|-------|-----|-----------|
| 1 | Expired token is rejected | test | `pnpm test auth/session` | new test fails on the old code, passes now |
| 2 | Sidebar keeps its width | ui | open /settings at 1280 and 390 wide | screenshots attached; sidebar is 240px at both |

## Limits
Timebox, standing rules, and when to stop and return to the caller.
```

`Use` comes before `Checks` on purpose. A wrong design shows in three lines of usage long before it shows in a
summary. If you cannot write the usage, the design is not settled; return that as an open decision.

## Checks and proof

A check is a statement someone can show to be true or false. "Works correctly" is not a check. Each check names one
proof, how to produce it, and what must be seen for it to pass.

| Proof | What the report must contain |
| --- | --- |
| `test` | The test name and its output. For a fix, the test fails on the old code first. |
| `command` | The exact command and the part of its output that shows the result. |
| `api` | The request or collection that ran, and the status and body that came back. |
| `ui` | Screenshots at the named sizes and states, plus any value the check names, read from the page. |
| `inspect` | The path and lines a reader opens to confirm it. Use only when nothing can be run. |
| `human` | Nothing from the worker. The named person looks; the worker says what to look at. |

For a `ui` check, follow `references/proof-ui.md`.

Prefer the proof that runs the real thing. Use `inspect` and `human` when no cheaper proof exists, not to avoid
writing one. If the worker cannot produce a proof with the tools it has, the brief says who will.

## The report

The worker writes one file at the `Report to` path. It does not say the work is done unless every check has proof.

```markdown
# Report: <brief title>

Status: DONE | PARTIAL | BLOCKED

## Use
The usage from the brief, as it was built. Note every difference.

## Checks
| # | Result | Evidence |
|---|--------|----------|
| 1 | pass | `pnpm test auth/session`: 14 passed; `rejects expired token` failed before the change |
| 2 | fail | screenshots/settings-390.png: sidebar is 200px |

## Changes
Files changed, one line each.

## Deviations
Anything built that the brief did not ask for. Anything the brief asked for that was not built. Say why.

## Open
Questions and risks the caller must decide.
```

Evidence is the command with its real output, or the path of a saved artifact. A sentence that a check passed is not
evidence. A check that was not run is reported as `not run`, with the reason.

## The review

A Reviewer writes one file at its own `Report to` path.

```markdown
# Review: <brief title>

Verdict: APPROVE | REQUEST CHANGES | BLOCKED

## Findings
Blocking first. Each has a path and line, what is wrong, and what it causes. Cite a broken trait as `trait:<name>`.

## Proof
Which checks the reviewer ran again, and which reports it took on trust.

## Design
What the reviewer would change after writing ordinary code against the result.

## Can delete
Code this change makes dead, and anything built that the brief did not ask for.
```

## Sizing

Collapse the brief for a small task: outcome, scope, and one check may be enough. Never drop `Request`, `Checks`, or
`Report to`. A brief that needs more than about seven checks is usually two units of work.
