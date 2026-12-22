---
name: factory-ship
description: Final checks and delivery of a reviewed feature. Last step of the software factory.
disable-model-invocation: true
argument-hint: [feature-name]
---

# Factory ship

1. Follow the factory rules (`.claude/rules/factory-rules.md`).

2. The feature name is in `$ARGUMENTS`. If it is empty, ask the user for it and wait.

3. Run the final checks:
   - Every task in the Progress section of `docs/factory/<feature-name>/plan.md` is marked `[x]`.
   - `docs/factory/<feature-name>/review.md` says `APPROVE`.
   - Run the full test suite and show its output.

   If any check fails, stop and say which one.

4. If the feature changes how the project is used, update the README and commit it.

5. Write a short summary for the user:
   - what was built,
   - how to use it,
   - how it was tested.

6. Give the user exactly these options and wait for a choice:
   1. Merge `factory/<feature-name>` into `main` locally (then run the tests again on `main`)
   2. Push the branch and open a pull request
   3. Keep the branch as it is for now

7. Do only what the user chose. Never merge or push without that choice.
