---
name: trait
description: "Write, read, and cite traits: short files that each state one code quality that needs judgment and that a linter cannot check. Use when a review keeps finding the same kind of problem, when asked to add or edit a trait, or when a Builder or Reviewer must apply the traits a repository keeps. Grants no delegation authority."
---

# Trait

A skill says how to do a task. A trait says what the code must be like. A skill loads when its task comes up; a trait
applies whenever someone edits the code it covers.

A trait holds one rule that needs judgment. If a linter, a type, or a test can enforce the rule, use that instead and
do not write a trait.

## Where traits live

One file per trait in `.agents/traits/<name>.md` in the repository that owns the rule. The repository's agent
instructions tell every agent to read the traits whose subject matches the file before editing. Traits belong to a
codebase; do not install one repository's traits into another.

## Format

```markdown
---
name: replace-the-old-path
subject: >-
  Any change that adds a helper, hook or component meant to take over from existing code.
requirement: >-
  The same change moves every caller to the new path and deletes the old one. If a caller cannot
  move, the change says which and why.
applicability: >-
  A public export that must stay for hosts keeps a thin wrapper that calls the new path.
purpose: >-
  Five of eleven refactors in one review added a helper beside the old code and left both.
---

- Avoid: `formatDate2` added next to `formatDate`, with three callers still on the old one.
- Prefer: callers moved to `formatDate`, which now takes the options; the old body is gone.
```

- `name`: the rule as a short command. Reviews cite it, so it must read well in a finding.
- `subject`: which code the trait covers, in words an agent can match against the file it is editing.
- `requirement`: what must be true. One rule. If you need "and also", write a second trait.
- `applicability`: when the rule does not apply, and where its limits are. This field stops a trait from being
  followed into a worse result; do not leave it out.
- `purpose`: why the rule exists, with the failure that led to it when there was one.
- One `Avoid` and one `Prefer`, taken from real code where possible.

Keep a trait under about twenty lines. An agent reads every matching trait before each edit.

## Writing one

1. Start from findings, not from taste. Write a trait when the same problem has shown up in more than one review.
2. State the requirement so two reviewers would agree whether a given function breaks it.
3. Write `applicability` by asking where a builder obeying the rule to the letter would make the code worse.
4. Check the set: a new trait must not contradict or repeat one that exists.

## Using traits

- A brief names the traits that matter under `Context`, or points at the folder.
- A Builder reads the traits whose subject matches each file before editing it.
- A Reviewer reports each breach as `trait:<name>` with path and line, and says how the code breaks the
  requirement. A finding that fits no trait is still a finding; a pattern of them is a reason to write one.
- A breach the `applicability` field excuses is not a finding.
