---
name: "source-command-kb-promote"
description: "Promote durable content from Daily or source notes into canonical Knowledge, Experiments, Results, Results/Reports, or Writing notes."
---

# source-command-kb-promote

Use this skill when the user asks to run the migrated source command `kb-promote`.

## Command Template

# /kb-promote

Use `obsidian-project-kb-core` to decide whether content should become:
- `Knowledge/`
- `Experiments/`
- `Results/`
- `Results/Reports/`
- `Writing/`

Do not promote raw session noise. Update `_system/registry.md` and `02-Index.md` after promotion.
