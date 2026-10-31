---
name: "source-command-kb-log"
description: "Update the current project Daily note and, when needed, the plan, hub, and runtime binding summary."
---

# source-command-kb-log

Use this skill when the user asks to run the migrated source command `kb-log`.

## Command Template

# /kb-log

Use `obsidian-project-kb-core`.

Default targets:
- `Daily/YYYY-MM-DD.md`
- `01-Plan.md` when a durable task changes
- `00-Hub.md` only when project-level focus changes
- `.Codex/project-memory/<project_id>.md` as runtime sync summary
