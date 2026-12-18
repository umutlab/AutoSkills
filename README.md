# AutoSkills

Give your agent a task without naming every skill. AutoSkills helps it match the work to the skills it can actually use, follow prerequisites and check the result.

For example, ask for a responsive product page with keyboard navigation and search metadata. With the right skills available, the agent should combine frontend, accessibility and SEO checks and leave deployment alone.

## Install with your agent

Using Claude web or desktop? [Follow the ZIP upload steps](#claude). For a coding agent with terminal access, open your project and paste this request.

> Install AutoSkills from https://github.com/umutlab/AutoSkills in this project. Follow INSTALL.md for your host, preserve my instructions and verify the result.

> https://github.com/umutlab/AutoSkills deposundaki INSTALL.md dosyasını takip ederek AutoSkills'i bu projeye kur. Mevcut talimatlarımı koru ve kurulumu doğrula.

**Agents handling an installation request:** read [INSTALL.md](INSTALL.md) first. The source checkout and destination project are separate directories.

## Installation by platform

[Claude](#claude) · [Claude Code](#claude-code) · [Antigravity](#antigravity) · [Codex](#codex)

### Claude

For Claude web or desktop, upload the skill folder. No terminal is required.

1. Download [autoskills.zip](https://github.com/umutlab/AutoSkills/releases/latest/download/autoskills.zip) from the latest release. It already contains `autoskills/SKILL.md` at the top level, so do not extract it.
2. Prefer to build it yourself? From a checkout run `python3 install.py --zip autoskills.zip`.
3. With code execution enabled, open [Plugins](https://claude.ai/plugins) → **Add** → **Upload plugin** and select the ZIP. If your sidebar shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**.
4. Confirm the skill is enabled under **Your plugins** or **Skills**. Start a new chat and ask Claude to use AutoSkills on a small task.

This installs the standalone skill. Claude chooses when to use it. The upload adds no project rules or hooks.

### Skill marketplaces

Marketplaces such as Agensi expect `SKILL.md` at the ZIP root. Download [autoskills-flat.zip](https://github.com/umutlab/AutoSkills/releases/latest/download/autoskills-flat.zip) or build it with `python3 install.py --zip autoskills-flat.zip --flat`. Both ZIPs include `references/hooks.md`, so an agent that installed the skill this way can add the Python-free event reminders when the user asks, after showing the change and getting approval. [Claude setup guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

### Prepare the coding tools

For Claude Code, Antigravity or Codex, open a terminal in the **parent directory** of your project. With Git and Python 3.9+ installed, run these commands once.

```sh
git clone https://github.com/umutlab/AutoSkills.git
cd AutoSkills
```

Stay in the AutoSkills checkout. Replace `../my-project` below with your existing project path. On Windows, use `py -3` in place of `python3` if needed. Run the preview first and review the listed changes. To include optional event reminders, add `--hooks` to **all three commands** for your tool.

### Claude Code

Complete [the shared setup](#prepare-the-coding-tools), then run these commands.

```sh
python3 install.py "../my-project" --target claude --preview
python3 install.py "../my-project" --target claude
python3 install.py "../my-project" --target claude --verify
```

Open a fresh Claude Code session in the target project. Type `/autoskills` to check discovery. The installer adds `.claude/skills/autoskills/SKILL.md` and a rule in `CLAUDE.md`. Optional prompt hooks use `.claude/settings.json`.

### Antigravity

Complete [the shared setup](#prepare-the-coding-tools), then run these commands.

```sh
python3 install.py "../my-project" --target antigravity --preview
python3 install.py "../my-project" --target antigravity
python3 install.py "../my-project" --target antigravity --verify
```

Reopen the target workspace and start a new conversation. Check that `autoskills` appears in the available skills. The installer adds `.agents/skills/autoskills/SKILL.md` and a rule in `AGENTS.md`. Optional session-start hooks use `.agents/hooks.json`.

### Codex

Complete [the shared setup](#prepare-the-coding-tools), then run these commands.

```sh
python3 install.py "../my-project" --target codex --preview
python3 install.py "../my-project" --target codex
python3 install.py "../my-project" --target codex --verify
```

Start Codex in the target project. In the CLI, run `/skills` and look for `autoskills`. The installer adds `.agents/skills/autoskills/SKILL.md` and a rule in `AGENTS.md`. If you enabled prompt hooks, open `/hooks` to review the command from `.codex/hooks.json` and decide whether to trust it.

### Check automatic selection

Ask for a task without naming any skills, such as “Review this page for keyboard accessibility and missing SEO metadata.” Check the agent's activity for the workflows it actually used. `--verify` checks files only. AutoSkills can select only skills already available to the agent.

For Cursor use `--target cursor`. For both project layouts use `--target all`. See [INSTALL.md](INSTALL.md) for shared paths, updates and removal.

## Event reminders and subagents

Version 0.3.0 adds optional project hooks. To include them in an agent installation, add **“Enable project hooks for my host and verify them with --hooks.”** A user may need to approve execution. [Setup and removal](INSTALL.md#optional-event-hooks-030)

Codex and Claude Code receive a reminder on prompt submission. Cursor and Antigravity receive one at session start. Project rules apply on each request. Hooks return fixed context and never delegate by themselves. Since 0.5.0 they need no Python at run time: macOS and Linux use `printf`, Windows uses the built-in Windows PowerShell, so the same command works whether the host runs cmd, PowerShell or Git Bash. Updating an older installation replaces its Python hooks.

| Work | Suggested delegation when permitted |
| --- | --- |
| Small fix, short answer, sequential dependency | Stay solo |
| Tricky change with independent validation | Up to one reviewer |
| Large independent deliverables | Start with two workers, at most three concurrently |

The agent considers complexity, dependencies, expected benefit and host limits. An explicit no-delegation request wins. Where the host requires direct permission, ask for parallel work in your prompt. Workers do not spawn further agents. The coordinator verifies the combined result.

## Other commands

Use the same target and path throughout. Without a path the destination is the current working directory. Auto-detection is best effort. Prefer explicit targets in scripts.

```sh
python3 install.py "../my-project" --auto --preview
python3 install.py "../my-project" --target codex --update
python3 install.py "../my-project" --target codex --uninstall
python3 install.py "../my-project" --status
python3 install.py --global --target claude --preview
python3 install.py --zip autoskills.zip
python3 install.py --zip autoskills-flat.zip --flat
python3 install.py --version
```

`--status` lists every managed path as `absent`, `not installed`, `current`, `outdated` or `error` without writing anything. Use it before an update or when a host does not pick up the skill. `--global --status` checks the personal skill folders.

Use a fresh source checkout for updates. Global mode installs a personal skill only. Project mode also adds a routing rule for each request. See [installation and recovery](INSTALL.md) for differences and migration.

## Validation

Run `python3 -B -m unittest -bv` from the repository root. The suite covers installation, hooks, status and packaging. With Git and the Codex CLI available, run `python3 tests/codex_probe.py` to test skill and hook discovery without granting hook approval. See [evaluations](EVALS.md) for behavior checks and [changes](CHANGELOG.md) for version history.

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://cursor.com/docs/context/skills) · [Antigravity](https://antigravity.google/docs/skills/)

## Contributing

Report routing misses with the **Routing report** issue form: host version, prompt, available skills and observed actions, with private data removed. See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and releases and [SECURITY.md](SECURITY.md) for what the installer touches.

[MIT](LICENSE) © 2026 umutlab
