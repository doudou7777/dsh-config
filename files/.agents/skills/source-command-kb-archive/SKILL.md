---
name: "source-command-kb-archive"
description: "Archive, detach, purge, or rename KB objects while keeping registry, index, and links consistent."
---

# source-command-kb-archive

Use this skill when the user asks to run the migrated source command `kb-archive`.

## Command Template

# /kb-archive

Use this command for KB lifecycle actions.

## Project-level lifecycle

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/obsidian-project-kb-core/scripts/project_kb.py" lifecycle --cwd "$PWD" --mode "$action"
```

Project archive means moving the whole project to:

```text
Research/_archived/{project-slug}-{date}/
```

## Note-level lifecycle

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/obsidian-project-kb-core/scripts/project_kb.py" note-lifecycle --cwd "$PWD" --mode "$action" --note "$target"
```

If `action=rename`, also pass `--dest "$dest"`.

Note archive means moving a canonical note into:

```text
Research/{project-slug}/Archive/
```
