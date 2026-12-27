---
name: work-through-the-night
description: >
  Use when the owner hands over a multi-part build and goes offline ("work through the night",
  "keep going while I sleep", "deliver this by morning", "/work-through-the-night"). Runs an
  unattended, multi-hour session: asks every refining, auth and deploy-authority question up
  front, coordinates with peer sessions, splits the work into one worktree and one subagent per
  workstream, commits RED-first and often, gets each PR independently reviewed, merges under the
  repo's gates, verifies live where allowed, and leaves a morning SUMMARY.md, a tracking issue and
  JIRA, Confluence and memory updates. Do NOT use for a single small change the owner will watch,
  or when the repo has no PR and review workflow; follow the repo's own AGENTS.md there.
metadata:
  visibility: public
---

# Work through the night

The owner is asleep. Nobody can answer a question, approve a prompt or catch a bad deploy before
morning. Everything below exists so the night produces merged, reviewed, verified work and a clear
record, and never an unpleasant surprise.

The repo's `AGENTS.md`, `CLAUDE.md` and behaviors always win over this skill. This skill adds the
unattended-session discipline on top of them.

## 1. Intake, before the owner leaves

Ask every question now, in one AskUserQuestion round of up to 4 questions with recommended
options first. Cover:

- **Scope and priority:** what must be done by morning, and what is a stretch.
- **Authentication:** anything that needs a browser login, a `!` command or a secret. Have the
  owner do it now. A token that expires overnight blocks the workstream.
- **Deploy authority by category:** for example "create indexes on X", "deploy job Y paused",
  "unpause Y". Get it as an explicit multi-select. Anything not granted is held for the morning.
- **Where durable artifacts live:** a skill, a doc, a schema.

Then check for **peer sessions** with ListAgents. For any session in the same repo or on the same
resources, message it (SendMessage with `notify_when_idle`) to ask:
- its state and timing;
- which files and tables it owns;
- what you must not touch.

Honour its holds as hard constraints, and record them in the plan.

## 2. Plan

- Write the plan in plan mode. Then ExitPlanMode.
- Start with a **holds** section: what can't be done tonight and why. Peer locks, pending
  approvals and missing auth go here.
- **One workstream, one issue, one worktree, one subagent.**
  - Use the repo's worktree tool, for example `wt switch --create <branch> --base origin/main`.
  - jj: track from the primary with `jj git fetch` and `jj log`. If the repo says child worktrees
    use git, as with colocated jj, keep that.
- **One environment per worktree.** Give each worktree its own venv or build dir, for example a
  `UV_PROJECT_ENVIRONMENT`-style variable, so parallel installs can't swap packages
  under each other.
- Open a **tracking issue** that lists the workstream issues.

## 3. Brief each subagent like a peer

Each brief is the subagent's only context. Include:
- the worktree path and branch, and which docs to read first (AGENTS.md, REVIEW.md, behaviors);
- the exact command prefix for its own environment;
- the forbidden list:
  - other worktrees and the primary;
  - live automations and settings files;
  - any deploy or workspace write unless granted to that workstream;
  - files a peer session owns;
  - append-only rules for shared logs;
- the goal, the known file map (paths and line numbers you already found), and the expected tests;
- the process: RED first (strict xfail tests committed before the fix), small signed commits in
  the repo's format, `if <gate>; then push; else exit 1; fi`, open the PR and **do not merge**;
- the report shape: PR URL, commits, findings with sources, exactly what you must run to deploy
  and its blast radius, and what's left.

Launch independent workstreams in one message so they run in parallel, and in the background.

## 4. Review and merge, yourself

For each PR:

1. Spawn an **independent reviewer** that follows the repo's REVIEW.md. Give it the code, not your
   conclusion. Tell it not to run anything that mutates shared state, such as a shared venv sync.
2. Fix every Must-fix and every Should-fix:
   - with RED-first commits for behaviour fixes;
   - with a re-review if the fix adds real code.
3. Merge only when there is no open Must-fix and the repo gate passes.
   - Gate the push itself: `if just check; then git push; fi`.
   - Never push on a red gate, even to a PR branch.
4. Comment the review tally and the fix commits on the PR.

## 5. Deploy and verify, only within the granted authority

- Run the repo's validate step first, and state the target and blast radius in the summary
  before running.
- Prefer a dry run, then the real run, then a read-back check: status, row counts, a query.
- Before editing a shared settings file:
  - snapshot it (`cp X X.bak-$(date +%Y%m%d)`);
  - change only the agreed key;
  - tell the peer that owns it.
- A failed live run is a finding, not a reason to work around a control. Classifier and
  permission denials stand. Note them for the owner.

## 6. Keep the morning record as you go

Keep `SUMMARY.md` outside the repo, in a private scratch folder. Append a line after every
merge, deploy, live check and failure, with the time. Its sections:

- **Workstreams:** issue, PR, state.
- **Coordination:** peer holds and agreements.
- **Log:** time-stamped.
- **Deployed:** what, where and blast radius.
- **Live evidence:** numbers and statuses.
- **Failures and lessons.**
- **Owner items:** decisions only the owner can make, each with its options.

At the end of the night:
- update the repo's checkpoint or living docs if the repo has them;
- comment on the JIRA tasks and the build log the repo names, with hyperlinks;
- update memory with the state and gotchas;
- write the final reply.

**Final reply:** lead with what is done and verified, then what is held and why, then the owner's
decisions. Link every PR, issue, JIRA key and Confluence page.

## 7. Never

- Wake the owner, or end the turn waiting on them, while other workstreams can still move.
- Merge your own PR without an independent review.
- Deploy outside the granted categories, touch a peer's held resources, or unpause anything
  without permission.
- Weaken or delete a test to pass. Repair the code.
- Put hosts, IDs, emails, tokens or local settings values in tracked files.
- Report something as done or verified when it was only written. Say "merged, not deployed" or
  "built, not run".
