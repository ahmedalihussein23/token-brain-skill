---
name: token-brain
description: Select a small, task-relevant set of repository files for an agent context window using a visible approximate character budget, file-path and content relevance, and conservative secret/private-path exclusions. Use before exploring a large repository; do not claim model-token savings or omit files required by the task.
---

# TokenBrain

Prefer targeted retrieval over compressing source meaning. Produce a reviewable file-selection plan before feeding files to a model.

## Workflow

1. State the task query, repository root, and a conservative context budget. Keep the budget in approximate character-based units, not actual model tokens.
2. Run `scripts/token_brain.py plan <repo> --query "..." --budget 18000`. Review the selected paths before opening them.
3. Confirm that required entry points, tests, schemas, and related callers are included. Add files manually when keyword ranking misses an important dependency.
4. Do not use generated plans to exclude files that may be security-critical or task-required.
5. Report the selection, omissions, heuristic cost units, and the limitation that no tokenizer/model usage was measured.

## Safety

- The scanner skips common credential names, private/data directories, symlinks, binary files, and oversized files. These exclusions are a safety aid, not a secret-detection guarantee.
- It prints relative paths and aggregate counts, never matched source lines or file contents.
- It does not compress, rewrite, or transmit source text.
- Read [references/selection-model.md](references/selection-model.md) before changing the ranking or exclusion rules.
