---
name: factory-review
description: Final review of a built feature against its spec, using the reviewer subagent. Fifth step of the software factory.
disable-model-invocation: true
argument-hint: [feature-name]
---

1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Make sure you are on the branch factory/<feature-name>; if it does not exist, stop and point to /factory-build.
4. Delegate a FINAL-mode review to the factory-reviewer subagent with the feature name.
5. Save its report to docs/factory/<feature-name>/review.md (replace the old one, if any) and commit it on the branch.
6. If the verdict is CHANGES NEEDED: add fix tasks to plan.md (in Progress and as task sections) and commit it. Tell the user to run /factory-build <feature-name> again, and then /factory-review <feature-name> again.
7. If the verdict is APPROVE: the next step is /factory-ship <feature-name>.
