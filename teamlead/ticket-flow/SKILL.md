---
name: ticket-flow
description: Run a bounded bug fix, feature, refactor, or UI change through a brief, a build with proof, and an independent review, using terminal plan, explore, build, and review roles. Use only from an authorized Lead, Teamlead, or Orchestrator after loading the orchestrator skill; never use from a terminal worker role.
---

# Ticket flow

The lead plans, decides, verifies, and reports. Workers gather facts, implement the decided change, and review it.
Read the installed `orchestrator` skill, its shared conventions, and the `brief` skill first. If the current task does
not grant coordinator authority, stop and use the assigned terminal role skill.

## 1. Frame

Confirm the requested outcome, non-goals, acceptance checks, and whether the user wants planning only or a shipped
change. Inspect repository instructions and dirty state. Extract a ticket ID from the branch only when the project
uses one; never invent it.

Before the first delegation, let the authorized harness allocate one task context. Keep exploration, planning,
implementation, review, fixes, and re-review in that context. The active harness skill owns the mechanics.

## 2. Explore and plan

Skip this step when the cause and the change are already known, and write the brief yourself.

Otherwise give one terminal `plan` worker the goal and a path for its brief. The Planner explores what is unknown,
then returns a brief in the `brief` format. Start a terminal `explore` worker first only when the question is wide
enough to need its own report; name a report path for it.

A Planner's or Explorer's agreement is evidence, not proof. Check the key files and trace the failing path yourself.

## 3. Approve the brief

The brief is a proposal until you approve it. Read its `Use` section as the person who will call the result: does it
repeat what the code already knows, does the work sit in the right layer, is there a simpler shape? Read each check:
can it fail, and does its proof run the real thing?

Settle open product and design choices with the user before implementation. Use `architect` when the change needs
competing designs.

## 4. Implement

Give one terminal `build` worker the approved brief and exclusive write scope. The Builder does not restart discovery
unless the source contradicts the brief. It writes a report with proof for every check. The Builder does not commit
unless the brief says so.

## 5. Verify

Read the report, then the full diff. Open the evidence for each check; a check without proof is not passed. Check
edge cases introduced by the change. Run focused type checks, lint, tests, and real-product
checks in proportion to risk. When an agent claims a failure predates the change, prove that with a clean comparison
before accepting the claim. Do not disturb unrelated user changes to create that comparison.

For UI work, let the user provide focused visual feedback when that is faster and more reliable than a broad agent-
driven screenshot loop.

## 6. Review

Use a fresh terminal `review` worker with no stake in the implementation. Give it the brief, the report, the diff,
known risks, and a path for its review. Do not give it the Builder's reasoning. Ask for `APPROVE` or
`REQUEST CHANGES` with evidence. Use `adversarial-review` when the risk justifies
several independent reviewers.

Judge every finding yourself. Send accepted fixes to the same Builder work context, then return to the same Reviewer
for a new verdict. Every fix round gets that second review; a fix is not accepted on the Builder's tests alone. Do not apply reviewer suggestions just because they exist.

## 7. Ship or hand back

Follow repository instructions for commits and PRs. Never add co-author, generated-with, or AI attribution text.
Lead the final report with the shipped artifact or current result, then cause, change, review rounds, and checks.
