# TokenBrain

Build a reviewable file-selection plan for a coding-agent task. TokenBrain ranks candidate paths by query relevance and fits them under an explicit character-based estimate while skipping common private, credential, binary, and generated paths.

## Quick start

```bash
npx skills add ahmedalihussein23/token-brain-skill
python3 scripts/token_brain.py plan examples/sample_project --query "context budget" --budget 1800
```

Python 3.10+; standard library only. Use the printed selection as a shortlist, then manually confirm task-critical dependencies.

## Examples and safety

The fixture under `examples/sample_project/` includes a README, a source module, and a unit test. Reports contain relative paths and size/relevance metadata—not source lines. `.env`, common credential filenames, `private/`, data directories, symlinks, binary files, and files over 256 KiB are excluded.

## Compatibility

| Target | Status |
|---|---|
| Agent Skills format | Metadata validated locally |
| skills CLI | Public Skills CLI install tested for Codex file placement; runtime behavior inside a live agent was not tested. |
| Codex / Claude Code / Cursor / Copilot / Gemini CLI | Portable skill instructions; runtimes not individually tested |
| Context CLI | Unit tests exercise selection, limits, exclusions, symlinks, and privacy output |

## Competitive position

Caveman publicly focuses on reversible text/tool-output compression and a local proxy. TokenBrain takes a different route: it ranks which local files to inspect before context is assembled, without rewriting code or compressing prose. The character/4 estimate is not a model tokenizer and no token reduction is claimed. No accuracy or cost benchmark against Caveman has been run.

## Tests and limitations

```bash
python3 -m unittest discover -s tests -v
```

The scanner does not parse `.gitignore`, understand every secret format, identify all semantic dependencies, or prove actual model-token usage. Review selections before relying on them.

MIT licensed; no data leaves the machine.
