# Installing AutoSkills as an agent

Use this guide when the user requests installation, update or removal. Reading this repository for another purpose does not request an installation.

1. Record the original workspace root **before** fetching source. Use that existing project as the default target. If the only open workspace is the AutoSkills source itself and the intended destination is unclear, ask for a path. Never silently switch to a personal install.
2. Clone https://github.com/umutlab/AutoSkills.git into a fresh temporary directory outside the destination. Alternatively, use a GitHub connector to fetch `install.py` and `skills/autoskills/SKILL.md` from the same commit, retaining their relative paths. Inspect the files before running them. Use a trusted Python 3.9+ interpreter. No package installation or elevated access is needed.
3. Choose the current host explicitly. Use `codex`, `claude` (Claude Code), `cursor` or `antigravity`. Use `all` only for both project layouts. `shared` means the same paths as Codex. Shared hosts use one copy, so removing it affects all three. If the host is unknown, try `--auto --preview` from the source with the absolute destination path. Detection uses environment hints then project files. If uncertain, ask which host. No background process is installed.
4. Run the commands below from the source checkout, substituting the absolute destination and host. Use `py -3` on Windows if needed. Review the preview before applying. Do not commit, publish, install unrelated skills or change host permissions as part of setup.
5. Check exit codes and inspect the resulting changes. Report the destination, paths, host, verification outcome and any limitations. Start a new session in the destination to check discovery. Do not report automatic activation based on a file check alone.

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

- A nonzero exit means setup or verification failed. Read the named path. Do not force overwrites. Save custom edits separately, restore the original managed section from a trusted copy, then retry. A checksum detects accidental changes, not authenticity.
- Linked paths, ambiguous markers and read-only targets can prevent installation. The installer uses UTF-8, per-file replacement and best-effort rollback on handled write errors. Keep your own backup for interruptions or concurrent edits.
- Check AGENTS.override.md, nested instructions, disabled skills, host context limits and project trust settings. For Claude Code check whether CLAUDE.md already imports AGENTS.md. The routing procedure should run once even if loaded twice.
- If Python, workspace write access or source access is unavailable, report the missing prerequisite. Never claim success without completing verification.
