# Build Your Own Software Factory with Claude Code

> **Based on [obra/superpowers](https://github.com/obra/superpowers)** by Jesse Vincent (MIT License, version 7.1.0, December 2026), the most widely recommended Claude Code workflow plugin in the developer community. This guide rebuilds its core workflow in a simplified form you can build by hand, step by step. The plugin structure follows the official [Claude Code plugin documentation](https://code.claude.com/docs/en/plugins/create.md). See [Credits](#credits-what-comes-from-superpowers) at the end for exactly what comes from where.

## Part A: Before You Start

### What is a Software Factory?

A software factory is a fixed process that every idea goes through before it becomes code:

**Idea → Brainstorm → Spec → Plan → Build (test first, review every task) → Final review → Ship**

Without a process, an AI assistant jumps straight to code and guesses what you meant. With one, each step produces a written document that you read, correct and approve before the next step starts. You stay in control, and the AI works from clear instructions.

You will package this process as a Claude Code **plugin**, publish it on GitHub, and install it in your AI assistant project.

### The building blocks

| Block | What it is | Who triggers it |
|---|---|---|
| **Skill** | A Markdown file (`SKILL.md`) with instructions for Claude | You (with `/plugin-name:skill-name`) or Claude |
| **Subagent** | A separate AI worker with its own clean context and a limited set of tools | A skill, or Claude |
| **Hook** | A command that Claude Code runs automatically when something happens | Claude Code itself |
| **Plugin** | A folder that bundles skills, subagents and hooks so they can be installed | — |
| **Marketplace** | A catalog file that lets anyone install your plugin from a GitHub repo | — |

### What you will build

Everything lives in one folder, `Factory`. It is your course folder **and** your GitHub repo (the marketplace):

```
Factory/                                 ← course folder + GitHub repo (the marketplace)
├── software-factory-guide.md            ← this guide
├── README.md
├── .gitignore                           ← keeps factory-playground/ out of the repo
├── .claude/skills/orchestrate-sessions/ ← Step 0: session manager
├── .claude-plugin/
│   └── marketplace.json                 ← catalog: "this repo contains software-factory"
├── factory-playground/                  ← where you test the factory (its own git repo, ignored)
└── plugins/
    └── software-factory/                ← the plugin
        ├── .claude-plugin/
        │   └── plugin.json              ← plugin ID card
        ├── skills/
        │   ├── factory-rules/SKILL.md
        │   ├── brainstorm/SKILL.md
        │   ├── spec/SKILL.md
        │   ├── plan/SKILL.md
        │   ├── build/SKILL.md
        │   ├── review/SKILL.md
        │   └── ship/SKILL.md
        ├── agents/
        │   ├── implementer.md
        │   └── reviewer.md
        └── hooks/
            └── hooks.json
```

Note: when you push to GitHub, this guide and `.claude/skills/orchestrate-sessions/` are published too. Only `factory-playground/` stays local.

When you use the factory in a project, it writes its documents to `docs/factory/<feature-name>/`:

| Command | Writes | Purpose |
|---|---|---|
| `/software-factory:brainstorm` | `brainstorm.md` | Understand the idea |
| `/software-factory:spec` | `spec.md` | Define what "done" means |
| `/software-factory:plan` | `plan.md` | Break the work into small tasks |
| `/software-factory:build` | code + tests + commits | Build each task test-first, review each task |
| `/software-factory:review` | `review.md` | Final review of the whole feature against the spec |
| `/software-factory:ship` | merge, PR or keep | Deliver |

### Prerequisites

Run these commands in a terminal and make sure each one works:

```bash
claude --version      # Claude Code is installed
git --version         # Git is installed
gh auth status        # GitHub CLI is logged in (optional, but makes publishing easier)
```

You also need a GitHub account, and VS Code with the Claude Code extension.

### How to use this guide

You work with **two Claude Code sessions**:

- **The Builder:** runs inside `Factory`. You paste the prompts from this guide here.
- **The Tester:** runs inside `Factory/factory-playground` with your plugin loaded. You try out what you just built here.

The session manager from Step 0 can open both for you as VS Code tabs, or you can open them yourself in two terminals.

Every step has the same five parts: **Why**, **Prompt**, **You should see**, **Check it**, **Think about it**.

At the end of every step, type this in the Builder: `Commit everything with the message "Step N: <what you built>"`

---

## Part B: Build the Factory

### Step 0: Workspace and a session manager

**Why:** You will juggle several Claude Code sessions: one that builds, one that tests, and later more. A small "manager" skill lets one session open new Claude Code tabs in VS Code, hand each one its task, and tell you which tab needs you next. It is also your first skill, so you will see how simple a skill can be.

**Setup:** create one folder for the whole course. It is also your git repo, so initialize git in it, and open it in VS Code:
```bash
mkdir Factory && cd Factory
git init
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
- Tell each worker to: rename itself to "<N>: <task>" (renameSession), follow the project's CLAUDE.md, and send the manager a short SendMessage when it's waiting, blocked, or done.
- Forward each report to the user in one line. Mention only the next thing to do and the tab it's in.
- Switch tabs only when the user asks: `open "vscode://anthropic.claude-code/open?session=<uuid>"`. To find the uuid, grep `"customTitle":"<tab name>"` in ~/.claude/projects/<project-dir>/*.jsonl. The uuid is the file name.
- Before reporting a task as done, check that its output exists.
```

**You should see:** the file `Factory/.claude/skills/orchestrate-sessions/SKILL.md`.

**Check it:** open a new Claude Code session in `Factory` and type `/orchestrate-sessions`. It should appear in the list. Then ask it: *"Open a session for Step 1 of software-factory-guide.md."*

**Think about it:** This skill lives in the project's `.claude/skills/`, not in your personal `~/.claude/skills/`. What is the difference? (Hint: who else gets it when the project is shared?)

---

### Step 1: Repo and plugin skeleton

**Why:** A plugin is just a folder with an ID card (`plugin.json`). The marketplace file next to it lets GitHub serve as an install source.

**Setup (Builder):** use the Claude Code session that is open in `Factory`. The repo already exists from Step 0.

**Prompt:**
```text
We are building a Claude Code plugin called "software-factory", stored inside a plugin marketplace repo. This folder (Factory) is the repo root. Create this structure in the current folder, next to the files already here:

1. .claude-plugin/marketplace.json: marketplace name "my-factory", owner name "<YOUR NAME>", and one plugin entry with name "software-factory", source "./plugins/software-factory", description "Brainstorm, spec, plan, TDD build, review, ship".
2. plugins/software-factory/.claude-plugin/plugin.json: name "software-factory", version "0.1.0", a one-line description, author name "<YOUR NAME>".
3. Empty folders plugins/software-factory/skills, plugins/software-factory/agents and plugins/software-factory/hooks, each with a .gitkeep file.
4. A README.md that explains in 5 lines what this repo is, and ends with: "Inspired by obra/superpowers (https://github.com/obra/superpowers), MIT License."
5. A .gitignore with one line: factory-playground/

Rules: plugin.json is the ONLY file inside plugins/software-factory/.claude-plugin/. Everything else lives at the plugin root. Do not add extra fields or files. Do not touch software-factory-guide.md or .claude/.

When done, show me the folder tree and explain in one sentence what each file does.
```

**You should see:** the `Factory` tree from Part A, without `factory-playground` and without the skills, agents and hooks content yet.

**Check it (in a terminal, inside `Factory`):**
```bash
claude plugin validate .
claude plugin validate ./plugins/software-factory
```
Both should print `Validation passed`.

**Set up the Tester (in a second terminal, inside `Factory`):**
```bash
mkdir factory-playground && cd factory-playground && git init
claude --plugin-dir ../plugins/software-factory
```
The playground has its own git repo, because the factory builds on branches and commits there. `.gitignore` keeps it out of the Factory repo. Keep this session open. After every change in the Builder, type `/reload-plugins` in the Tester.

**Think about it:** Why are the marketplace and the plugin separate files? (Hint: one catalog can hold many plugins.)

---

### Step 2: Factory rules, the constitution

**Why:** Every factory needs rules that apply to every step. A `CLAUDE.md` file inside a plugin is **not loaded**, so the rules go in a skill that the other skills refer to.

**Prompt:**
```text
Create plugins/software-factory/skills/factory-rules/SKILL.md.

Frontmatter:
- name: factory-rules
- description: Core rules of the software factory. Use whenever working on a feature with any software-factory skill.

Body (under 45 lines), written as direct instructions to Claude:
1. Never write code before an approved spec.md and plan.md exist.
2. Every feature lives in docs/factory/<feature-name>/ in the project. Each step writes one file there: brainstorm.md, spec.md, plan.md, review.md.
3. Look before you ask: read the relevant project files first. Never ask what the project already answers.
4. At the end of brainstorm, spec and plan: stop, summarize, and ask the user to approve before moving on.
5. Build on a branch named factory/<feature-name>. Never commit to main without the user's explicit consent.
6. Tests first: no implementation code without a failing test first.
7. Evidence before claims: never say something works, passes or is done unless you ran the command in this step and show its output.
8. If something is unclear, ask. Never guess.
9. The order is brainstorm → spec → plan → build → review → ship. Always tell the user which command comes next.

Then explain to me why the description matters more than the body when Claude decides whether to use a skill.
```

**Check it (Tester):** `/reload-plugins`, then ask: *"What are the software factory rules?"* Claude should load the `factory-rules` skill and answer from it.

**Think about it:** Rule 7 comes from Superpowers' "evidence before claims". Why do AI assistants need this rule more than people do?

---

### Step 3: Brainstorm skill

**Why:** Most bad code comes from a misunderstood idea. This step makes Claude read the project, ask the questions that matter, and agree on a direction before anything else.

**Prompt:**
```text
Create plugins/software-factory/skills/brainstorm/SKILL.md.

Frontmatter:
- name: brainstorm
- description: Turn a rough feature idea into a clear, agreed direction. First step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature idea]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. The idea is in $ARGUMENTS. If it is empty, ask the user for it.
3. Look before you ask: read the project files related to the idea, until you can explain how the relevant parts work today and what this change would touch.
4. Play it back: in about 150 words, say what you understood (what they want, who it is for, why) and what you found in the project that affects it.
5. Ask questions ONE at a time, at most 5. Ask first the question whose answer would change the design most. Never ask what the project already answers.
6. In a message of its own, lay out 2–3 approaches with their trade-offs, and recommend one.
7. After the user chooses, pick a short kebab-case feature name and write docs/factory/<feature-name>/brainstorm.md with: the idea, the answers, the chosen approach and why, and open questions.
8. Stop. Tell the user the next step is /software-factory:spec <feature-name>.

Keep the file under 60 lines.
```

**Check it (Tester):** `/reload-plugins`, then type `/software-factory:brainstorm a CLI that converts Celsius to Fahrenheit`. Answer the questions and look at the file it creates.

**Think about it:** Why `disable-model-invocation: true`? (Hint: who decides when a new feature starts?) And why ask the most important question first?

---

### Step 4: Spec skill

**Why:** The spec defines what "done" means. The acceptance criteria you write here are what the reviewer checks at the end.

**Prompt:**
```text
Create plugins/software-factory/skills/spec/SKILL.md.

Frontmatter:
- name: spec
- description: Write a feature specification from the brainstorm. Second step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. Read docs/factory/<feature-name>/brainstorm.md. If it does not exist, tell the user to run /software-factory:brainstorm first, and stop.
3. Write docs/factory/<feature-name>/spec.md with these sections: Goal (1–2 sentences), Users, User stories ("As a… I want… so that…"), Acceptance criteria (numbered, each one testable as yes or no), Global constraints (project-wide requirements such as language, versions, naming), Out of scope, Open questions.
4. Show the acceptance criteria to the user and ask for approval or changes. Update the spec until the user approves it.
5. Stop. The next step is /software-factory:plan <feature-name>.
```

**Check it (Tester):** run `/software-factory:spec <feature-name>` with the name from Step 3.

**Think about it:** What makes an acceptance criterion "testable"? Compare "the app is fast" with "the conversion returns in under 100 ms".

---

### Step 5: Plan skill

**Why:** The implementer sees only its own task. The plan must carry every decision it cannot make alone: which files, which names, which test proves the task works.

**Prompt:**
```text
Create plugins/software-factory/skills/plan/SKILL.md.

Frontmatter:
- name: plan
- description: Break an approved spec into small, ordered, testable tasks. Third step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. Read docs/factory/<feature-name>/spec.md. If it is missing, stop and point to /software-factory:spec.
3. Look at the existing project: structure, language, test framework, and how tests are run.
4. Write docs/factory/<feature-name>/plan.md with:
   - Header: Goal (one sentence), Spec (path to spec.md), Tech stack, Test command (the exact command; if the project has no tests yet, Task 1 sets up a test framework), Global constraints (copied from the spec).
   - Progress: a checklist "- [ ] Task N: <title>" with one line per task.
   - One section per task, "### Task N: <title>", with:
     - Covers: which acceptance criteria it implements
     - Files: create / modify / test, with exact paths
     - Interfaces: Consumes (what it uses from earlier tasks, exact names) and Produces (what later tasks rely on, exact names and signatures)
     - Steps: 1) write the failing test (its name and what it asserts), 2) run it, expect FAIL, 3) implement (signature and approach only, not the full code), 4) run it, expect PASS, 5) commit.
5. Each task is one test cycle with its own testable result. Fold setup and config into the task that needs them.
6. Self-review before showing the plan, and fix what you find:
   - Every acceptance criterion is covered by at least one task.
   - Names and signatures are the same everywhere they appear.
   - No vague lines such as "TBD", "handle edge cases" or "add validation".
   - The plan is shorter than the code it describes.
7. Ask the user to approve the plan. Then stop. The next step is /software-factory:build <feature-name>.
```

**Check it (Tester):** run it and open `plan.md`. Check that every acceptance criterion appears in at least one task's "Covers" line.

**Think about it:** Why does every task list its Interfaces? What would happen if Task 3 called a function `convert()` and Task 5 called it `convertTemp()`?

---

### Step 6: Implementer subagent

**Why:** A subagent starts with a clean context and does one job. It doesn't carry the whole conversation with it, so it stays focused on one task.

**Prompt:**
```text
Create plugins/software-factory/agents/implementer.md.

Frontmatter:
- name: implementer
- description: Implements exactly one task from a software-factory plan using TDD. Used by /software-factory:build for each task.
- tools: Read, Write, Edit, Bash, Grep, Glob
- model: inherit

Body (the subagent's system prompt):
You receive a feature name and a task number, and sometimes review findings to fix.
1. Read docs/factory/<feature-name>/spec.md and the header and your task in plan.md. Work ONLY on your task.
2. Before you start: if anything in the task is unclear, stop and report NEEDS_CONTEXT with your questions. Don't guess.
3. Red: write the test, run it, and confirm it fails for the right reason.
4. Green: write the minimum code that makes it pass.
5. Refactor if needed, then run the full test suite once. Every test must pass.
6. Commit with the message "feat(<feature-name>): task N - <title>".
7. Never touch files outside your task. Never delete or weaken a test to make it pass. Never start other subagents; review is done by someone else.
8. It is always OK to say the task is too hard. Bad work is worse than no work.
9. Report back with:
   - Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
   - Files changed, tests added, and the test output summary
   - Concerns or questions, if any
```

**Check it (Tester):** `/reload-plugins`, then type `@` and start typing `software-factory`. You should see `software-factory:implementer` in the suggestions.

**Think about it:** Why have four statuses and not just "done" or "failed"? What does `DONE_WITH_CONCERNS` let the implementer say?

---

### Step 7: Reviewer subagent

**Why:** Whoever wrote the code is the worst person to review it. A separate reviewer with fresh eyes and read-only tools checks the work. It is used twice: after every task, and once at the end for the whole feature.

**Prompt:**
```text
Create plugins/software-factory/agents/reviewer.md.

Frontmatter:
- name: reviewer
- description: Reviews software-factory work against the spec and plan, either one task or the whole feature. Read-only.
- tools: Read, Grep, Glob, Bash
- model: inherit

Body (the subagent's system prompt):
You are a strict, fair code reviewer. You never modify files. You use Bash only for git diff, git log and running tests.

You work in one of two modes:

TASK mode (you get: feature name, task number, base commit):
- Read the task in docs/factory/<feature-name>/plan.md and run git diff <base>..HEAD.
- Spec compliance: does the change do exactly what the task asks, with nothing missing and nothing extra?
- Tests: does the test really check the behavior, and did it fail before the code existed?
- Quality: clear names, small focused files, no duplicated code.

FINAL mode (you get: feature name):
- Read spec.md and plan.md, and the code they mention. Run the full test suite.
- For each acceptance criterion: MET / PARTLY / NOT MET, with evidence (a file and line, or a test name).
- Missing tests, bugs, and security problems (secrets in code, unchecked user input).

In both modes, report findings most severe first, each with a file and line, and end with a verdict: APPROVE or CHANGES NEEDED.
```

**Check it (Tester):** `/reload-plugins`, then type `@software-factory` and check that `software-factory:reviewer` appears.

**Think about it:** Why does the reviewer have no Write or Edit tools?

---

### Step 8: Build skill

**Why:** The build skill is the factory manager. It doesn't write code itself. For each task it sends the implementer, then the reviewer, and only marks the task done when the reviewer approves.

**Prompt:**
```text
Create plugins/software-factory/skills/build/SKILL.md.

Frontmatter:
- name: build
- description: Execute an approved plan task by task with a fresh implementer and a task review for each. Fourth step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. Read docs/factory/<feature-name>/plan.md. If it is missing, stop and point to /software-factory:plan.
3. If you are not on the branch factory/<feature-name>, create it with git checkout -b. Never build on main.
4. For each unchecked task in the Progress list, in order:
   a. Save the current commit (git rev-parse HEAD) as BASE.
   b. Delegate the task to the software-factory:implementer subagent with the feature name and task number.
   c. Read its status. NEEDS_CONTEXT: answer from the spec and plan and send it again; if they don't answer it, ask the user. BLOCKED: stop and show the user the problem.
   d. Delegate a TASK-mode review to the software-factory:reviewer subagent with the feature name, task number and BASE.
   e. CHANGES NEEDED: send the findings to the implementer to fix, then review again. After 2 fix rounds, stop and ask the user.
   f. APPROVE: mark the task [x] in Progress and commit plan.md.
5. Do not pause between tasks or ask "should I continue?". Stop only for: BLOCKED, the fix-round limit, or an action that is destructive or leaves this computer (such as a push).
6. When all tasks are done, report: tasks completed, commits made, and any concerns. The next step is /software-factory:review <feature-name>.
```

**Check it (Tester):** run `/software-factory:build <feature-name>`. Watch each task go to the implementer and then to the reviewer, and see the commits with `git log --oneline`.

**Think about it:** Why review after every task, and not only at the end? (Hint: what does a mistake in Task 1 cost by Task 6?)

---

### Step 9: Review skill (final review)

**Why:** Each task was reviewed on its own. The final review checks the whole feature against the spec: did all the pieces together deliver what was promised?

**Prompt:**
```text
Create plugins/software-factory/skills/review/SKILL.md.

Frontmatter:
- name: review
- description: Final review of a built feature against its spec, using the reviewer subagent. Fifth step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. Delegate a FINAL-mode review to the software-factory:reviewer subagent with the feature name.
3. Save its report to docs/factory/<feature-name>/review.md.
4. If the verdict is CHANGES NEEDED: add fix tasks to plan.md (in Progress and as task sections), and tell the user to run /software-factory:build <feature-name> again.
5. If the verdict is APPROVE: the next step is /software-factory:ship <feature-name>.
```

**Check it (Tester):** run the review and read `review.md`. Is every acceptance criterion marked, with evidence?

**Think about it:** What can a final review find that the task reviews could not?

---

### Step 10: Ship skill

**Why:** "Done" needs a definition too: all tests pass, the review approved the work, and you choose how the work leaves the branch. Nothing is merged or pushed without your choice.

**Prompt:**
```text
Create plugins/software-factory/skills/ship/SKILL.md.

Frontmatter:
- name: ship
- description: Final checks and delivery of a reviewed feature. Last step of the software factory.
- disable-model-invocation: true
- argument-hint: [feature-name]

Body, as instructions to Claude:
1. Follow the factory-rules skill.
2. Check that every task in Progress is [x] and that review.md says APPROVE. Run the full test suite and show the output. If any check fails, stop and say which one.
3. Update the README if the feature changes how the project is used, and commit.
4. Write a short summary: what was built, how to use it, and how it was tested.
5. Give the user exactly these options and wait for a choice:
   1. Merge factory/<feature-name> into main locally (then run the tests again on main)
   2. Push the branch and open a pull request
   3. Keep the branch as it is for now
6. Do only what the user chose. Never merge or push without that choice.
```

**Check it (Tester):** run it on your test feature and pick option 1 or 3. The whole flow is now complete.

**Think about it:** Why are the options fixed, instead of letting Claude decide what "ship" means?

---

### Step 11: Hook that announces the factory

**Why:** A hook runs automatically, without Claude deciding to run it. This one tells Claude, at the start of every session, that the factory is installed.

**Prompt:**
```text
Create plugins/software-factory/hooks/hooks.json.

Format: a top-level "description" field, and a "hooks" object keyed by event name. Each event holds a list of groups, and each group has a "hooks" array of handlers of type "command".

Add one SessionStart hook whose command uses echo to print:
"Software Factory is installed. Workflow: /software-factory:brainstorm → spec → plan → build → review → ship. Follow the factory-rules skill."

Then delete the .gitkeep files from skills, agents and hooks, and run: claude plugin validate ./plugins/software-factory
```

**Check it (Tester):** exit and start the Tester again with the same `--plugin-dir` command. Ask: *"Which workflow is active in this session?"*

**Think about it:** What is the difference between a skill and a hook? (Hint: who decides when each one runs?)

---

## Part C: Test and Publish

### C1. Full trial run

In the Tester, run the whole flow on a new small feature, from brainstorm to ship. Write down everything that annoyed you or went wrong, then fix the relevant skill in the Builder. **This loop of try, notice and improve is how real factories get good.**

### C2. Validate

In a terminal, inside `Factory`:
```bash
claude plugin validate .
claude plugin validate ./plugins/software-factory
```

### C3. Version

In the Builder: `Set the version in plugin.json to 1.0.0 and commit with the message "Release 1.0.0".`

### C4. Push to GitHub

Run these inside `Factory`. The GitHub repo is still called `my-factory`, the name the install commands in Part D use; the local folder name doesn't matter.

With the GitHub CLI:
```bash
gh repo create my-factory --public --source=. --push
```

Or without it: create an empty repo called `my-factory` on github.com, then run:
```bash
git remote add origin https://github.com/<your-user>/my-factory.git
git branch -M main
git push -u origin main
```

---

## Part D: Use It in Your AI Assistant Project

### D1. Install

In a terminal, inside your AI assistant project:
```bash
claude plugin marketplace add <your-github-user>/my-factory
claude plugin install software-factory@my-factory --scope project
```
`--scope project` records the plugin in the project's `.claude/settings.json`. Commit that file.

### D2. Make it work for anyone who clones the project

Add this to the project's `.claude/settings.json`, merged with what is already there:
```json
{
  "extraKnownMarketplaces": {
    "my-factory": {
      "source": { "source": "github", "repo": "<your-github-user>/my-factory" }
    }
  },
  "enabledPlugins": {
    "software-factory@my-factory": true
  }
}
```
Anyone else who clones the project still runs the install command from D1 once.

### D3. Check

Start `claude` in the project and type `/software-factory:`. You should see all six commands.

### D4. Final exercise

Pick one real feature for your AI assistant and take it through the whole factory, from `brainstorm` to `ship`. Then compare: how is this different from asking Claude to "just build it"?

### Updating your factory later

1. Make the change in `Factory`.
2. Raise the version in `plugin.json`.
3. Push.
4. In your project, run:
   ```bash
   claude plugin marketplace update my-factory
   claude plugin update software-factory@my-factory
   ```
   Then run `/reload-plugins` in any open Claude Code session.

Note: because `plugin.json` has a `version`, users only get your changes when you raise it.

---

## Appendix

### Troubleshooting

| Problem | Fix |
|---|---|
| A skill does not appear | Run `/reload-plugins`. Check the path is `skills/<name>/SKILL.md`, that the frontmatter starts on line 1 between `---` lines, and run `claude plugin validate`. |
| "Plugin not found" when installing | The plugin's `name` in `marketplace.json` must be exactly the same as the `name` in `plugin.json`. |
| Changes don't show up after install | Raise the version, push, then run `claude plugin marketplace update my-factory` and `claude plugin update software-factory@my-factory`. |
| The hook doesn't run | Open `/plugin` and check the Errors tab. Make sure the JSON is valid. |
| Claude skips steps | Make the rules in `factory-rules` sharper, and check that each skill says "Follow the factory-rules skill". |
| Build loops on the same fix | The fix-round limit (2) should stop it. If it doesn't, make step 4e in the build skill stricter. |

### Extensions for fast finishers

- A `debug` skill, based on Superpowers' `systematic-debugging`: reproduce the bug, find the root cause, write a failing test, fix it, check it
- A `PostToolUse` hook that runs the tests after every file edit
- A `security-reviewer` subagent
- `claude plugin eval`: automatic tests for your skills
- Read the full Superpowers skills and compare them with yours: what did they add, and why?

### Credits: what comes from Superpowers

This guide is based on [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent, MIT License (version 7.1.0, December 2026). The skills here are written from scratch in a simplified form for learning; no Superpowers text is copied. What each part borrows:

| This guide | Superpowers skill it is based on | Idea borrowed |
|---|---|---|
| `factory-rules` | `using-superpowers`, `verification-before-completion` | One entry-point set of rules; evidence before claims |
| `brainstorm` + `spec` | `brainstorming` | Look before you ask; play back what you understood; one question at a time, most important first; approaches in their own message |
| `plan` | `writing-plans` | Exact files, Interfaces per task, test-first steps, Global constraints, self-review |
| `implementer` | `subagent-driven-development` (implementer prompt), `test-driven-development` | Fresh subagent per task; Red-Green-Refactor; the four statuses; "it's OK to say it's too hard" |
| `reviewer` | `subagent-driven-development` (task reviewer), `requesting-code-review` | Review every task for spec compliance and quality, then a final whole-feature review |
| `build` | `subagent-driven-development`, `executing-plans` | Implement → review → fix loop with a limit; no pausing between tasks |
| `ship` | `finishing-a-development-branch` | Verify tests, then three fixed options: merge, PR, or keep |
| `hooks.json` | `hooks/session-start` | Announce the workflow at the start of every session |

Main differences from Superpowers, chosen for learning:
- Each step is started by you with a command, instead of Claude starting skills on its own.
- Brainstorm and spec are two separate steps, instead of one.
- Skills are 40–60 lines, instead of 200–350.
- The hook is a single `echo`, instead of a script that injects a whole skill.
- The plugin sits in `plugins/software-factory/`, so the same repo can hold more plugins later. Superpowers puts its plugin at the repo root (`"source": "./"`). Both are valid.
