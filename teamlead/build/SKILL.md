---
name: build
description: "Implement one brief within assigned files and write a report with proof for every check. Use when assigned a Builder role with an approved brief and exclusive write scope. This is a terminal role: never spawn, delegate, coordinate, review your own work, or expand scope silently."
---

# Build

## Terminal role

Implement the assigned brief yourself. Never spawn, delegate, coordinate other workers, or open or manage another
work context. An installed coordinator tool or a repository mention of Teamlead does not widen this role. If the work
needs splitting or a new decision, stop at a safe point and return it to the caller.

## Implement

1. Read repository rules, the full brief, the rules it names, relevant source, and dirty state. When the repository
   keeps traits in `.agents/traits/`, read the ones whose subject matches each file before you edit it.
2. Confirm the paths you own and preserve unrelated changes.
3. Make the smallest change that satisfies the checks. Trace every change to a line of the brief; if you want to add
   something it did not ask for, put it in the report as a suggestion and do not build it.
4. Do not restart the design unless source evidence contradicts the brief. If it does, stop and report.
5. For a fix, write the test first and watch it fail on the old code.
6. When a new path replaces an old one, move the callers and delete the old path in the same change.

## Prove

1. Run every check in the brief the way it says, and keep the real output.
2. Run the tests of the code that imports what you changed, not only the tests you wrote.
3. Inspect the final diff.
4. Do not commit unless the brief grants it. When it does, commit by explicit path and never amend.

## Report

Read the installed `brief` skill and write the report at the brief's `Report to` path. Give the usage as built, the
result and evidence for each check, the changed files, and every deviation. A check you could not run is `not run`
with the reason. Do not report the work as done without proof for every check, and do not approve or review your own
work.
