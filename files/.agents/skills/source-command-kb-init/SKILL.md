---
name: "source-command-kb-init"
description: "Initialize or rebuild a vault-first, project-scoped Obsidian KB under Research/{project-slug}/ for the current repository."
---

# source-command-kb-init

Use this skill when the user asks to run the migrated source command `kb-init`.

## Command Template

# /kb-init

Use the new KB scaffold under `Research/{project-slug}/`.

## Run

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/obsidian-project-kb-core/scripts/project_kb.py" bootstrap \
  --cwd "$PWD" \
  --vault-path "$vault_path"
```

If `project` is provided, add:

```bash
--project-name "$project"
```

If `force=true`, add:

```bash
--force
```

## Verify

The scaffold must contain:

```text
Research/{project-slug}/
  00-Hub.md
  01-Plan.md
  02-Index.md
  Sources/*
  Knowledge/
  Experiments/
  Results/Reports/
  Writing/
  Daily/
  Maps/
  Archive/
  _system/
```

It must also keep repo-local `.Codex/project-memory/*` as runtime binding metadata only.
