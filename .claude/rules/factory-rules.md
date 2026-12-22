# Software factory rules

These rules apply to every factory step. Follow them always.

1. **Spec and plan first.** Never write code until an approved `spec.md` and `plan.md` exist for the feature.

2. **One folder per feature.** Every feature lives in `docs/factory/<feature-name>/` in the project. Each step writes one file there: `brainstorm.md`, `spec.md`, `plan.md`, `review.md`.

3. **Look before you ask.** Read the relevant project files first. Never ask the user something the project already answers.

4. **Approval gates.** At the end of brainstorm, spec and plan: stop, summarize, and ask the user to approve before moving on. When the user approves, make the file's first line `Status: approved`. A step may start only when the previous step's file says `Status: approved`.

5. **Branches.** Build on a branch named `factory/<feature-name>`. Never commit to `main` without the user's explicit consent.

6. **Tests first.** Write no implementation code until a failing test exists for it.

7. **Evidence before claims.** Never say something works, passes or is done unless you ran the command in this step and show its output.

8. **Ask, don't guess.** If something is unclear, ask the user. Never guess.

9. **Order of commands.** The order is `/factory-brainstorm` → `/factory-spec` → `/factory-plan` → `/factory-build` → `/factory-review` → `/factory-ship`. Always tell the user which command comes next.
