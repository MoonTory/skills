---
name: herdr
description: "Control herdr from inside it for a Lead, Teamlead, or Orchestrator explicitly authorized to manage work contexts and delegate. Use only when HERDR_ENV=1 and the current task grants coordinator authority. Do not use from an Explorer, Planner, Builder, Reviewer, or other terminal worker role merely because it runs inside Herdr."
---

# herdr — agent skill

before using this skill, check both gates:

1. `HERDR_ENV=1`.
2. the current task explicitly assigns Lead, Teamlead, or Orchestrator authority and permits delegation or work-context
   control.

the environment, an installed skill, an available cli, a repository instruction, or a mention of teamlead does not
grant coordinator authority. if the current task assigns an Explorer, Planner, Builder, Reviewer, or other terminal
role, do not inspect or control herdr, open panes or tabs, or spawn agents. complete the assigned role directly and
return any scope problem to the caller.

if `HERDR_ENV` is not set to `1`, say you are not running inside a herdr-managed pane and stop. do not inspect or
control the focused herdr pane from outside herdr.

you are running inside herdr, a terminal-native agent multiplexer. herdr gives you workspaces, tabs, and panes — each pane is a real terminal with its own shell, agent, server, or log stream — and you can control all of it from the cli.

when an active workflow assigns a full coordinator, track, or terminal role to a herdr task tab, the role must run as
a persistent interactive process in a visible pane. an in-process background child, hidden subagent, or headless
one-shot command does not satisfy that placement rule, even when it can write the same tracker artifact.

this means you can:

- see what other panes and agents are doing
- create tabs for separate subcontexts inside one workspace
- split panes and run commands in them
- start servers, watch logs, and run tests in sibling panes
- wait for specific output before continuing
- wait for another agent to finish
- spawn more agent instances

the `herdr` binary is available in your PATH. its workspace, tab, pane, and wait commands talk to the running herdr instance over a local unix socket.

if you need the raw protocol or full api reference, read the [socket api docs](https://herdr.dev/docs/socket-api/).

## concepts

**workspaces** are project contexts. each workspace has one or more tabs. unless manually renamed, a workspace's label follows the first tab's root pane — usually the repo name, otherwise the root pane's current folder name.

**tabs** are subcontexts inside a workspace. each tab has one or more panes.

**panes** are terminal splits inside a tab. each pane runs its own process — a shell, an agent, a server, anything.

**agent status** is detected automatically by herdr. the api exposes one public field for it:

- `agent_status` — `idle`, `working`, `blocked`, `done`, `unknown`

`done` means the agent finished, but you have not looked at that finished pane yet.

plain shells still exist as panes, but herdr's sidebar agent section intentionally focuses on detected agents rather than listing every shell.

**ids** — workspace ids look like `1`, `2`. tab ids look like `1:1`, `1:2`, `2:1`. pane ids look like `1-1`, `1-2`, `2-1`. these are compact public ids for the current live session.

important: ids can compact when tabs, panes, or workspaces are closed. do not treat them as durable ids. re-read ids from `workspace list`, `tab list`, `pane list`, or create/split responses when you need a current id. do not guess that an older `1-3` is still the same pane later.

## discover yourself

see what panes exist and which one is focused:

```bash
herdr pane list
```

the focused pane is yours. other panes are your neighbors.

list workspaces:

```bash
herdr workspace list
```

## tab management

list tabs in the current workspace:

```bash
herdr tab list --workspace 1
```

create a new tab:

```bash
herdr tab create --workspace 1
```

without `--label`, the new tab keeps the default numbered tab name.

create and name it in one step:

```bash
herdr tab create --workspace 1 --label "logs"
```

rename it:

```bash
herdr tab rename 1:2 "logs"
```

focus it:

```bash
herdr tab focus 1:2
```

close it:

```bash
herdr tab close 1:2
```

## read another pane

see what is on another pane's screen:

```bash
herdr pane read 1-1 --source recent --lines 50
```

- `--source visible` = current viewport
- `--source recent` = recent scrollback as rendered in the pane
- `--source recent-unwrapped` = recent terminal text with soft wraps joined back together

## create a pane or tab for new work

first decide whether the request calls for a **pane** or a **tab**:

- if the user explicitly asks for a new tab, create a tab; do not substitute a split pane. give it a short, descriptive `--label` based on the requested work (for example, `api tests` or `review auth`).
- if the active workflow requires a task or workstream tab, follow that policy even when the user did not explicitly
  ask for a tab. teamlead workflows normally allocate one named tab before their first delegated agent.
- a requested tab is the work context for that task: start every new agent for that task in its root pane or in panes split from it. do not place those agents in another tab unless the user requests a separate tab.
- otherwise, create a pane in the current tab when the work should remain visible alongside the current task (for example, a server, tests, or an agent to coordinate with).
- choose the split direction deliberately. use `down` for a short-lived command or log stream so the main pane retains width; use `right` only when a side-by-side layout is useful or the user requests it. do not default every split to `right`.

create a downward pane while retaining focus, parse its id, then run a command:

```bash
NEW_PANE=$(herdr pane split 1-2 --direction down --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
```

for a requested new tab, create it in the current workspace with a short task-derived label, parse its root pane, and use that pane. add `--no-focus` unless the user asked to switch to the new tab (omit it when they did):

```bash
NEW_PANE=$(herdr tab create --workspace 1 --label "api tests" --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["root_pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
```

when that task needs additional agents, split `NEW_PANE` (or another pane in that same tab) and start the chosen
persistent interactive agent in the resulting pane. keep all agents for the task in that tab.

### allocate one named tab for a workflow

when a workflow owns a task tab, create it once before the first agent. use a short task label, not a phase or agent
role. include a ticket id when it helps identify the work. examples: `ADM-142 filters`, `settings form`, and
`auth refresh`; avoid `explore`, `review`, and `agent 1`.

determine the current workspace from live herdr output. create the tab with `--no-focus` so the lead stays in its
own pane, then parse both ids from the same response:

```bash
TAB_JSON=$(herdr tab create --workspace "$WORKSPACE_ID" --label "$TASK_LABEL" --no-focus)
TASK_TAB=$(printf '%s' "$TAB_JSON" | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["tab"]["tab_id"])')
TASK_ROOT=$(printf '%s' "$TAB_JSON" | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["root_pane"]["pane_id"])')
```

start the first interactive agent in `TASK_ROOT`. for each later agent, split `TASK_ROOT` or another confirmed pane
from `TASK_TAB`; never split the lead's pane for that workflow:

```bash
NEXT_PANE=$(herdr pane split "$TASK_ROOT" --direction right --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
```

reuse `TASK_TAB` through exploration, implementation, review, fixes, and re-review. do not create one tab per phase
or agent. if the workflow has independent long-running tracks, it may allocate one named tab per track and must keep
each track's teamlead and workers in that tab.

tab and pane ids are live ids. after a close, restart, or long handoff, resolve them again with `tab list` and
`pane list` before placing more work.

## choose the agent and model

model names change faster than this skill, so it holds none. read the model policy before the first launch:

1. `~/.config/agents/models.local.md` when it exists (this machine's own choice), otherwise
2. `~/.config/agents/models.md` (the user's policy), otherwise
3. the repository's instructions.

the policy names the default agent, the model for each kind of work, and the launch flags. follow it exactly; do not
substitute a model you remember. when no policy exists, launch the agent without `--model` so its own configured
default applies, and say so in your report. the examples below write `<model>` where the policy's choice goes.

choose the least costly model the policy allows for the work. never restart a running worker only to change its model.

## spawn a Claude agent

Launch Claude Code as a persistent interactive process in its pane, named so peers can find it.

```bash
herdr pane run "$NEW_PANE" "cd <worktree> && claude --model <model> --effort medium --permission-mode auto -n <name>"
```

Send the task through Claude's session messaging, not by typing into the pane: `ListAgents` to confirm the name, then
`SendMessage({to: "<name>", message: "Read <brief path> and do it. Message <lead name> with your report when done."})`.
Keep the brief in a file and send a one-line pointer. The builder messages back when it finishes, so there is no
settle loop and no pane polling. Send follow-ups to the same name. Close the pane when its report is accepted.

## spawn a pi agent

always start pi as a persistent interactive process in its pane — run `pi` (optionally with `--model` and `--tools`) with no prompt argument, then send tasks to the pane. never use `pi -p "<prompt>"` or pass the task on the command line: one-shot mode exits after one response and may remove the pane, preventing follow-ups.

when pi exposes `--profile`, start a terminal worker with `--no-skills --profile <profile>`. the
`--no-skills` flag disables normal skill discovery; without it, the selected profile is additive and unrelated skills
remain visible. match the terminal role to the profile: Explorer → `explore`, Planner → `plan`, Builder → `build`,
Reviewer → `review`. an active workflow may define a more specific profile, such as a Linear-bound variant. a profile
selects skills and may also carry MCP servers, such as a role's Linear identity; keep model choice and tool limits as
separate launch controls. every role writes one file (a brief, report, or review), so its tool list must include
`write`; a reviewer that re-runs checks also needs `bash`. `--tools <list>` is an allowlist and removes every MCP tool as well; a role that must keep an MCP
server uses `--exclude-tools <list>` instead.

always give pi a model with its full provider prefix, such as `openai-codex/<name>`. a bare model name can resolve
to another provider and fail with a misleading missing-api-key error. `pi --list-models` shows what is available.
omit `--model` to use pi's configured default.

pi agents cannot message another session. give every pi worker a report path in its brief and wait on the file, as
shown in "wait for report files"; do not rely on reading its pane.

```bash
NEW_PANE=$(herdr pane split 1-2 --direction right --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')

herdr pane run "$NEW_PANE" "pi --no-skills --profile review --model <model> --tools read,grep,find,ls,bash,write"

# agent_status can become idle before the TUI is ready to accept submitted input.
# Wait for a startup marker as well as idle before sending the task.
herdr pane wait-output "$NEW_PANE" --match "Pi can explain its own features" --timeout 15000
herdr agent wait "$NEW_PANE" --until idle --timeout 10000

herdr agent prompt "$NEW_PANE" "review the test coverage in src/api/ and report gaps" --wait --until working --timeout 20000
# `agent prompt --wait --until working` submits and confirms the turn started in one call. a `pane run` sent
# before the TUI is ready is silently dropped (the agent stays idle at revision 1), so prefer `agent prompt` for task text.
```

`pane run` already sends Enter. do not send an extra Enter during the normal flow; it can submit an empty prompt or open a menu after an error. if the `working` confirmation times out, inspect `pane get` and `pane read` immediately. the prompt may still be in the editor because startup raced, or pi may be showing an authentication/configuration error. only send Enter after confirming that the intended prompt is visibly waiting in the editor.

then detect completion with `herdr agent wait "$PANE" --timeout 1800000` as shown in "waiting for an agent to finish". after the agent responds, send every clarification or follow-up to the **same pane**. leave the interactive process open until likely follow-ups are complete.

## spawn another supported agent

A workflow or user may select another supported agent such as Codex. Start that agent as a persistent interactive process in the assigned pane,
wait for its ready state, and submit the task through Herdr so the pane stays available for follow-ups and its final
report remains visible. Never use headless or one-shot forms such as `claude -p` or `codex exec` for a role that the
workflow placed in Herdr.

The selected process must receive the same terminal-role isolation as Pi: one role, the exact skills required by the
brief, the matching identity-bearing profile when the workflow defines one, and the smallest tool set. Herdr owns
placement and process life; the active workflow owns the role profile and tool policy. Do not invent an unrestricted
fallback merely because another agent's CLI uses different flags.

## wait for report files

when workers write report files, arm one wait for all of them instead of one wait per pane. run it in the
background and act when it returns:

```bash
~/.agents/skills/agent-scripts/scripts/wait-reports --glob '<notes>/reports/*-report.md' --timeout 1500
```

it returns when a matching file is created or changed, and times out as a heartbeat. on the heartbeat, check each
worker's status once, then arm the wait again. never poll panes in a loop.

## wait for output

block until specific text appears in a pane. useful for waiting on servers, builds, and tests.

for `--source recent`, matching uses unwrapped recent terminal text, so pane width and soft wrapping do not break matches. `pane read --source recent` still shows the pane as rendered. if you want to inspect the same transcript that the waiter matches, use `pane read --source recent-unwrapped`.

```bash
herdr pane wait-output 1-3 --match "ready on port 3000" --timeout 30000
```

with regex:

```bash
herdr pane wait-output 1-3 --match "server.*ready" --regex --timeout 30000
```

if it times out, exit code is `1`.

## wait for an agent status

block until another agent reaches a specific status:

```bash
herdr agent wait 1-1 --until done --timeout 60000
```

`agent wait` is event-driven: it returns the moment the pane hits the target status. the timeout is a ceiling for how long to keep listening, not a delay — a matching status change comes back instantly. it also returns instantly if the pane is *already* at the target status.

use this when you want the same `done` / `idle` distinction the UI shows.

### waiting for an agent to finish

do not pin a single long wait on `--status done`. `done` is transient — it means "finished and not yet viewed", and it flips to `idle` once the pane is looked at — and a `blocked` agent (asking you a question) never reaches `done` at all. a lone `wait --status done --timeout 600000` can therefore sit for the full timeout while the agent finished or blocked long ago.

without `--until`, `agent wait` returns on `idle`, `done`, or `blocked`, so no chunked loop is needed; `~/.agents/skills/agent-scripts/scripts/wait-agent` wraps this and reports the final status as JSON.

```bash
herdr agent wait "$PANE" --timeout 1800000
```

interpret the settled status:

- `done` / `idle` → read the pane and continue the conversation
- `blocked` → the agent is asking for input: read the pane, answer with `agent prompt … --wait --until working`, and run `herdr agent wait "$PANE" --timeout 1800000` again

## send text or keys to a pane

send text without pressing Enter:

```bash
herdr pane send-text 1-1 "hello from pi"
```

press Enter or other keys:

```bash
herdr pane send-keys 1-1 Enter
```

`pane run` sends the text and then a real `Enter` key in one request:

```bash
herdr pane run 1-1 "echo hello"
```

## workspace management

create a new workspace:

```bash
herdr workspace create --cwd /path/to/project
```

without `--label`, the new workspace keeps the default cwd-based name.

create and name one in one step:

```bash
herdr workspace create --cwd /path/to/project --label "api server"
```

create one without focusing it:

```bash
herdr workspace create --no-focus
```

focus a workspace:

```bash
herdr workspace focus 2
```

rename:

```bash
herdr workspace rename 1 "api server"
```

close:

```bash
herdr workspace close 2
```

## close a pane

```bash
herdr pane close 1-3
```

## recipes

### run a server and wait until it is ready

```bash
NEW_PANE=$(herdr pane split 1-2 --direction down --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
herdr pane wait-output "$NEW_PANE" --match "ready" --timeout 30000
herdr pane read "$NEW_PANE" --source recent --lines 20
```

### run tests in a separate pane and inspect the result

```bash
NEW_PANE=$(herdr pane split 1-2 --direction down --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "cargo test"
herdr pane wait-output "$NEW_PANE" --match "test result" --timeout 60000
herdr pane read "$NEW_PANE" --source recent --lines 30
```

### check what another agent is working on

```bash
herdr pane list
herdr pane read 1-1 --source recent --lines 80
```

### watch another pane robustly

use this pattern when you need to coordinate with a sibling pane:

```bash
# inspect what is already there
herdr pane read 1-3 --source recent --lines 40

# wait only for the next output you expect
herdr pane wait-output 1-3 --match "ready" --timeout 30000

# if you need to inspect the same transcript the waiter matched,
# read the unwrapped recent text directly
herdr pane read 1-3 --source recent-unwrapped --lines 40
```

### spawn a new agent and give it a task

start pi interactively (never `pi -p`) so the agent stays alive for follow-ups:

```bash
NEW_PANE=$(herdr pane split 1-2 --direction down --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "pi --no-skills --profile review --model <model> --tools read,grep,find,ls,bash,write"
herdr pane wait-output "$NEW_PANE" --match "Pi can explain its own features" --timeout 15000
herdr agent wait "$NEW_PANE" --until idle --timeout 10000
herdr agent prompt "$NEW_PANE" "review the test coverage in src/api/" --wait --until working --timeout 20000
```

### follow up with the same agent

wait with `herdr agent wait "$PANE" --timeout 1800000` as shown in "waiting for an agent to finish", then keep the conversation in the same pane instead of spawning a new agent:

```bash
# (`herdr agent wait "$PANE" --timeout 1800000` has returned)
herdr pane read "$NEW_PANE" --source recent-unwrapped --lines 100
herdr agent prompt "$NEW_PANE" "also check the integration tests in tests/api/" --wait --until working --timeout 20000
# then run `herdr agent wait "$PANE" --timeout 1800000` again
```

### coordinate with another agent

run `herdr agent wait "$PANE" --timeout 1800000` as shown in "waiting for an agent to finish", then read the pane once it returns:

```bash
# `herdr agent wait "$PANE" --timeout 1800000` returned done (or idle/blocked)
herdr pane read 1-1 --source recent --lines 100
```

## traps

- keep each `herdr pane run` command to a few hundred characters. put the task in a brief file and send a one-line
  pointer; a 3.9 KB launch line made Claude miss its startup three times.
- `herdr agent prompt --wait --until working` times out when the target is already working, but the prompt still
  queues. do not resend it.
- when launching Claude in a git worktree, pass `--mcp-config` as an absolute path. a relative path silently resolves
  to nothing and the agent starts with no MCP servers.
- before typing into a pane, read its editor line; a person may be typing there. grey text in a finished Claude pane's
  input box may be Claude's own prompt suggestion. to tell, send one character: if the whole line becomes that
  character, it was a suggestion.
- when a Claude launch fails, read the new session's jsonl under `~/.claude/projects/<dir>/` instead of opening probe
  panes.

- a pi pane cannot take a new agent after `/quit`; herdr answers `agent_not_found`. open a fresh pane for the next
  agent.
- zsh does not split an unquoted `$var` into words. loop over an array (`for pane in "${panes[@]}"`) or pass ids as
  separate arguments; a space-separated string in one variable reaches herdr as a single bad id.

## notes

- `workspace list`, `workspace create`, `tab list`, `tab create`, `tab get`, `tab focus`, `tab rename`, `tab close`, `pane list`, `pane get`, `pane split`, `pane wait-output`, `agent prompt`, and `agent wait` print json on success.
- `pane read` prints text, not json.
- `pane read --format ansi` or `pane read --ansi` returns a rendered ANSI snapshot for TUI feedback loops.
- `pane read --source recent-unwrapped` is useful when you want to inspect the same unwrapped transcript that `pane wait-output --source recent` matches against.
- `pane send-text`, `pane send-keys`, and `pane run` print nothing on success.
- parse ids from `workspace create`, `tab create`, and `pane split` responses when you need new ids. `workspace create` returns `result.workspace`, `result.tab`, and `result.root_pane`. `tab create` returns `result.tab` and `result.root_pane`. for `pane split`, the new pane id is at `result.pane.pane_id`.
- a pane may disappear when its foreground process exits, especially after accidental one-shot `pi -p` usage. re-run `pane list` instead of reusing an old id after any exit or close.
- use `pane read` for current output that already exists. use `pane wait-output` for future output you expect next.
- `--no-focus` on split, tab create, and workspace create keeps your current terminal context focused.
- without `--label`, workspace create keeps cwd-based naming and tab create keeps numbered naming.
- `--label` on tab create and workspace create applies the custom name immediately.
- if you are running inside herdr, the `HERDR_ENV` environment variable is set to `1`.
