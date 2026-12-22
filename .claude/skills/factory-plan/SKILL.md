---
name: factory-plan
description: Break an approved spec into small, ordered, testable tasks. Third step of the software factory.
disable-model-invocation: true
argument-hint: [feature-name]
---

# Factory plan

1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Read `docs/factory/<feature-name>/spec.md`. If it is missing or its first line is not `Status: approved`, stop and tell the user to finish `/factory-spec <feature-name>` first.
4. Look at the existing project: structure, language, test framework, and how tests are run.
5. Write `docs/factory/<feature-name>/plan.md` with:
   - **Header:** Goal (one sentence), Spec (path to spec.md), Tech stack, Test command (the exact command; if the project has no tests yet, Task 1 sets up a test framework), Global constraints (copied from the spec).
   - **Progress:** a checklist `- [ ] Task N: <title>` with one line per task.
   - **One section per task**, `### Task N: <title>`, with:
     - **Covers:** which acceptance criteria it implements
     - **Files:** create / modify / test, with exact paths
     - **Interfaces:** Consumes (what it uses from earlier tasks, exact names) and Produces (what later tasks rely on, exact names and signatures)
     - **Steps:** 1) write the failing test (its name and what it asserts), 2) run it, expect FAIL, 3) implement (signature and approach only, not the full code), 4) run it, expect PASS, 5) commit.
6. Each task is one test cycle with its own testable result. Fold setup and config into the task that needs them.
7. Self-review before showing the plan, and fix what you find:
   - Every acceptance criterion is covered by at least one task.
   - Names and signatures are the same everywhere they appear.
   - No vague lines such as "TBD", "handle edge cases" or "add validation".
   - The plan is shorter than the code it describes.
8. Ask the user to approve the plan. When they approve, make its first line `Status: approved`. Then stop. Tell the user the next step is `/factory-build <feature-name>`.
