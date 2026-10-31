---
name: "source-command-kb-status"
description: "Summarize the current bound project KB status, including registry counts and key project note paths."
---

# source-command-kb-status

Use this skill when the user asks to run the migrated source command `kb-status`.

## Command Template

# /kb-status

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/obsidian-project-kb-core/scripts/project_kb.py" status --cwd "$PWD"
```

Optionally add `--project-id "$project_id"` when the repo has multiple bindings.
