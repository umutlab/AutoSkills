# AutoSkills

Give your agent a task without naming every skill. AutoSkills helps it match the work to the skills it can actually use, follow prerequisites and check the result.

For example, ask for a responsive product page with keyboard navigation and search metadata. With the right skills available, the agent should combine frontend, accessibility and SEO checks and leave deployment alone.

## Table of contents

- [How it works](#how-it-works)
- [Installation](#installation)
  - [Claude Code](#claude-code)
  - [Codex CLI](#codex-cli)
  - [GitHub Copilot CLI](#github-copilot-cli)
  - [Antigravity](#antigravity)
  - [Gemini CLI](#gemini-cli)
  - [Cursor](#cursor)
  - [Claude web and desktop](#claude-web-and-desktop)
  - [Skill marketplaces](#skill-marketplaces)
  - [Any agent: ask it to install](#any-agent-ask-it-to-install)
- [Project rules and event reminders](#project-rules-and-event-reminders)
- [Check that it works](#check-that-it-works)
- [Updating and removing](#updating-and-removing)
- [What's inside](#whats-inside)
- [Contributing](#contributing)

## How it works

AutoSkills is one skill, `autoskills`, that runs once per request:

1. It turns the request into outcomes, constraints, exclusions and acceptance checks.
2. It reads the names and descriptions of the skills that are installed and enabled, and picks the ones that cover the work. A simple question may need none.
3. It opens each chosen skill before the matching work and runs prerequisites first.
4. It decides whether the task is worth delegating: small work stays solo, large independent work may use two or three workers when the host allows it.
5. It checks the result against the request and reports what actually ran and what is still open.

AutoSkills never installs other skills. It can only choose among the ones your agent already has.

When the work is code, AutoSkills also tells the agent to write the least code that fully solves it: reuse what the project has, prefer the standard library, add nothing nobody asked for, and keep tests and safety checks. In our tests this cut added code by a fifth to a third, with every result still correct ([measurements](EVALS.md#least-code-measurements)).

When you say the project is done or ask whether it is ready to release, AutoSkills scans the whole project once more: security problems, dead code, repeated code, unused or replaceable dependencies and slow spots. It reports them ranked by impact and fixes only what you approve, rerunning the tests after each fix.

### Modes

| Mode | What it does |
| --- | --- |
| Off | AutoSkills does nothing until you turn it back on |
| Lite | Chooses and runs skills, but works alone and keeps the final check short |
| Full | Everything above. The default |
| Ultra | Runs for every request, short questions included, and checks each change independently |

In Claude Code, the plugin adds an **AutoSkills · Off · Lite · Full · Ultra** row above the prompt, and your choice is kept for later sessions. The row also lists the skills the agent opened for your latest request. In other agents, and in Claude Code without the plugin, write "AutoSkills lite" (or off, full, ultra) and the agent keeps it for the session.

## Installation

Installation differs by host. If you use more than one, install AutoSkills for each one.

A plugin or extension install adds the skill, and the agent decides when to use it. In our Claude Code tests, the agent never chose AutoSkills on its own after a plugin-only install. For automatic routing, also add the [project rule](#project-rules-and-event-reminders): it is what made the agent use AutoSkills in our [measurements](EVALS.md#070-measurements).

| Host | Install | Tested by us |
| --- | --- | --- |
| Claude Code | Plugin marketplace | Yes, 2.1.341 |
| Codex CLI | Plugin marketplace | Yes, 0.177.4 |
| GitHub Copilot CLI | Plugin marketplace | Yes |
| Antigravity | `agy plugin install` | Not yet |
| Gemini CLI | `gemini extensions install` | Not yet |
| Cursor | Installer | Files only |
| Claude web and desktop | ZIP upload | Yes |

### Claude Code

Register this repository as a marketplace and install the plugin:

```text
/plugin marketplace add umutlab/AutoSkills
/plugin install autoskills@autoskills
```

From a terminal, the same works with `claude plugin marketplace add umutlab/AutoSkills` and `claude plugin install autoskills@autoskills`. Restart Claude Code, then type `/autoskills` to check that the skill is found.

### Codex CLI

```sh
codex plugin marketplace add umutlab/AutoSkills
codex plugin add autoskills@autoskills
```

Start a new Codex session and run `/skills` to look for `autoskills`.

### GitHub Copilot CLI

```sh
copilot plugin marketplace add umutlab/AutoSkills
copilot plugin install autoskills@autoskills
```

Run `copilot plugin list` and check that `autoskills@autoskills` is enabled.

### Antigravity

```sh
agy plugin install https://github.com/umutlab/AutoSkills
```

Reinstall with the same command to update. Start a new conversation and check that `autoskills` appears in the available skills. We have not tested this command ourselves yet; if it fails, use the [installer](#any-agent-ask-it-to-install) with `--target antigravity` and [open an issue](https://github.com/umutlab/AutoSkills/issues).

### Gemini CLI

```sh
gemini extensions install https://github.com/umutlab/AutoSkills
```

Update later with `gemini extensions update autoskills`. The extension loads the skill as context in every session. Not yet tested by us.

### Cursor

The repository ships a Cursor plugin manifest, but AutoSkills is not in the Cursor marketplace yet. Use the installer from a checkout:

```sh
git clone https://github.com/umutlab/AutoSkills.git
cd AutoSkills
python3 install.py "../my-project" --target cursor --preview
python3 install.py "../my-project" --target cursor
python3 install.py "../my-project" --target cursor --verify
```

Replace `../my-project` with your project path. On Windows use `py -3` if `python3` is missing. The installer adds `.agents/skills/autoskills/SKILL.md` and a rule in `AGENTS.md`.

### Claude web and desktop

No terminal is needed.

1. Download [autoskills.zip](https://github.com/umutlab/AutoSkills/releases/latest/download/autoskills.zip) from the latest release. It already contains `autoskills/SKILL.md` at the top level, so do not extract it.
2. With code execution enabled, open [Plugins](https://claude.ai/plugins) → **Add** → **Upload plugin** and select the ZIP. If your sidebar shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**.
3. Confirm the skill is enabled, start a new chat and ask Claude to use AutoSkills on a small task.

To build the ZIP yourself, run `python3 install.py --zip autoskills.zip` from a checkout. [Claude setup guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

### Skill marketplaces

Marketplaces such as Agensi expect `SKILL.md` at the ZIP root. Download [autoskills-flat.zip](https://github.com/umutlab/AutoSkills/releases/latest/download/autoskills-flat.zip) or build it with `python3 install.py --zip autoskills-flat.zip --flat`. AutoSkills is also listed for free on Agensi.

### Any agent: ask it to install

For any coding agent with terminal access, including the ones above, open your project and paste:

> Install AutoSkills from https://github.com/umutlab/AutoSkills in this project. Follow INSTALL.md for your host, preserve my instructions and verify the result.

> https://github.com/umutlab/AutoSkills deposundaki INSTALL.md dosyasını takip ederek AutoSkills'i bu projeye kur. Mevcut talimatlarımı koru ve kurulumu doğrula.

**Agents handling an installation request:** read [INSTALL.md](INSTALL.md) first. The source checkout and the destination project are separate directories.

## Project rules and event reminders

The installer is a single Python 3.9+ file with no dependencies. Besides the skill, it writes a short managed rule into `AGENTS.md` (Codex, Cursor, Antigravity) or `CLAUDE.md` (Claude Code), so every request in that project goes through AutoSkills. Run it from a checkout and always preview first:

```sh
python3 install.py "../my-project" --target claude --preview
python3 install.py "../my-project" --target claude
python3 install.py "../my-project" --target claude --verify
```

Use `--target codex`, `claude`, `cursor` or `antigravity`, or `all` for both project layouts. If you also installed the plugin, your host may list AutoSkills twice; remove one of the two copies.

Add `--hooks` to all three commands for optional event reminders. Codex and Claude Code receive one on prompt submission, Cursor and Antigravity at session start. The hooks print a fixed reminder, never read or send your prompt and need no Python at run time: macOS and Linux use `printf`, Windows uses the built-in Windows PowerShell. Codex keeps new hooks untrusted until you approve them in `/hooks`. [Setup and removal](INSTALL.md#optional-event-hooks-030)

| Work | Suggested delegation when permitted |
| --- | --- |
| Small fix, short answer, sequential dependency | Stay solo |
| Tricky change with independent validation | Up to one reviewer |
| Large independent deliverables | Start with two workers, at most three concurrently |

An explicit no-delegation request wins. Workers do not spawn further agents, and the coordinator verifies the combined result.

## Check that it works

Start a fresh session and ask for a task without naming any skills, such as “Review this page for keyboard accessibility and missing SEO metadata.” Check the agent's activity for the workflows it actually used. `--verify` and `--status` check files only; they cannot prove that the agent chose a skill.

## Updating and removing

| Install | Update | Remove |
| --- | --- | --- |
| Claude Code plugin | `claude plugin update autoskills@autoskills` | `claude plugin uninstall autoskills@autoskills` |
| Codex plugin | `codex plugin marketplace upgrade autoskills` | `codex plugin remove autoskills@autoskills` |
| Copilot CLI plugin | `copilot plugin update autoskills@autoskills` | `copilot plugin uninstall autoskills@autoskills` |
| Gemini CLI | `gemini extensions update autoskills` | `gemini extensions uninstall autoskills` |
| Installer | Fresh checkout, then add `--update` | Add `--uninstall` |
| ZIP upload | Upload the new ZIP | Delete the skill in Claude |

Other installer commands:

```sh
python3 install.py "../my-project" --status
python3 install.py "../my-project" --auto --preview
python3 install.py --global --target claude --preview
python3 install.py --version
```

`--status` lists every managed path as `absent`, `not installed`, `current`, `outdated` or `error` without writing anything. `--global` installs a personal skill without project rules. See [INSTALL.md](INSTALL.md) for migration and troubleshooting.

## What's inside

| Path | Purpose |
| --- | --- |
| `skills/autoskills/SKILL.md` | The routing skill |
| `skills/autoskills/references/hooks.md` | Exact hook handlers, used only when you ask for reminders |
| `install.py` | Installer for project rules, hooks, status and ZIPs |
| `.claude-plugin/` | Claude Code plugin and marketplace, also read by Copilot CLI |
| `.codex-plugin/`, `.agents/plugins/` | Codex plugin and marketplace |
| `.cursor-plugin/`, `.antigravity-plugin/` | Cursor and Antigravity plugin manifests |
| `gemini-extension.json`, `GEMINI.md` | Gemini CLI extension |
| `INSTALL.md` | Step-by-step guide for agents that install AutoSkills |
| `EVALS.md` | Manual routing checks |

## Contributing

Run `python3 -B -m unittest -bv` from the repository root. The suite covers installation, hooks, status, packaging and the plugin manifests. With Git and the Codex CLI available, `python3 tests/codex_probe.py` tests skill and hook discovery without granting hook approval.

Report routing misses with the **Routing report** issue form: host version, prompt, available skills and observed actions, with private data removed. See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [evaluations](EVALS.md) and [changes](CHANGELOG.md).

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://cursor.com/docs/context/skills) · [Antigravity](https://antigravity.google/docs/skills/)

[MIT](LICENSE) © 2026 umutlab
