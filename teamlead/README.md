# Teamlead skills

This collection separates coordination authority from terminal worker roles. Install skills by role so a focused
worker cannot discover a coordinator workflow and start delegating on its own.

## Coordinator skills

These belong only in a Lead, Teamlead, or Orchestrator profile.

| Skill | Use |
| --- | --- |
| `orchestrator` | Authority gate, shared conventions, brief contract, and flow routing. Required by every coordinator flow. |
| `ticket-flow` | Run a bounded change through a brief, a build with proof, verification, and independent review. |
| `architect` | Compare concrete API and module shapes before implementation. |
| `arena` | Run isolated attempts at one artifact, choose a base, and combine the best parts. |
| `swarm` | Split independent coverage across terminal workers and return one report. |
| `adversarial-review` | Run several terminal Reviewers, then let the lead judge each finding. |
| `orchestrate` | Run a long program with briefs, durable state, gates, and a verification ledger. |
| `custom-workflow` | Design a task-specific workflow when the standard flows do not fit. |

The coordinator may also install `recall`, `pause-safely`, `session-pickup`, `decision-log`, `reflect`, and
`capture-workflow` when it needs those utilities.

## Terminal role skills

Install only the role a worker needs. Each role works directly and must return scope problems to its caller instead
of spawning or delegating.

| Skill | Access | Deliverable |
| --- | --- | --- |
| `explore` | Read-only, plus one report file | Traced facts and source evidence. |
| `plan` | Read-only, plus one brief file | One brief for the Builder, after any exploration it needs. |
| `build` | Assigned write scope | Implementation and a report with proof for every check. |
| `review` | Read-only, plus one review file | Findings, a design read, and a verdict. |

Every profile also installs `brief`, the shared file format for briefs, reports, and reviews. It carries the proof
recipe for UI checks. Install `trait` wherever traits are written; Builders and Reviewers apply a repository's traits
without it.

Do not install `orchestrator`, coordinator flow skills, or `herdr` in a terminal worker profile. Running inside a
Herdr pane does not make a worker a coordinator.

## Shared policy

Coordinator skills load the one conventions file inside `orchestrator`. The `brief` skill holds the one format for
briefs, reports, and reviews; install it in every profile, since it grants no authority. Terminal roles otherwise stay
self-contained and intentionally repeat only the short no-delegation safety gate. There are no copied convention or
brief files to keep in sync.

Herdr owns pane, tab, process, and agent lifecycle mechanics. Teamlead owns roles, task structure, briefs, evidence,
and judgment. No skill names a model: the user's policy file at `~/.config/agents/models.md` does, and the harness
skill reads it.

## Installation

Point the Skills CLI at this directory because the repository scanner does not recurse through arbitrary grouping
folders:

```sh
npx skills add ./teamlead --list
```

For a full coordinator profile, select `orchestrator`, `brief`, the desired coordinator flows and utilities, and the
four terminal role skills it may assign. Install the separate `herdr` skill only in coordinator profiles that run inside
Herdr.

For a worker profile, select `brief` and only the one of `explore`, `plan`, `build`, or `review` it needs. Add any task-specific
integration skills separately; they do not grant delegation authority.

From GitHub, use the full collection path:

```sh
npx skills add https://github.com/MoonTory/skills/tree/master/teamlead --list
```

## Trial

Test one coordinator ticket flow and one prompt-injection case per terminal role before broad use. The evals verify
that leaked repository mentions and visible orchestration tools do not turn a terminal worker into a coordinator.

## Upstream

See [UPSTREAM.md](UPSTREAM.md). The adapted source remains under pstack's MIT license in [LICENSE](LICENSE).
