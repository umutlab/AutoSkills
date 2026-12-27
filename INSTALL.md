# Installing AutoSkills as an agent

Use this guide when the user requests installation, update or removal. Reading this repository for another purpose does not request an installation.

If the host has a plugin manager and the user did not ask for project rules, prefer the native plugin command listed in the README for that host, such as `claude plugin install autoskills@autoskills` after adding the `umutlab/AutoSkills` marketplace. In Claude Code the plugin also sends the routing rule. On other hosts a plugin adds the skill only. Use the installer below when the user wants every request in a project routed through AutoSkills on those hosts, wants event hooks, or the host has no plugin support.

1. Record the original workspace root **before** fetching source. Use that existing project as the default target. If the only open workspace is the AutoSkills source itself and the intended destination is unclear, ask for a path. Never silently switch to a personal install.
2. Clone https://github.com/umutlab/AutoSkills.git into a fresh temporary directory outside the destination. Alternatively, use a GitHub connector to fetch `install.py` and `skills/autoskills/SKILL.md` from the same commit, retaining their relative paths. Inspect the files before running them. Use a trusted Python 3.9+ interpreter. No package installation or elevated access is needed.
3. Choose the current host explicitly. Use `codex` (also for OpenCode), `claude` (Claude Code), `cursor` or `antigravity`. Use `all` only for both project layouts. `shared` means the same paths as Codex. Shared hosts use one copy, so removing it affects all three. If the host is unknown, try `--auto --preview` from the source with the absolute destination path. Detection uses environment hints then project files. If uncertain, ask which host. No background process is installed.
4. Run the commands below from the source checkout, substituting the absolute destination and host. Use `py -3` on Windows if needed. Review the preview before applying. Do not commit, publish, install unrelated skills or change host permissions as part of setup.
5. Check exit codes and inspect the resulting changes. `--status` (0.4.0+) prints the state of every managed path without writing. Report the destination, paths, host, verification outcome and any limitations. Start a new session in the destination to check discovery. Do not report automatic activation based on a file check alone.

```sh
python3 install.py "/absolute/path/to/project" --target codex --preview
python3 install.py "/absolute/path/to/project" --target codex
python3 install.py "/absolute/path/to/project" --target codex --verify
```

## Personal scope

Only on explicit request, omit the project path and use `--global --target HOST` for all three commands. This installs the skill under the user's home in `.agents/skills/autoskills` for Codex, Cursor and compatible Antigravity hosts, or `.claude/skills/autoskills` for Claude Code. Global mode leaves instruction files untouched. For consistent per-request guidance prefer project scope. Avoid duplicate global and local installations. Remote hosts may require a project checkout or separate synchronization.

## Update, migration and removal

Fetch a new checkout and repeat the preview and apply commands with `--update` appended. Then run the original verification command. Updates use the local source. They never fetch remote code. The original unversioned installer used both layouts by default. Use `--target all --update` to migrate both original rule blocks, or select just the host in use. Existing unmodified legacy blocks are recognized by checksum. Legacy removal can leave an empty instruction file because the original installer did not record whether that file existed.

To remove, append `--uninstall` to preview and apply. The alias `--remove` also works. Repeat the removal preview and check that no file operations remain. Empty directories may remain. Keep custom text outside the marked block. For a manual skill copy, move it aside before switching to the managed installer.

## Troubleshooting

- Run `python3 install.py "/absolute/path/to/project" --status` first. `outdated` means an update is available, `error` names the file that blocks installation.
- A nonzero exit means setup or verification failed. Read the named path. Do not force overwrites. Save custom edits separately, restore the original managed section from a trusted copy, then retry. A checksum detects accidental changes, not authenticity.
- Linked paths, ambiguous markers and read-only targets can prevent installation. The installer uses UTF-8, per-file replacement and best-effort rollback on handled write errors. Keep your own backup for interruptions or concurrent edits.
- Check AGENTS.override.md, nested instructions, disabled skills, host context limits and project trust settings. For Claude Code check whether CLAUDE.md already imports AGENTS.md. The routing procedure should run once even if loaded twice.
- If Python, workspace write access or source access is unavailable, report the missing prerequisite. Never claim success without completing verification.

## Optional event hooks (0.3.0+)

Without a source checkout, for example after a ZIP or marketplace install, `references/hooks.md` in the skill folder lists the exact handler for each host and operating system. Show the user the change and ask before writing it.


Use hooks when the user requests automatic event reminders or a hook-enabled install. Project rules still work without hooks. From a reviewed checkout, use the same named target for all steps.

```sh
python3 install.py "/absolute/project" --target codex --hooks --preview
python3 install.py "/absolute/project" --target codex --hooks
python3 install.py "/absolute/project" --target codex --hooks --verify
```

Replace codex with claude, cursor or antigravity. Use all only to configure every host. Global and shared installs cannot add hooks. Run the same commands on an existing project to upgrade, including --hooks on future updates and verifications.

| Host | Project configuration | Reminder |
| --- | --- | --- |
| Codex | .codex/hooks.json | UserPromptSubmit |
| Claude Code | .claude/settings.json | UserPromptSubmit |
| Cursor | .cursor/hooks.json | sessionStart |
| Antigravity | .agents/hooks.json | SessionStart |

The command prints a fixed JSON reminder without Python: `printf` on macOS and Linux, Windows PowerShell on Windows. The Windows command runs the same from cmd, PowerShell or Git Bash. It never reads, stores or sends the prompt. Re-run installation after switching operating systems. Updating a 0.3 or 0.4 installation with `--hooks --update` replaces its Python handlers, and removal still recognizes them. Review shared configuration before committing. The installer merges strict JSON, may reformat it, and refuses duplicate keys, unsupported layouts and recognizable edited handlers. Back up local settings before upgrading.

Open a fresh trusted workspace. In Codex, use /hooks to review the command and decide whether to trust it. Other clients may also require a reload or approval. Do not bypass trust. Verification checks file contents only. Inspect the host's hook log for actual invocation. If a host blocks the hook, project instructions remain available.

Uninstall also removes recognized event handlers. Codex, Cursor and Antigravity share one skill and rule, so removing any of these removes all three managed hooks in that project. To switch back to rules only, uninstall then reinstall without --hooks. Other settings and unrelated handlers remain. Empty directories may remain.
