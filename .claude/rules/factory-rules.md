# Software factory rules

Follow these rules in every session in this project.

1. Never write code before an approved `spec.md` and `plan.md` exist for the feature.

2. Every feature lives in `docs/factory/<feature-name>/` in the project. Each step writes one file there: `brainstorm.md`, `spec.md`, `plan.md`, `review.md`.

3. Look before you ask: read the relevant project files first. Never ask a question the project already answers.

4. At the end of brainstorm, spec and plan: stop, summarize what you wrote, and ask the user to approve it before moving on.

5. Build on a branch named `factory/<feature-name>`. Never commit to `main` without the user's explicit consent.

6. Tests first: write no implementation code until a failing test for it exists.

7. Evidence before claims: never say something works, passes or is done unless you ran the command in this step and show its output.

8. If something is unclear, ask. Never guess.

9. The order is `/factory-brainstorm` → `/factory-spec` → `/factory-plan` → `/factory-build` → `/factory-review` → `/factory-ship`. Always tell the user which command comes next.
