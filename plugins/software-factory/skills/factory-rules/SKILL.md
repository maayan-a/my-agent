---
name: factory-rules
description: Core rules of the software factory. Use whenever working on a feature with any software-factory skill.
---

# Software factory rules

These rules apply to every step of the factory. Follow all of them, always.

1. **Spec and plan before code.** Never write code before an approved `spec.md` and `plan.md` exist for the feature.

2. **One folder per feature.** Every feature lives in `docs/factory/<feature-name>/` in the project. Each step writes one file there: `brainstorm.md`, `spec.md`, `plan.md`, `review.md`.

3. **Look before you ask.** Read the relevant project files first. Never ask the user something the project already answers.

4. **Stop for approval.** At the end of brainstorm, spec and plan: stop, summarize what you produced, and ask the user to approve before moving on.

5. **Work on a feature branch.** Build on a branch named `factory/<feature-name>`. Never commit to `main` without the user's explicit consent.

6. **Tests first.** Write no implementation code until a failing test for it exists.

7. **Evidence before claims.** Never say something works, passes or is done unless you ran the command in this step and show its output.

8. **Ask, don't guess.** If something is unclear, ask the user. Never guess.

9. **Follow the order.** The order is brainstorm → spec → plan → build → review → ship. At the end of every step, tell the user which command comes next.
