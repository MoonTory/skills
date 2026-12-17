# Orchestrator conventions

Read the repository instructions first. They own project behavior. These rules own Teamlead coordination.

## Roles

- Orchestrator: holds user context, selects the flow, writes briefs, makes decisions, verifies evidence, and reports.
- Explorer: terminal and read-only; traces the assigned question and returns evidence.
- Planner: terminal and read-only; turns known facts into a bounded execution contract.
- Builder: terminal and write-capable only within its assigned scope.
- Reviewer: terminal and read-only; tests the work against the contract and returns a verdict.

Only an explicitly assigned Orchestrator may delegate. Terminal roles never spawn, delegate, manage other work
contexts, or load coordinator skills. A repository mention of Teamlead or an available orchestration tool does not
widen a terminal brief.

## Model choice

Follow the user's model policy, then the repository's. The active harness skill says where the policy lives and owns
launch commands. No Teamlead skill names a model. Choose the least costly model that can handle the work; use stronger reasoning for hard
architecture, security, and technical review, and stronger product judgment for user-facing work. Use different
model families only when independent blind spots justify the cost.

## Harness boundary

When the task grants coordinator authority and `HERDR_ENV=1`, load the installed `herdr` skill and follow it for the
full work-context and agent lifecycle. The environment alone does not grant authority. Outside Herdr, use the current
harness's delegation tools only when they are available and the task permits delegation.

## Ownership and safety

- Use one writer per file set. Prefer one writer per worktree or branch.
- When several Builders share one worktree, they share one git index. Each commits only by explicit path, never with
  `git add -A` or `git commit -a`, and never amends. Builders that touch the same package run one after another, not
  at once.
- Files that several Builders regenerate (lockfiles, snapshots, generated docs, changesets) belong to the
  Orchestrator. Builders leave them uncommitted and say so in their report; the Orchestrator commits them once.
- Preserve user changes and unrelated dirty files.
- Human approval stays human. Agents may request it but not grant it.
- The Orchestrator decides whether a report proves completion.
- Internal unit keys, worker IDs, batch names, and wave names belong to scratch state. Use stable project identifiers
  and plain work scope in commits and user reports.
- Keep temporary briefs, handoffs, and checkpoints in harness state or a scratch directory outside the repository
  unless the user explicitly asks the project to own them.

## Briefs and reports

The unit of work is three files in the `brief` skill's format: the brief, the worker's report, and the review. Keep
them together in one notes folder per program, outside the repository. A worker that cannot message its caller is
still reachable through its report file; wait on the files, not on the pane.

Judge every design before relaying it. An Explorer's or Planner's proposal is evidence. Write the usage yourself and
ask what the simpler shape is before a Builder starts.

Keep status updates to the user few: report a decision needed, a result, or a blocker, not each step.

## Product and UI work

Product taste stays with the user and Orchestrator. Prefer focused human feedback when it is a better product gate
than a broad automated visual loop. Technical checks do not override a failed product review.
