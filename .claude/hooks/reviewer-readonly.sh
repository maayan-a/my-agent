#!/bin/bash
# PreToolUse (Bash) for factory-reviewer only: block commands that change files or git state.
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')
if echo "$cmd" | grep -Eq '(^|[;&|[:space:]])(rm|mv|cp|touch|tee|mkdir|chmod)[[:space:]]|sed -i|(^|[^0-9&])>[^&]|git[[:space:]]+(add|commit|push|reset|checkout|switch|merge|rebase|stash|restore|clean|rm|mv|tag)'; then
  echo "Blocked: the factory reviewer is read-only. Use only git diff, git log, git show and the test command." >&2
  exit 2
fi
exit 0
