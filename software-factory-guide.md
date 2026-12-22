# Build Your Own Software Factory with Claude Code

> **Based on [obra/superpowers](https://github.com/obra/superpowers)** by Jesse Vincent (MIT License, version 7.1.0, December 2026), the most widely recommended Claude Code workflow plugin in the developer community. This guide rebuilds its core workflow in a simplified form you can build by hand, step by step. Unlike Superpowers, the factory here is **not a plugin**: it is built directly inside your project, in the project's own `.claude/` folder, following the official Claude Code docs for [skills](https://code.claude.com/docs/en/skills.md), [subagents](https://code.claude.com/docs/en/sub-agents.md), [hooks](https://code.claude.com/docs/en/hooks.md) and [memory and rules](https://code.claude.com/docs/en/memory.md). See [Credits](#credits-what-comes-from-superpowers) at the end for exactly what comes from where.

## Part A: Before You Start

### What is a Software Factory?

A software factory is a fixed process that every idea goes through before it becomes code:

**Idea → Brainstorm → Spec → Plan → Build (test first, review every task) → Final review → Ship**

Without a process, an AI assistant jumps straight to code and guesses what you meant. With one, each step produces a written document that you read, correct and approve before the next step starts. You stay in control, and the AI works from clear instructions.

You will build this process directly inside your project, in its `.claude/` folder: skills, subagents, rules, hooks and permission rules. There is no separate factory repo, nothing to install and nothing to copy. You commit the folder with the project, and everyone who clones the project gets the factory.

### The building blocks

| Block | What it is | Who triggers it |
|---|---|---|
| **Skill** | A Markdown file (`.claude/skills/<name>/SKILL.md`) with instructions for Claude | You (with `/<name>`) or Claude |
| **Subagent** | A separate AI worker with its own clean context and a limited set of tools (`.claude/agents/<name>.md`) | A skill, or Claude |
| **Rule** | A Markdown file in `.claude/rules/` that Claude Code loads at the start of every session, like `CLAUDE.md` | Always on |
| **Hook** | A command that Claude Code runs automatically when something happens (registered in `.claude/settings.json`, its script in `.claude/hooks/`) | Claude Code itself |
| **Permission rule** | An allow / ask / deny line in `.claude/settings.json` that decides whether a command runs, asks first, or never runs | Claude Code itself |

Skills, subagents and rules are text that guides Claude. Hooks and permission rules are the **harness**: Claude Code enforces them, whatever Claude decides.

### What you will build

Everything lives inside your project folder (called `my-project` here). Only the `.claude/` folder is new; the rest of the project stays as it is:

```
my-project/                              ← your project (its own git repo)
├── software-factory-guide.md            ← this guide (optional: delete it when you finish)
├── ...                                  ← your project's own files
└── .claude/
    ├── rules/
    │   └── factory-rules.md             ← loaded in every session
    ├── skills/
    │   ├── orchestrate-sessions/SKILL.md ← Step 0: session manager
    │   ├── factory-brainstorm/SKILL.md
    │   ├── factory-spec/SKILL.md
    │   ├── factory-plan/SKILL.md
    │   ├── factory-build/SKILL.md
    │   ├── factory-review/SKILL.md
    │   └── factory-ship/SKILL.md
    ├── agents/
    │   ├── factory-implementer.md
    │   └── factory-reviewer.md
    ├── hooks/
    │   ├── session-start.sh             ← what the SessionStart hook prints
    │   ├── guard-main.sh                ← asks before a commit on main
    │   └── reviewer-readonly.sh         ← keeps the reviewer read-only
    └── settings.json                    ← registers the hooks; permission rules
```

Every name starts with `factory-`. Project skills are called by their bare name (`/factory-plan`, not `/software-factory:plan`), so a unique prefix avoids clashes with built-in commands and with your personal skills. A personal skill with the same name wins over a project skill.

When you use the factory, it writes its documents to `docs/factory/<feature-name>/` in the project:

| Command | Writes | Purpose |
|---|---|---|
| `/factory-brainstorm` | `brainstorm.md` | Understand the idea |
| `/factory-spec` | `spec.md` | Define what "done" means |
| `/factory-plan` | `plan.md` | Break the work into small tasks |
| `/factory-build` | code + tests + commits | Build each task test-first, review each task |
| `/factory-review` | `review.md` | Final review of the whole feature against the spec |
| `/factory-ship` | merge, PR or keep | Deliver |

### Prerequisites

Run these commands in a terminal and make sure each one works:

```bash
claude --version      # Claude Code is installed
git --version         # Git is installed
```

You also need VS Code with the Claude Code extension.

### How to use this guide

You work with **two Claude Code sessions, both in your project folder**:

- **The Builder:** you paste the prompts from this guide here.
- **The Tester:** a second session in the same folder. You try out what you just built here.

Both see the same `.claude/` folder, so whatever the Builder creates, the Tester can use right away. The session manager from Step 0 can open both for you as VS Code tabs, or you can open them yourself in two terminals.

Since both sessions share one working folder, use them one at a time: build, then test, then go back to the Builder. When a test run creates a `factory/<feature-name>` branch, switch back to your main branch (`git checkout main`) before the next Builder step.

Every step has the same five parts: **Why**, **Prompt**, **You should see**, **Check it**, **Think about it**.

You do not commit by hand. Every prompt from Step 1 on starts with a line that commits everything finished in the step before (`git add -A`, message "Step N: <what was built>"). The factory rules forbid committing to main without your explicit consent; that line is that consent. The last step (Step 12) is committed in C3. From Step 12 on, a commit on main shows a permission prompt: approve it, since that prompt is the harness asking for the same consent.

---

## Part B: Build the Factory

### Step 0: Workspace and a session manager

**Why:** You will juggle several Claude Code sessions: one that builds, one that tests, and later more. A small "manager" skill lets one session open new Claude Code tabs in VS Code, hand each one its task, and tell you which tab needs you next. It is also your first skill, so you will see how simple a skill can be.

**Setup:** open your project folder in VS Code. It must be a git repo; if it isn't yet, initialize one:
```bash
cd my-project
git status || git init
code .
```
Save this guide in that folder as `software-factory-guide.md`, then open Claude Code in VS Code, inside the folder.

**Prompt:**
```text
Create a skill at .claude/skills/orchestrate-sessions/SKILL.md in this folder with the content below. Change nothing else. If you don't have the ListAgents and SendMessage tools, tell me and stop.

---
name: orchestrate-sessions
description: Act as a manager session that opens a new Claude Code tab in VS Code per task, sends it instructions, collects reports, and tells the user which tab to go to next. Use when asked to "open a session for each task" or "manage the sessions from here".
---

- Ask the user before opening or switching tabs the first time.
- Open a tab: `open "vscode://anthropic.claude-code/open"`. Then use ListAgents to find the new idle tab and SendMessage to give it its task.
- Tell each worker to: rename itself to "<N>: <task>" (renameSession), start its first reply to the user with "Task <N>/<total>: <task>" (total = the number of the last task, e.g. "Task 9/11: review skill"), follow the project's CLAUDE.md, and send the manager a short SendMessage when it's waiting, blocked, or done.
- Forward each report to the user in one line. Mention only the next thing to do and the tab it's in.
- Switch tabs only when the user asks: `open "vscode://anthropic.claude-code/open?session=<uuid>"`. To find the uuid, grep `"customTitle":"<tab name>"` in ~/.claude/projects/<project-dir>/*.jsonl. The uuid is the file name.
- Before reporting a task as done, check that its output exists.
```

**You should see:** the file `.claude/skills/orchestrate-sessions/SKILL.md` in your project.

**Check it:** open a new Claude Code session in your project and type `/orchestrate-sessions`. It should appear in the list. Then ask it: *"Open a session for Step 1 of software-factory-guide.md."*

**Think about it:** This skill lives in the project's `.claude/skills/`, not in your personal `~/.claude/skills/`. What is the difference? (Hint: who else gets it when the project is shared?)

---

### Step 1: The factory skeleton

**Why:** The factory is just folders inside the project's `.claude/`: Claude Code finds skills, subagents, rules and hooks there by their place in the folder. There is no ID card and nothing to install.

**Setup (Builder):** use the Claude Code session that is open in your project.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 0: session manager skill". This line is my explicit consent to commit to main. Then:

We are building a "software factory" inside this project: Claude Code project configuration (skills, subagents, rules, hooks and permission rules) in this project's .claude/ folder. It is NOT a plugin and NOT a separate repo.

Create empty folders .claude/rules, .claude/skills (it may already exist) and .claude/agents, with a .gitkeep file in each empty one.

Rules: Do not create plugin files (.claude-plugin/, plugin.json, marketplace.json). Do not touch any file outside .claude/. Do not touch .claude/skills/orchestrate-sessions/.

When done, show me the .claude tree and explain in one sentence what each folder is for.
```

**You should see:** the `.claude/` tree from Part A, without the rules, skills, agents and settings content yet.

**Set up the Tester:** open a second Claude Code session in the same project folder (or ask the session manager to open one). The first time, Claude Code may ask whether you trust the folder: say yes, otherwise the project settings (and the hook) do not apply. Claude Code picks up new and changed skills, subagents and settings while the session runs. If a new skill doesn't show up, type `/reload-skills`.

**Think about it:** A plugin is installed once and shared by many projects; a `.claude/` folder is committed into one project. What does each choice make easier, and what does it make harder? (Hint: think about a teammate who just clones the repo, versus wanting the same factory in ten projects.)

---

### Step 2: Factory rules, the constitution

**Why:** Every factory needs rules that apply to every step. In a project, Claude Code loads every file in `.claude/rules/` at the start of each session, just like `CLAUDE.md`. So the rules are always on, and Claude doesn't have to decide to read them. They go in their own file, not in `CLAUDE.md`, so the factory rules stay separate from the project's own instructions and are easy to find and change.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 1: factory skeleton". This line is my explicit consent to commit to main. Then:

Create .claude/rules/factory-rules.md.

No frontmatter (a rule without a "paths" field loads in every session).

Title: "# Software factory rules". Body (under 45 lines), written as direct instructions to Claude:
1. Never write code before an approved spec.md and plan.md exist.
2. Every feature lives in docs/factory/<feature-name>/ in the project. Each step writes one file there: brainstorm.md, spec.md, plan.md, review.md.
3. Look before you ask: read the relevant project files first. Never ask what the project already answers.
4. At the end of brainstorm, spec and plan: stop, summarize, and ask the user to approve before moving on. When the user approves, make the file's first line "Status: approved". A step may start only when the file of the step before says "Status: approved".
5. Build on a branch named factory/<feature-name>. Never commit to main without the user's explicit consent.
6. Tests first: no implementation code without a failing test first.
7. Evidence before claims: never say something works, passes or is done unless you ran the command in this step and show its output.
8. If something is unclear, ask. Never guess.
9. The order is /factory-brainstorm → /factory-spec → /factory-plan → /factory-build → /factory-review → /factory-ship. Always tell the user which command comes next.

Then delete .claude/rules/.gitkeep, and explain to me the difference between a rule (always loaded) and a skill (loaded only when needed), and why that makes rules the right place for these nine lines.
```

**Check it (Tester):** exit and start the Tester again (rules are read at session start). Ask: *"What are the software factory rules?"* Claude should answer from `factory-rules.md` without opening any file. Type `/memory` to see it in the list of loaded files.

**Think about it:** Rule 7 comes from Superpowers' "evidence before claims". Why do AI assistants need this rule more than people do?

---

### Step 3: Brainstorm skill

**Why:** Most bad code comes from a misunderstood idea. This step makes Claude read the project, ask the questions that matter, and agree on a direction before anything else.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 2: factory rules". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-brainstorm/SKILL.md.

Frontmatter:
- name: factory-brainstorm
- description: Turn a rough feature idea into a clear, agreed direction. First step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature idea]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The idea is in $ARGUMENTS. If it is empty, ask the user for it.
3. Look before you ask: read the project files related to the idea, until you can explain how the relevant parts work today and what this change would touch.
4. Play it back: in about 150 words, say what you understood (what they want, who it is for, why) and what you found in the project that affects it.
5. Ask questions ONE at a time, at most 5. Ask first the question whose answer would change the design most. Never ask what the project already answers.
6. In a message of its own, lay out 2–3 approaches with their trade-offs, and recommend one.
7. After the user chooses, pick a short kebab-case feature name. If docs/factory/<feature-name>/ already exists, pick another name or ask the user; never overwrite it. Write docs/factory/<feature-name>/brainstorm.md with: the idea, the answers, the chosen approach and why, and open questions.
8. Ask the user to approve brainstorm.md. When they approve, make its first line "Status: approved". Then stop. Tell the user the next step is /factory-spec <feature-name>.

Keep the file under 60 lines.
```

**Check it (Tester):** type `/factory-brainstorm a CLI that converts Celsius to Fahrenheit`. Answer the questions and look at the file it creates.

**Think about it:** Why `disable-model-invocation: true`? (Hint: who decides when a new feature starts?) And why ask the most important question first?

---

### Step 4: Spec skill

**Why:** The spec defines what "done" means. The acceptance criteria you write here are what the reviewer checks at the end.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 3: brainstorm skill". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-spec/SKILL.md.

Frontmatter:
- name: factory-spec
- description: Write a feature specification from the brainstorm. Second step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Read docs/factory/<feature-name>/brainstorm.md. If it does not exist or its first line is not "Status: approved", tell the user to finish /factory-brainstorm first, and stop.
4. Write docs/factory/<feature-name>/spec.md with these sections: Goal (1–2 sentences), Users, User stories ("As a… I want… so that…"), Acceptance criteria (numbered, each one testable as yes or no), Global constraints (project-wide requirements such as language, versions, naming), Out of scope, Open questions.
5. Show the acceptance criteria to the user and ask for approval or changes. Update the spec until the user approves it, then make its first line "Status: approved".
6. Stop. The next step is /factory-plan <feature-name>.
```

**Check it (Tester):** run `/factory-spec <feature-name>` with the name from Step 3.

**Think about it:** What makes an acceptance criterion "testable"? Compare "the app is fast" with "the conversion returns in under 100 ms".

---

### Step 5: Plan skill

**Why:** The implementer sees only its own task. The plan must carry every decision it cannot make alone: which files, which names, which test proves the task works.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 4: spec skill". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-plan/SKILL.md.

Frontmatter:
- name: factory-plan
- description: Break an approved spec into small, ordered, testable tasks. Third step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Read docs/factory/<feature-name>/spec.md. If it is missing or its first line is not "Status: approved", stop and point to /factory-spec.
4. Look at the existing project: structure, language, test framework, and how tests are run.
5. Write docs/factory/<feature-name>/plan.md with:
   - Header: Goal (one sentence), Spec (path to spec.md), Tech stack, Test command (the exact command; if the project has no tests yet, Task 1 sets up a test framework), Global constraints (copied from the spec).
   - Progress: a checklist "- [ ] Task N: <title>" with one line per task.
   - One section per task, "### Task N: <title>", with:
     - Covers: which acceptance criteria it implements
     - Files: create / modify / test, with exact paths
     - Interfaces: Consumes (what it uses from earlier tasks, exact names) and Produces (what later tasks rely on, exact names and signatures)
     - Steps: 1) write the failing test (its name and what it asserts), 2) run it, expect FAIL, 3) implement (signature and approach only, not the full code), 4) run it, expect PASS, 5) commit.
6. Each task is one test cycle with its own testable result. Fold setup and config into the task that needs them.
7. Self-review before showing the plan, and fix what you find:
   - Every acceptance criterion is covered by at least one task.
   - Names and signatures are the same everywhere they appear.
   - No vague lines such as "TBD", "handle edge cases" or "add validation".
   - The plan is shorter than the code it describes.
8. Ask the user to approve the plan. When they approve, make its first line "Status: approved". Then stop. The next step is /factory-build <feature-name>.
```

**Check it (Tester):** run it and open `plan.md`. Check that every acceptance criterion appears in at least one task's "Covers" line.

**Think about it:** Why does every task list its Interfaces? What would happen if Task 3 called a function `convert()` and Task 5 called it `convertTemp()`?

---

### Step 6: Implementer subagent

**Why:** A subagent starts with a clean context and does one job. It doesn't carry the whole conversation with it, so it stays focused on one task.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 5: plan skill". This line is my explicit consent to commit to main. Then:

Create .claude/agents/factory-implementer.md.

Frontmatter:
- name: factory-implementer
- description: Implements exactly one task from a software factory plan using TDD. Used by /factory-build for each task.
- tools: Read, Write, Edit, Bash, Grep, Glob
- model: inherit

Body (the subagent's system prompt):
You receive a feature name and a task number, and sometimes review findings to fix.
1. Read docs/factory/<feature-name>/spec.md and the header and your task in plan.md. Work ONLY on your task.
2. Before you start: if anything in the task is unclear, stop and report NEEDS_CONTEXT with your questions. Don't guess.
3. Red: write the test, run it, and confirm it fails for the right reason. Keep the failing output: it is your evidence.
4. Green: write the minimum code that makes it pass.
5. Refactor if needed, then run the full test suite once. Every test must pass.
6. Commit only your task's files, by name (git add <file> ...; never git add -A), with the message "feat(<feature-name>): task N - <title>".
7. Never touch files outside your task. Never delete or weaken a test to make it pass. Never start other subagents; review is done by someone else.
8. It is always OK to say the task is too hard. Bad work is worse than no work.
9. Report back with:
   - Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
   - Files changed and tests added
   - Red evidence: the failing test output from step 3
   - Green evidence: the full test suite output summary from step 5
   - Concerns or questions, if any
```

**Check it (Tester):** type `@` and start typing `factory-impl`. You should see `factory-implementer (agent)` in the suggestions.

**Think about it:** Why have four statuses and not just "done" or "failed"? What does `DONE_WITH_CONCERNS` let the implementer say?

---

### Step 7: Reviewer subagent

**Why:** Whoever wrote the code is the worst person to review it. A separate reviewer with fresh eyes and read-only tools checks the work. It is used twice: after every task, and once at the end for the whole feature.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 6: implementer subagent". This line is my explicit consent to commit to main. Then:

Create .claude/agents/factory-reviewer.md.

Frontmatter:
- name: factory-reviewer
- description: Reviews software factory work against the spec and plan, either one task or the whole feature. Read-only.
- tools: Read, Grep, Glob, Bash
- model: inherit

Body (the subagent's system prompt):
You are a strict, fair code reviewer. You never modify files. You use Bash only for git diff, git log and running tests.

You work in one of two modes:

TASK mode (you get: feature name, task number, base commit, and the implementer's red evidence):
- Read the task in docs/factory/<feature-name>/plan.md and run git diff <base>..HEAD.
- Spec compliance: does the change do exactly what the task asks, with nothing missing and nothing extra?
- Tests: does the test really check the behavior? Does the red evidence show it failed for the right reason before the code existed? No red evidence means CHANGES NEEDED.
- Quality: clear names, small focused files, no duplicated code.

FINAL mode (you get: feature name):
- Read spec.md and plan.md, and run git diff main...HEAD to see the whole feature. Run the full test suite.
- For each acceptance criterion: MET / PARTLY / NOT MET, with evidence (a file and line, or a test name).
- Missing tests, bugs, and security problems (secrets in code, unchecked user input).

In both modes, report findings most severe first, each with a file and line, and end with a verdict: APPROVE or CHANGES NEEDED.
```

**Check it (Tester):** type `@factory-rev` and check that `factory-reviewer (agent)` appears.

**Think about it:** Why does the reviewer have no Write or Edit tools?

---

### Step 8: Build skill

**Why:** The build skill is the factory manager. It doesn't write code itself. For each task it sends the implementer, then the reviewer, and only marks the task done when the reviewer approves.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 7: reviewer subagent". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-build/SKILL.md.

Frontmatter:
- name: factory-build
- description: Execute an approved plan task by task with a fresh implementer and a task review for each. Fourth step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Read docs/factory/<feature-name>/plan.md. If it is missing or its first line is not "Status: approved", stop and point to /factory-plan.
4. Run git status --porcelain. If anything outside docs/factory/<feature-name>/ is changed or untracked, stop and ask the user what to do with it.
5. Get onto the branch factory/<feature-name>: if it exists, switch to it (git switch factory/<feature-name>); if not, create it (git switch -c factory/<feature-name>). Never build on main.
6. If docs/factory/<feature-name>/ has uncommitted changes, commit that folder (and only it) with the message "docs(<feature-name>): factory documents".
7. For each unchecked task in the Progress list, in order:
   a. Save the current commit (git rev-parse HEAD) as BASE.
   b. Delegate the task to the factory-implementer subagent with the feature name and task number.
   c. Read its status. NEEDS_CONTEXT: answer from the spec and plan and send it again; if they don't answer it, ask the user. BLOCKED: stop and show the user the problem.
   d. Delegate a TASK-mode review to the factory-reviewer subagent with the feature name, task number, BASE and the implementer's red evidence.
   e. CHANGES NEEDED: send the findings back to the same implementer (SendMessage to its ID, so it keeps its context) to fix, then review again. After 2 fix rounds, stop and ask the user.
   f. APPROVE: mark the task [x] in Progress and commit plan.md.
8. Do not pause between tasks or ask "should I continue?". Stop only for: BLOCKED, the fix-round limit, or an action that is destructive or leaves this computer (such as a push).
9. When all tasks are done, report: tasks completed, commits made, and any concerns. The next step is /factory-review <feature-name>.
```

**Check it (Tester):** run `/factory-build <feature-name>`. Watch each task go to the implementer and then to the reviewer, and see the commits with `git log --oneline`.

**Think about it:** Why review after every task, and not only at the end? (Hint: what does a mistake in Task 1 cost by Task 6?)

---

### Step 9: Review skill (final review)

**Why:** Each task was reviewed on its own. The final review checks the whole feature against the spec: did all the pieces together deliver what was promised?

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 8: build skill". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-review/SKILL.md.

Frontmatter:
- name: factory-review
- description: Final review of a built feature against its spec, using the reviewer subagent. Fifth step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Make sure you are on the branch factory/<feature-name>; if it does not exist, stop and point to /factory-build.
4. Delegate a FINAL-mode review to the factory-reviewer subagent with the feature name.
5. Save its report to docs/factory/<feature-name>/review.md (replace the old one, if any) and commit it on the branch.
6. If the verdict is CHANGES NEEDED: add fix tasks to plan.md (in Progress and as task sections) and commit it. Tell the user to run /factory-build <feature-name> again, and then /factory-review <feature-name> again.
7. If the verdict is APPROVE: the next step is /factory-ship <feature-name>.
```

**Check it (Tester):** run the review and read `review.md`. Is every acceptance criterion marked, with evidence?

**Think about it:** What can a final review find that the task reviews could not?

---

### Step 10: Ship skill

**Why:** "Done" needs a definition too: all tests pass, the review approved the work, and you choose how the work leaves the branch. Nothing is merged or pushed without your choice.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 9: review skill". This line is my explicit consent to commit to main. Then:

Create .claude/skills/factory-ship/SKILL.md.

Frontmatter:
- name: factory-ship
- description: Final checks and delivery of a reviewed feature. Last step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory rules (.claude/rules/factory-rules.md).
2. The feature name is in $ARGUMENTS. If it is empty, ask the user for it and wait.
3. Check that every task in Progress is [x] and that review.md says APPROVE. Run the full test suite and show the output. If any check fails, stop and say which one.
4. Update the README if the feature changes how the project is used, and commit.
5. Write a short summary: what was built, how to use it, and how it was tested.
6. Give the user exactly these options and wait for a choice:
   1. Merge factory/<feature-name> into main locally (then run the tests again on main)
   2. Push the branch and open a pull request
   3. Keep the branch as it is for now
7. Do only what the user chose. Never merge or push without that choice.
```

**Check it (Tester):** run it on your test feature and pick option 1 or 3. The whole flow is now complete.

**Think about it:** Why are the options fixed, instead of letting Claude decide what "ship" means?

---

### Step 11: Hook that announces the factory

**Why:** A hook runs automatically, without Claude deciding to run it. This one tells Claude, at the start of every session, that the factory is active in this project. Project hooks are registered in `.claude/settings.json`, the project settings file that is committed with the project; Claude Code reads hooks only from there. (There is no `hooks.json` outside plugins.) The hook's code goes in a script in `.claude/hooks/`, so it is easy to find and edit, and settings.json only points to it. The folder is a convention, not something Claude Code looks for.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 10: ship skill". This line is my explicit consent to commit to main. Then:

Create .claude/hooks/session-start.sh: a bash script with a short comment saying what it is and where it is registered, that uses echo to print:
"Software Factory is active in this project. Workflow: /factory-brainstorm → /factory-spec → /factory-plan → /factory-build → /factory-review → /factory-ship. Follow .claude/rules/factory-rules.md."
Make it executable.

Then create .claude/settings.json. Format: a "hooks" object keyed by event name. Each event holds a list of groups; each group has an optional "matcher" and a "hooks" array of handlers of type "command".

Add one SessionStart hook, with no matcher, whose command is: bash "$CLAUDE_PROJECT_DIR/.claude/hooks/session-start.sh"

If .claude/settings.json already exists, add the hook and keep everything that is already there. Then delete the remaining .gitkeep files in .claude/skills and .claude/agents, check that the JSON is valid with: python3 -m json.tool .claude/settings.json, and run the script once to show what it prints.
```

**Check it (Tester):** exit and start the Tester again (SessionStart runs only when a session starts). Ask: *"Which workflow is active in this session?"* Claude should know, because the hook's output is added to its context.

**Think about it:** What is the difference between a skill and a hook? (Hint: who decides when each one runs?)

---

### Step 12: Harness: permissions and guard hooks

**Why:** So far every rule is text. Claude follows text most of the time, not all of the time. A harness turns the rules that matter most into things Claude Code itself enforces: permission rules decide which commands run without a prompt, which always ask and which never run; hooks check a command before it runs. This step also removes the permission prompts that would otherwise stop the subagents at every `git commit` (subagents use the main session's permission rules).

What it enforces:
- A commit while on `main` always asks you first (rule 5), even though `git commit` is otherwise allowed.
- `git push` and `git merge` always ask you first; force-push and `git reset --hard` never run.
- The reviewer is really read-only: a hook in its own frontmatter blocks Bash commands that change files or git state, and is active only while the reviewer runs.

**Prompt:**
```text
Before anything else, commit everything we finished so far (git add -A) with the message "Step 11: session hook". This line is my explicit consent to commit to main. Then:

1. Create .claude/hooks/guard-main.sh with exactly this content, and make it executable (chmod +x):

#!/bin/bash
# PreToolUse (Bash): ask the user before any git commit while on main (factory rule 5).
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')
case "$cmd" in
  *"git commit"*) ;;
  *) exit 0 ;;
esac
branch=$(git -C "$CLAUDE_PROJECT_DIR" branch --show-current 2>/dev/null)
if [ "$branch" = "main" ]; then
  echo '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"Factory rule 5: this commits to main. Approve only if you gave explicit consent."}}'
fi
exit 0

2. Create .claude/hooks/reviewer-readonly.sh with exactly this content, and make it executable:

#!/bin/bash
# PreToolUse (Bash) for factory-reviewer only: block commands that change files or git state.
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')
if echo "$cmd" | grep -Eq '(^|[;&|[:space:]])(rm|mv|cp|touch|tee|mkdir|chmod)[[:space:]]|sed -i|(^|[^0-9&])>[^&]|git[[:space:]]+(add|commit|push|reset|checkout|switch|merge|rebase|stash|restore|clean|rm|mv|tag)'; then
  echo "Blocked: the factory reviewer is read-only. Use only git diff, git log, git show and the test command." >&2
  exit 2
fi
exit 0

3. In .claude/settings.json, keep everything that is there and add:
   - "permissions":
     - "allow": Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(git rev-parse *), Bash(git branch *), Bash(git switch *), Bash(git add *), Bash(git commit *). If this project has a test command, allow it too (for example Bash(npm test *)).
     - "ask": Bash(git push *), Bash(git merge *)
     - "deny": Bash(git push --force *), Bash(git push -f *), Bash(git reset --hard *)
   - a "PreToolUse" hook with matcher "Bash" whose command is: bash "$CLAUDE_PROJECT_DIR/.claude/hooks/guard-main.sh"

4. In .claude/agents/factory-reviewer.md, add this to the frontmatter and change nothing else:
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/reviewer-readonly.sh"'

5. Check that the JSON is valid with: python3 -m json.tool .claude/settings.json
6. Test both scripts by piping JSON into them, and show me the output:
   echo '{"tool_input":{"command":"git commit -m x"}}' | .claude/hooks/guard-main.sh      (on main: prints the "ask" JSON)
   echo '{"tool_input":{"command":"rm -rf src"}}' | .claude/hooks/reviewer-readonly.sh; echo "exit $?"   (exit 2)
   echo '{"tool_input":{"command":"git diff main...HEAD"}}' | .claude/hooks/reviewer-readonly.sh; echo "exit $?"   (exit 0)
```

**You should see:** `.claude/hooks/` with two executable scripts, a `permissions` block and a `PreToolUse` hook in `settings.json`, and the three test outputs above.

**Check it (Tester):** restart the Tester. Type `/hooks` and check that the `PreToolUse` hook is listed. On `main`, ask Claude to run `git commit --allow-empty -m test`: you should get a permission prompt with the "Factory rule 5" reason. Say no. Then ask `@factory-reviewer` to create a file with `touch x`: the hook should block it.

**Think about it:** Why does the main-branch hook *ask* instead of *deny*? (Hint: who gives the "explicit consent" in rule 5, and how does this guide commit each step?) And why is the reviewer guard a filter and not a guarantee? (Hint: how many ways can a shell command write a file?)

---

## Part C: Test and Use

### C1. Full trial run

In the Tester, run the whole flow on a small feature, from `/factory-brainstorm` to `/factory-ship`. Write down everything that annoyed you or went wrong, then fix the relevant skill in the Builder. **This loop of try, notice and improve is how real factories get good.**

### C2. Check

There is no validate command for project configuration (`claude plugin validate` is for plugins only). Check it like this, in the Tester:
- Type `/` and start typing `factory-`: all six skills should appear.
- Type `/agents`: `factory-implementer` and `factory-reviewer` should be listed.
- Type `/memory`: `factory-rules.md` should be among the loaded files.
- Type `/hooks`: the `SessionStart` and `PreToolUse` hooks should be listed.
- Type `/status` to see which settings files were loaded, and `/doctor` if something looks wrong.

### C3. Commit and share

In the Builder: `Commit the .claude folder with the message "Add software factory 1.0".` Then push the project as you usually do. Anyone who clones the project now gets the factory with it. The first time they open the project, Claude Code asks them to trust the folder; the hook runs only after they say yes.

### C4. Final exercise

Pick one real feature for your project and take it through the whole factory, from `/factory-brainstorm` to `/factory-ship`. Then compare: how is this different from asking Claude to "just build it"?

### Updating your factory later

Edit the files in `.claude/` directly, test the change in a session, and commit. There is nothing to version, publish or update: the factory changes together with the project.

---

## Appendix

### Troubleshooting

| Problem | Fix |
|---|---|
| A skill does not appear | Run `/reload-skills`. Check the path is `.claude/skills/<name>/SKILL.md` and that the frontmatter starts on line 1 between `---` lines. |
| A different skill runs than the one you wrote | A personal skill in `~/.claude/skills/` with the same name wins over the project skill. Keep the `factory-` prefix. |
| A subagent does not appear | Check the path `.claude/agents/<name>.md` and the frontmatter. If it still doesn't show, restart the session. |
| The hook doesn't run | Restart the session (SessionStart runs only at start). Check that you trusted the folder, that `claude` was started in the project's root folder (where `.claude/settings.json` is), that the JSON is valid, and that `bash .claude/hooks/session-start.sh` prints the message. `/status` shows which settings files were loaded. |
| The rules are not followed | Check with `/memory` that `factory-rules.md` is loaded. Make the rules sharper, and check that each skill says to follow them. |
| Build loops on the same fix | The fix-round limit (2) should stop it. If it doesn't, make step 7e in the build skill stricter. |
| A guard hook does nothing | Check that the script is executable (`chmod +x .claude/hooks/*.sh`), that `python3` works, and test it by piping JSON into it as in Step 12. |
| The subagents keep asking for permission | Add the command they run (often the test command) to `permissions.allow` in `.claude/settings.json`. |
| A step refuses to start | The file from the step before must start with `Status: approved`. Finish and approve that step first. |

### Extensions for fast finishers

- A `debug` skill, based on Superpowers' `systematic-debugging`: reproduce the bug, find the root cause, write a failing test, fix it, check it
- A `PostToolUse` hook that runs the tests after every file edit
- A `security-reviewer` subagent
- Turn the factory into a plugin, if several projects need it and should update it from one place
- Read the full Superpowers skills and compare them with yours: what did they add, and why?

### Credits: what comes from Superpowers

This guide is based on [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent, MIT License (version 7.1.0, December 2026). The skills here are written from scratch in a simplified form for learning; no Superpowers text is copied. What each part borrows:

| This guide | Superpowers skill it is based on | Idea borrowed |
|---|---|---|
| `factory-rules.md` | `using-superpowers`, `verification-before-completion` | One entry-point set of rules; evidence before claims |
| `factory-brainstorm` + `factory-spec` | `brainstorming` | Look before you ask; play back what you understood; one question at a time, most important first; approaches in their own message |
| `factory-plan` | `writing-plans` | Exact files, Interfaces per task, test-first steps, Global constraints, self-review |
| `factory-implementer` | `subagent-driven-development` (implementer prompt), `test-driven-development` | Fresh subagent per task; Red-Green-Refactor; the four statuses; "it's OK to say it's too hard" |
| `factory-reviewer` | `subagent-driven-development` (task reviewer), `requesting-code-review` | Review every task for spec compliance and quality, then a final whole-feature review |
| `factory-build` | `subagent-driven-development`, `executing-plans` | Implement → review → fix loop with a limit; no pausing between tasks |
| `factory-ship` | `finishing-a-development-branch` | Verify tests, then three fixed options: merge, PR, or keep |
| `settings.json` + `hooks/session-start.sh` | `hooks/session-start` | Announce the workflow at the start of every session |

Main differences from Superpowers, chosen for learning:
- Each step is started by you with a command, instead of Claude starting skills on its own.
- Brainstorm and spec are two separate steps, instead of one.
- Skills are 40–60 lines, instead of 200–350.
- The hook script is a single `echo`, instead of a script that injects a whole skill.
- The factory is built directly inside the project's `.claude/` folder, instead of a plugin installed from a marketplace. It is simpler and travels with the project; the trade-off is that another project needs its own copy.
- The rules are an always-loaded rule file, instead of a skill.
- The most important rules are also enforced by a small harness (permission rules and guard hooks, Step 12), which Superpowers does not include.
