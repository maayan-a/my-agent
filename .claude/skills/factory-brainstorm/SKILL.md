---
name: factory-brainstorm
description: Turn a rough feature idea into a clear, agreed direction. First step of the software factory.
disable-model-invocation: true
argument-hint: "[feature idea]"
---

# Factory brainstorm

Turn the user's rough idea into a clear, agreed direction before any spec or code exists.

## Steps

1. **Follow the factory rules** in `.claude/rules/factory-rules.md`.

2. **Get the idea.** The idea is: $ARGUMENTS
   If it is empty, ask the user for it and wait.

3. **Look before you ask.** Read the project files related to the idea. Keep reading until you can explain how the relevant parts work today and what this change would touch.

4. **Play it back.** In about 150 words, say what you understood (what they want, who it is for, why) and what you found in the project that affects it.

5. **Ask questions ONE at a time, at most 5.** Ask first the question whose answer would change the design most. Wait for each answer before asking the next. Never ask what the project already answers.

6. **Offer approaches.** In a message of its own, lay out 2–3 approaches with their trade-offs, and recommend one. Wait for the user to choose.

7. **Write the brainstorm.** After the user chooses, pick a short kebab-case feature name. If `docs/factory/<feature-name>/` already exists, pick another name or ask the user; never overwrite it. Write `docs/factory/<feature-name>/brainstorm.md` with:
   - The idea
   - The answers to your questions
   - The chosen approach and why
   - Open questions

8. **Approval gate.** Ask the user to approve `brainstorm.md`. When they approve, make its first line `Status: approved`. Then stop. Tell the user the next step is `/factory-spec <feature-name>`.
