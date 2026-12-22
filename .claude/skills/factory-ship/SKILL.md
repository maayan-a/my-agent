---
name: factory-ship
description: Final checks and delivery of a reviewed feature. Last step of the software factory.
disable-model-invocation: true
argument-hint: "[feature-name]"
---

# Factory ship

The feature name: $ARGUMENTS

1. Follow the factory rules (`.claude/rules/factory-rules.md`).
2. The feature name is in the line above. If it is empty, ask the user for it and wait.
3. Run these checks, in order:
   - Every task in the Progress list of `docs/factory/<feature-name>/plan.md` is `[x]`.
   - `docs/factory/<feature-name>/review.md` says APPROVE.
   - The full test suite passes. Run it and show the output.

   If any check fails, stop and say which one.
4. If the feature changes how the project is used, update the README and commit it on the `factory/<feature-name>` branch.
5. Write a short summary: what was built, how to use it, and how it was tested.
6. Give the user exactly these options and wait for a choice:
   1. Merge factory/<feature-name> into main locally (then run the tests again on main)
   2. Push the branch and open a pull request
   3. Keep the branch as it is for now
7. Do only what the user chose. Never merge or push without that choice.
