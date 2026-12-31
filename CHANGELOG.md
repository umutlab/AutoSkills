# Changes

## 0.11.0 · 2026-12-31

- Size each task as trivial, small, medium or large, and let the size decide how many skills and helper agents it gets. Trivial work uses no skill at all.
- Leave out skills that overlap, belong to another stack or are already open, but never the only match for a requirement. If nothing matches a real task, the agent says so.
- Start helpers only for independent parts big enough to repay them. When the host starts agents only on request, the agent says that large work can be split.
- Add rules for spending fewer tokens.
- Run the `--global` argument test in a temporary home folder, so that a broken check cannot install into the real one.
- In Claude Code, the row lists a skill only after it opened and marks one that did not as failed.
- Measured in [EVALS.md](EVALS.md#task-size), including where it did not help.

## 0.10.2 · 2026-12-27

- The skill no longer lets the agent skip a matching skill because a review or a small code change looks easy. On "add a function and a small test", Claude Code opened a test skill in 4 of 4 runs, against 0 of 6 before. Measured in [EVALS.md](EVALS.md#small-tasks).

## 0.10.1 · 2026-12-27

- Document OpenCode, tested with 2.6.7, and state that Codex needs the routing rule besides the plugin. Add the rule to the README for use in every project.
- Attach `SKILL.md` to each release next to the ZIPs.

## 0.10.0 · 2026-12-22

- The Claude Code plugin now sends the routing rule itself, so requests are routed without a rule in `CLAUDE.md`. In our tests AutoSkills opened on its own in 6 of 6 task runs on Haiku, against 1 of 6 with 0.9.0, and stayed closed for a one-sentence question. Turn it off with the **Off** mode.
- "Finish the project" starts with the installed skills before its own list, limits the scan to the page or feature the question is about, and never prints secrets it finds.
- Rewrite the README around a quick start, results and a host table. Add a security and privacy section, acknowledgements and a code of conduct.

## 0.9.0 · 2026-12-21

- Add "Write the least code" to the skill: when the work is code, solve it with the least new code, reuse the project and the standard library, and keep tests and safety checks. Bug fixes reproduce first and fix the cause in shared code; reviews also point out code that can go; deliberate shortcuts get a comment naming their limit. When choosing skills for code, prefer one made for the language or kind of change. Measured in [EVALS.md](EVALS.md#least-code-measurements).
- Add "Finish the project": when the user says the project is done, asks whether it is ready to release, or asks for an optimization or security pass, the agent scans the whole project for security problems, dead code, repetition, unused or replaceable dependencies and slow spots, reports them ranked by impact and applies only approved fixes, rerunning tests after each.
- Lite mode now follows "Write the least code"; Ultra mode questions the request before building.
- The Claude Code row lists the skills the agent opened for the latest request.
- Add a plugin icon.

## 0.8.0 · 2026-12-21

- Add modes: Off, Lite, Full (the default) and Ultra. In Claude Code the plugin draws an **AutoSkills · Off · Lite · Full · Ultra** row above the prompt, keeps the choice across sessions and passes the active mode to the agent. In other agents, write "AutoSkills lite" (or off, full, ultra) to switch for the session.

## 0.7.0 · 2026-12-20

- Rewrite the project rule as a direct instruction: before a request to build, change, fix, review or check something, invoke the `autoskills` skill once, with the Skill tool in Claude Code, and skip it for short answers. The old wording ("consult the enabled autoskills skill") was not followed in our Claude Code tests. `--update` replaces rule blocks written by earlier versions.
- Rewrite `SKILL.md` in plainer language: a description that says what the skill does and when, a line that tells delegated workers to skip it, a one-line `Skills:` note when skills are selected, implied requirements in step 3, and a worked example.
- Record before and after measurements in [EVALS.md](EVALS.md#070-measurements). The README now says that a plugin-only install was rarely picked up on its own and recommends the project rule for automatic routing.

## 0.6.0 · 2026-12-20

- Install as a native plugin. The repository now carries plugin manifests for Claude Code (`.claude-plugin`), Codex (`.codex-plugin` and `.agents/plugins`), Cursor and Antigravity, and a Gemini CLI extension. Claude Code, Codex and GitHub Copilot CLI install it with two commands from the `umutlab/AutoSkills` marketplace, without Python.
- Reorganize the README by host, with a contents list, per-host install, update and removal commands, and a note of which hosts we have tested.
- Add tests that every manifest parses, names `autoskills`, matches the installer version and points at the real skill.

## 0.5.0 · 2026-12-18

- Event hooks no longer need Python at run time. macOS and Linux print the reminder with `printf`; Windows uses built-in Windows PowerShell with a base64 payload, so the command works whether the host runs it in cmd, PowerShell or Git Bash. `--hooks --update` replaces 0.3 and 0.4 Python handlers and removal still recognizes them.
- Add `--flat` for `--zip` to put `SKILL.md` at the ZIP root, as skill marketplaces such as Agensi expect. Releases attach `autoskills-flat.zip` next to `autoskills.zip`.
- Ship `references/hooks.md` and `LICENSE` inside both ZIPs. The skill tells the agent to use the reference only when the user asks for reminders, and to ask before writing.
- Remove a partially written ZIP when packaging fails.

## 0.4.0 · 2026-12-18

- Add `--status`, a read-only report of every managed skill, rule and hook path as absent, not installed, current, outdated or error. `--global --status` checks personal skill folders.
- Add `--zip FILE` to build a reproducible Claude upload ZIP with `autoskills/SKILL.md` at the top level. Releases attach `autoskills.zip` automatically, so Claude web and desktop users no longer repackage the folder by hand.
- Fix a test that failed when the suite itself ran inside Claude Code or another agent, because inherited host variables leaked into detection.
- Test Python 3.14 in CI and build the ZIP on every platform.
- Add contributing and security guides, issue forms for routing reports and installer problems, and a pull request checklist.

## 0.3.0 · 2026-12-18

- Add optional project hooks for prompt submission in Codex and Claude Code and session start in Cursor and Antigravity.
- Add task-size and dependency guidance for bounded native delegation, solo fallback and independent review.
- Verify hook JSON, handler output, coexistence, cleanup and Codex hook discovery.

## 0.2.0 · 2026-12-18

- Install a discoverable skill and a small project rule. Add explicit host targets, best-effort detection and personal skill installation.
- Default to host detection instead of modifying both instruction files. Use --target all to select both explicitly.
- Add preview, verification, local updates, removal, legacy migration, edit protection and rollback on handled write errors.
- Add an agent installation guide, regression tests and an isolated Codex discovery probe.

## Initial unversioned snapshot

- Project instruction blocks, manual skill copying and four installer tests.
