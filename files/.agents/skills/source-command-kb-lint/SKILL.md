---
name: "source-command-kb-lint"
description: "Run deterministic KB health checks and rewrite _system/lint-report.md."
---

# source-command-kb-lint

Use this skill when the user asks to run the migrated source command `kb-lint`.

## Command Template

# /kb-lint

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/obsidian-project-kb-core/scripts/kb_lint.py" --cwd "$PWD"
```

Checks include registry coverage, broken wikilinks, index coverage, canvas validity, and several KB consistency warnings.
