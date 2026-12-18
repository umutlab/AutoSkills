# AutoSkills

Give your agent a task without naming every skill. AutoSkills helps it match the work to the skills it can actually use, follow prerequisites and check the result.

For example, ask for a responsive product page with keyboard navigation and search metadata. With the right skills available, the agent should combine frontend, accessibility and SEO checks and leave deployment alone.

## Install with your agent

Open the project you want to configure and paste this request.

> Install AutoSkills from https://github.com/umutlab/AutoSkills in this project. Follow INSTALL.md for your host, preserve my instructions and verify the result.

> https://github.com/umutlab/AutoSkills deposundaki INSTALL.md dosyasını takip ederek AutoSkills'i bu projeye kur. Mevcut talimatlarımı koru ve kurulumu doğrula.

**Agents handling an installation request:** read [INSTALL.md](INSTALL.md) first. The source checkout and destination project are separate directories.

## Event reminders and subagents

Version 0.3.0 adds optional project hooks. To include them in an agent installation, add **“Enable project hooks for my host and verify them with --hooks.”** A user may need to approve execution. [Setup and removal](INSTALL.md#optional-event-hooks-030)

Codex and Claude Code receive a reminder on prompt submission. Cursor and Antigravity receive one at session start. Project rules apply on each request. Hooks return fixed context and never launch processes beyond the Python handler or delegate by themselves.

| Work | Suggested delegation when permitted |
| --- | --- |
| Small fix, short answer, sequential dependency | Stay solo |
| Tricky change with independent validation | Up to one reviewer |
| Large independent deliverables | Start with two workers, at most three concurrently |

The agent considers complexity, dependencies, expected benefit and host limits. An explicit no-delegation request wins. Where the host requires direct permission, ask for parallel work in your prompt. Workers do not spawn further agents. The coordinator verifies the combined result.

## Manual setup

Use Python 3.9+ and Git. On Windows, replace `python3` with `py -3`. From a directory alongside your project, replace `../my-project` with its actual path and choose a target.

```sh
git clone https://github.com/umutlab/AutoSkills.git
cd AutoSkills
python3 install.py "../my-project" --target codex --preview
python3 install.py "../my-project" --target codex
python3 install.py "../my-project" --target codex --verify
```

| Target | Project skill | Project instructions |
| --- | --- | --- |
| codex, cursor, antigravity or shared | .agents/skills/autoskills/SKILL.md | AGENTS.md |
| claude | .claude/skills/autoskills/SKILL.md | CLAUDE.md |
| all | Both paths | Both files |

Start a fresh agent session in the target project. Ask for a small change and check which workflows were used. Verification checks the installed files. The host controls discovery, invocation and permissions. AutoSkills does not download other skills.

## Other commands

Use the same target and path throughout. Without a path the destination is the current working directory. Auto-detection is best effort. Prefer explicit targets in scripts.

```sh
python3 install.py "../my-project" --auto --preview
python3 install.py "../my-project" --target codex --update
python3 install.py "../my-project" --target codex --uninstall
python3 install.py --global --target claude --preview
python3 install.py --version
```

Use a fresh source checkout for updates. Global mode installs a personal skill only. Project mode also adds a routing rule for each request. See [installation and recovery](INSTALL.md) for differences and migration.

## Validation

Run `python3 -B -m unittest -bv` from the repository root. With Git and the Codex CLI available, run `python3 tests/codex_probe.py` to test skill and hook discovery without granting hook approval. See [evaluations](EVALS.md) for behavior checks and [changes](CHANGELOG.md) for version history.

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://cursor.com/docs/context/skills) · [Antigravity](https://antigravity.google/docs/skills/)

## Contributing

Report the host version, prompt, available skills and observed actions with private data removed. Add a regression case for changes. Edit the source skill under skills/autoskills. Keep generated installations out of this repository.

[MIT](LICENSE) © 2026 umutlab
