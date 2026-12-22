---
name: factory-build
description: Execute an approved plan task by task with a fresh implementer and a task review for each. Fourth step of the software factory.
disable-model-invocation: true
argument-hint: "[feature-name]"
---

# Factory build

The feature name: $ARGUMENTS

1. Follow the factory rules (`.claude/rules/factory-rules.md`).
2. The feature name is in the line above. If it is empty, ask the user for it and wait.
3. Read `docs/factory/<feature-name>/plan.md`. If it is missing, stop and tell the user to run `/factory-plan <feature-name>` first.
4. If you are not on the branch `factory/<feature-name>`, create it with `git checkout -b factory/<feature-name>`. Never build on `main`.
5. For each unchecked task in the Progress list, in order:
   a. Save the current commit (`git rev-parse HEAD`) as BASE.
   b. Delegate the task to the `factory-implementer` subagent with the feature name and task number.
   c. Read its status. NEEDS_CONTEXT: answer from the spec and plan and send it again; if they don't answer it, ask the user. BLOCKED: stop and show the user the problem.
   d. Delegate a TASK-mode review to the `factory-reviewer` subagent with the feature name, task number and BASE.
   e. CHANGES NEEDED: send the findings to the implementer to fix, then review again. After 2 fix rounds, stop and ask the user.
   f. APPROVE: mark the task `[x]` in Progress and commit `plan.md`.
6. Do not pause between tasks or ask "should I continue?". Stop only for: BLOCKED, the fix-round limit, or an action that is destructive or leaves this computer (such as a push).
7. When all tasks are done, report: tasks completed, commits made, and any concerns. Tell the user the next step is `/factory-review <feature-name>`.
