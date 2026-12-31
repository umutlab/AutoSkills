<p align="center">
  <img src=".claude-plugin/icon.png" alt="AutoSkills logo" width="112">
</p>

<h1 align="center">AutoSkills</h1>

<p align="center"><strong>Your coding agent has the right skills. AutoSkills helps it use them.</strong></p>

<p align="center">
  <a href="https://github.com/umutlab/AutoSkills/actions/workflows/tests.yml"><img src="https://github.com/umutlab/AutoSkills/actions/workflows/tests.yml/badge.svg?branch=main" alt="Test status"></a>
  <a href="https://github.com/umutlab/AutoSkills/releases/latest"><img src="https://img.shields.io/github/v/release/umutlab/AutoSkills" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/umutlab/AutoSkills" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#results">Results</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#updating-and-removing">Updating</a> ·
  <a href="#security-and-privacy">Security</a> ·
  <a href="#contributing">Contributing</a>
</p>

Coding agents often leave installed skills unused unless you name them. AutoSkills is one open-source skill that matches each request to the skills you already have, runs them in order and checks the result. It works with Claude Code, Codex, OpenCode and GitHub Copilot CLI, and has setups for Cursor, Antigravity and Gemini CLI.

**Example.** You ask: *"Is this page ready to go live? Don't change any files."* With accessibility, SEO and deployment skills installed, the agent should run the accessibility and SEO checks, report what blocks the launch, and leave deployment alone.

## Quick start

In Claude Code:

```text
/plugin marketplace add umutlab/AutoSkills
/plugin install autoskills@autoskills
```

Restart Claude Code and give it a task without naming any skills. For another agent, see [Installation](#installation).

## Results

We publish what we measure, including the misses. The samples are small, so read them as a direction, not as rates.

| Question | Model | Before | After |
| --- | --- | --- | --- |
| Did the agent use both skills that fit "Is this page ready to go live?" | Sonnet | 0 of 3 runs | 3 of 3 runs |
| Same question | Haiku | 0 of 3 runs | 4 of 6 runs |
| Lines of code added for three small Python tasks | Sonnet | 36.0 | 24.5 |
| Same tasks | Haiku | 38.0 | 30.2 |

Both columns compare versions of AutoSkills. For the first question, "Before" is the 0.9.0 plugin and "After" adds the built-in routing rule. For the code tasks, "Before" is the 0.8.0 skill and "After" adds the least-code rules. Every code result passed its check. Methods, prompts and known misses are in [EVALS.md](EVALS.md).

## How it works

AutoSkills runs once per request:

1. **Understand and size.** It turns the request into outcomes, limits and checks, and judges how big the work is.
2. **Choose.** It reads the skills that are installed and enabled, gives each requirement its best match and leaves out overlapping ones.
3. **Run in order.** It opens each skill right before the matching work, prerequisites first.
4. **Verify.** It checks the result against the request and reports what ran, what did not and what is still open.

It also sets three habits:

- **Write the least code.** Reuse what the project has, prefer the standard library, add nothing nobody asked for, and keep tests and safety checks.
- **Spend fewer tokens.** Do independent reads and checks in one turn, read only the part that is needed, and never save by skipping a test or a safety check.
- **Finish the project.** When you say the work is done or ask whether it can ship, it looks for security problems, dead code, repetition, unneeded dependencies and slow spots. It ranks the findings and fixes only what you approve.

AutoSkills never installs other skills. It can only choose among the ones your agent already has.

### Modes

| Mode | What it does |
| --- | --- |
| Off | Nothing, until you turn it back on |
| Lite | Chooses and runs skills, works alone and keeps the final check short |
| **Full** (default) | Everything described above |
| Ultra | Runs for every request, questions the request before building, and checks each change independently |

In Claude Code, the plugin adds an **AutoSkills · Off · Lite · Full · Ultra** row above the prompt. It remembers your choice, lists the skills opened for your latest request and marks any that failed to open. In other agents, write "AutoSkills lite" (or off, full, ultra) to switch for the session.

### Task size

The size of the work decides how many skills and helper agents it gets. The numbers are guides, and AutoSkills resizes when the work turns out bigger or simpler than it looked.

| Size | Example | Skills | Helpers |
| --- | --- | --- | --- |
| Trivial | A plain question or a typo | None | None |
| Small | One function with its test, one page review | The closest match | None |
| Medium | A change across several areas, or a security risk | One for each area | At most one, for an independent check |
| Large | Several deliverables that can be finished separately | Those each phase needs | One per independent part, at most three at once |

AutoSkills starts alone and adds a helper only for an independent part big enough to repay briefing it. Helpers do not start further agents, the main agent verifies the combined result, and asking for no delegation always wins. Claude Code may start helpers only when you ask, so for large work add "you may use subagents".

## Installation

If you use more than one agent, install AutoSkills for each one.

| Host | Install | Routes requests automatically | Tested by us |
| --- | --- | --- | --- |
| [Claude Code](#claude-code) | Plugin | Yes, with the plugin alone | Yes, 2.1.358 |
| [Codex CLI](#codex-cli) | Plugin and rule | Only with the [rule](#rule-for-every-project) | Yes, 0.180.0 |
| [OpenCode](#opencode) | Installer | Rule included | Yes, 2.6.7 |
| [GitHub Copilot CLI](#github-copilot-cli) | Plugin | Not measured | Install only |
| [Cursor](#cursor) | Installer | Project rule included | Files only |
| [Antigravity](#antigravity) | Plugin | Add the project rule | Not yet |
| [Gemini CLI](#gemini-cli) | Extension | Loaded in every session | Not yet |
| [Claude web and desktop](#claude-web-and-desktop) | ZIP upload | Not measured | Yes |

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

**Then add the rule.** The plugin alone does not route requests: in our tests Codex never opened AutoSkills on its own without the rule. Paste the [rule](#rule-for-every-project) into `~/.codex/AGENTS.md` for every project, or run the [installer](#project-rules-and-event-reminders) with `--target codex` for one project.

Start a new Codex session and give it a task. To call the skill yourself, start the request with `$autoskills:autoskills`.

If Codex warns `Exceeded skills context budget`, you have more skills than it can list. AutoSkills still opened in our tests with the rule in place, but turning off plugins you do not use makes the right skill easier to find.

### OpenCode

OpenCode reads the same project files as Codex, so use the installer with `--target codex`:

```sh
git clone https://github.com/umutlab/AutoSkills.git
cd AutoSkills
python3 install.py "../my-project" --target codex --preview
python3 install.py "../my-project" --target codex
python3 install.py "../my-project" --target codex --verify
```

On Windows use `py -3` if `python3` is missing. For every project, run `python3 install.py --global --target codex` and paste the [rule](#rule-for-every-project) into `~/.config/opencode/AGENTS.md`. Without that file OpenCode reads `~/.claude/CLAUDE.md` instead, so if you create it, copy over any instructions you want to keep.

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

The installer is a single Python 3.9+ file with no dependencies. Besides the skill, it writes a short managed rule into `AGENTS.md` (Codex, OpenCode, Cursor, Antigravity) or `CLAUDE.md` (Claude Code), so the agent is told to route requests in that project through AutoSkills. The Claude Code plugin already sends the same rule, so with the plugin you do not need it. Run it from a checkout and always preview first:

```sh
python3 install.py "../my-project" --target claude --preview
python3 install.py "../my-project" --target claude
python3 install.py "../my-project" --target claude --verify
```

Use `--target codex` (also for OpenCode), `claude`, `cursor` or `antigravity`, or `all` for both project layouts. If you also installed the plugin, your host may list AutoSkills twice; remove one of the two copies.

### Rule for every project

The installer writes the rule for one project. To route requests in every project, paste it into your agent's global instructions: `~/.codex/AGENTS.md` for Codex, `~/.config/opencode/AGENTS.md` for OpenCode.

```markdown
## AutoSkills
Before working on any request to build, change, fix, review or check
something, invoke the autoskills skill once and follow it. In Claude Code,
call it with the Skill tool. Skip it for a short explanation, a one-line
answer or a trivial edit such as a typo. If the skill is unavailable, match
the request to the available skills yourself and verify the result. Never
recurse into this rule.
```

### Event reminders

Add `--hooks` to all three commands for optional event reminders. Codex and Claude Code receive one on prompt submission, Cursor and Antigravity at session start. The hooks print a fixed reminder, never read or send your prompt and need no Python at run time: macOS and Linux use `printf`, Windows uses the built-in Windows PowerShell. Codex keeps new hooks untrusted until you approve them in `/hooks`. [Setup and removal](INSTALL.md#optional-event-hooks-030)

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
| `hooks/`, `types/` | Mode row and routing rule for the Claude Code plugin |
| `install.py` | Installer for project rules, hooks, status and ZIPs |
| `.claude-plugin/` | Claude Code plugin and marketplace, also read by Copilot CLI |
| `.codex-plugin/`, `.agents/plugins/` | Codex plugin and marketplace |
| `.cursor-plugin/`, `.antigravity-plugin/` | Cursor and Antigravity plugin manifests |
| `gemini-extension.json`, `GEMINI.md` | Gemini CLI extension |
| `INSTALL.md` | Step-by-step guide for agents that install AutoSkills |
| `EVALS.md` | Measurements and manual routing checks |

## Security and privacy

- The skill is plain text. It has no server, account or telemetry of its own.
- The Claude Code plugin stores only your chosen mode, on your machine. It never sends your prompts anywhere.
- The installer uses only the Python standard library, never opens a network connection and shows every change with `--preview`.

See [SECURITY.md](SECURITY.md) for details and for reporting a vulnerability.

## Contributing

Run `python3 -B -m unittest -bv` from the repository root. The suite covers installation, hooks, status, packaging and the plugin manifests. With Git and the Codex CLI available, `python3 tests/codex_probe.py` tests skill and hook discovery without granting hook approval.

Report routing misses with the **Routing report** issue form: host version, prompt, available skills and observed actions, with private data removed. See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and the [changelog](CHANGELOG.md).

Skill documentation: [Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://cursor.com/docs/context/skills) · [Antigravity](https://antigravity.google/docs/skills/)

## Acknowledgements

The least-code rules are inspired by [Ponytail](https://github.com/DietrichGebert/ponytail), and the per-host plugin layout by [Superpowers](https://github.com/obra/superpowers).

## License

[MIT](LICENSE) © 2026 umutlab
