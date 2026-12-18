# AutoSkills

**Just ask. Skills activate automatically.**

AutoSkills gives coding agents a project-level routine for selecting and applying relevant skills. Ask for a landing page with keyboard navigation and metadata. With suitable skills enabled, the agent should combine frontend, accessibility and SEO work, then verify the result. It should leave deployment alone.

## Quick start

Extract the archive. From the AutoSkills directory, run these commands with Python 3.9+ (on Windows, use py instead of python3 if needed). Replace the example path with an existing project root.

```sh
python3 install.py "../my-project" --preview
python3 install.py "../my-project"
```

Review the diff and start a fresh agent session in that project. No Python process stays running. The installer copies the routing instructions into these project files.

| Target flag | Hosts | Files |
| --- | --- | --- |
| --target shared | Codex, Cursor, Antigravity | AGENTS.md |
| --target claude | Claude Code | CLAUDE.md |
| --target all (default) | All four | Both |

Choose shared only if Claude already imports AGENTS.md. Check for overrides, disabled project rules or context limits when the agent misses the instructions. Host behavior varies by version. The agent still needs access to the specialist skills and their tools. AutoSkills cannot force invocation or grant permissions.

Re-run after upgrades to refresh the marked block. Keep custom rules outside the markers. To remove the block, run `python3 install.py "../my-project" --remove`. Empty files may remain. Use UTF-8 files. The installer refuses symlinks and ambiguous markers.

## Standalone skill

For hosts supporting Agent Skills, copy skills/autoskills into a supported skills directory instead of installing the project rules. In this mode the host decides whether to load AutoSkills. Prefer project instructions for routine routing.

## Verify

Run `python3 -B -m unittest -v` for installer checks. See [manual evaluations](EVALS.md) for agent behavior. The four hosts are integration targets pending live validation.

[Codex](https://developers.openai.com/codex/guides/agents-md/) · [Claude Code](https://code.claude.com/docs/en/memory) · [Cursor](https://cursor.com/docs/context/rules) · [Antigravity](https://antigravity.google/docs/rules/)

## Contributing

Include a minimal prompt, host version, available skills, expected selection and observed actions. Remove private data. Add a regression case and run the tests. Keep changes to routing in skills/autoskills/SKILL.md.

MIT © 2026 umutlab
