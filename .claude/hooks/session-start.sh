#!/bin/bash
# SessionStart hook: tells Claude at the start of every session that the
# Software Factory is active in this project. Registered in .claude/settings.json.
echo "Software Factory is active in this project. Workflow: /factory-brainstorm → /factory-spec → /factory-plan → /factory-build → /factory-review → /factory-ship. Follow .claude/rules/factory-rules.md."
