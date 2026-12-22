---
name: factory-brainstorm
description: Turn a rough feature idea into a clear, agreed direction. First step of the software factory.
disable-model-invocation: true
argument-hint: "[feature idea]"
---

# Factory brainstorm

The feature idea: $ARGUMENTS

1. Follow the factory rules (`.claude/rules/factory-rules.md`).
2. The idea is in the line above. If it is empty, ask the user for it and wait.
3. Look before you ask: read the project files related to the idea, until you can explain how the relevant parts work today and what this change would touch.
4. Play it back: in about 150 words, say what you understood (what they want, who it is for, why) and what you found in the project that affects it.
5. Ask questions ONE at a time, at most 5. Ask first the question whose answer would change the design most. Never ask what the project already answers.
6. In a message of its own, lay out 2–3 approaches with their trade-offs, and recommend one.
7. After the user chooses, pick a short kebab-case feature name and write `docs/factory/<feature-name>/brainstorm.md` with:
   - the idea
   - the answers
   - the chosen approach and why
   - open questions
8. Stop. Tell the user the next step is `/factory-spec <feature-name>`.
