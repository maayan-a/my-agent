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
