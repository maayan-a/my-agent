---
name: factory-spec
description: Write a feature specification from the brainstorm. Second step of the software factory.
disable-model-invocation: true
argument-hint: [feature-name]
---

# Factory step 2: Spec

1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Read docs/factory/<feature-name>/brainstorm.md. If it does not exist or its first line is not "Status: approved", tell the user to finish /factory-brainstorm first, and stop.
4. Write docs/factory/<feature-name>/spec.md with these sections:
   - **Goal** (1–2 sentences)
   - **Users**
   - **User stories** ("As a… I want… so that…")
   - **Acceptance criteria** (numbered, each one testable as yes or no)
   - **Global constraints** (project-wide requirements such as language, versions, naming)
   - **Out of scope**
   - **Open questions**
5. Show the acceptance criteria to the user and ask for approval or changes. Update the spec until the user approves it, then make its first line "Status: approved".
6. Stop. The next step is /factory-plan <feature-name>.
