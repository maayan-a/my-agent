---
name: factory-build
description: Execute an approved plan task by task with a fresh implementer and a task review for each. Fourth step of the software factory.
disable-model-invocation: true
argument-hint: [feature-name]
---

# Factory build

You are the factory manager for this step. You do not write code yourself: for each task you send the implementer, then the reviewer, and mark the task done only when the reviewer approves.

1. Follow the factory rules (`.claude/rules/factory-rules.md`).
2. The feature name is in `$ARGUMENTS`. If it is empty, ask the user for it and wait.
3. Read `docs/factory/<feature-name>/plan.md`. If it is missing or its first line is not `Status: approved`, stop and point the user to `/factory-plan`.
4. Run `git status --porcelain`. If anything outside `docs/factory/<feature-name>/` is changed or untracked, stop and ask the user what to do with it.
5. Get onto the branch `factory/<feature-name>`: if it exists, switch to it (`git switch factory/<feature-name>`); if not, create it (`git switch -c factory/<feature-name>`). Never build on `main`.
6. If `docs/factory/<feature-name>/` has uncommitted changes, commit that folder (and only it) with the message `docs(<feature-name>): factory documents`.
7. For each unchecked task in the Progress list, in order:
   a. Save the current commit (`git rev-parse HEAD`) as BASE.
   b. Delegate the task to the `factory-implementer` subagent with the feature name and task number.
   c. Read its status. `NEEDS_CONTEXT`: answer from the spec and plan and send it again; if they don't answer it, ask the user. `BLOCKED`: stop and show the user the problem.
   d. Delegate a TASK-mode review to the `factory-reviewer` subagent with the feature name, task number, BASE and the implementer's red evidence.
   e. `CHANGES NEEDED`: send the findings back to the same implementer (SendMessage to its ID, so it keeps its context) to fix, then review again. After 2 fix rounds, stop and ask the user.
   f. `APPROVE`: mark the task `[x]` in Progress and commit `plan.md`.
8. Do not pause between tasks or ask "should I continue?". Stop only for: `BLOCKED`, the fix-round limit, or an action that is destructive or leaves this computer (such as a push).
9. When all tasks are done, report: tasks completed, commits made, and any concerns. The next step is `/factory-review <feature-name>`.
