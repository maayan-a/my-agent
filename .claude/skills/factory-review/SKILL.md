---
name: factory-review
description: Final review of a built feature against its spec, using the reviewer subagent. Fifth step of the software factory.
disable-model-invocation: true
argument-hint: "[feature-name]"
---

# Factory review

The feature name: $ARGUMENTS

1. Follow the factory rules (`.claude/rules/factory-rules.md`).
2. The feature name is in the line above. If it is empty, ask the user for it and wait.
3. Delegate a FINAL-mode review to the `factory-reviewer` subagent with the feature name.
4. Save its report to `docs/factory/<feature-name>/review.md`.
5. If the verdict is CHANGES NEEDED: add fix tasks to `plan.md` (as unchecked items in the Progress list and as task sections), and tell the user to run `/factory-build <feature-name>` again.
6. If the verdict is APPROVE: tell the user the next step is `/factory-ship <feature-name>`.
