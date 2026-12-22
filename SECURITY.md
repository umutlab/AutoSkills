# Security

## What the installer touches

`install.py` runs from a local checkout, uses only the Python standard library and never opens a network connection. It writes only the managed paths it lists in `--preview`, refuses linked paths and edited managed blocks, and rolls back handled write errors. `--status` and `--verify` never write.

Optional hooks run a fixed command that prints a constant reminder: `printf` on macOS and Linux, Windows PowerShell with a base64 payload on Windows. Neither needs Python. The command does not read, store or send the prompt. Your host may ask you to trust it before it runs.

## What the Claude Code plugin does

`hooks/register.tsx` runs inside Claude Code. It adds the routing rule and the active mode to the system prompt, draws the mode row, and notes the names of the skills the agent opens for the latest request. It stores only the chosen mode. It never reads files, starts processes, uses the network or keeps the prompt.

## Reporting a problem

Report suspected vulnerabilities privately through **Security → Report a vulnerability** on GitHub, or open a minimal public issue asking for a private contact without technical details. Include the version (`python3 install.py --version`), host, operating system and the smallest reproduction you have.

Only the latest release receives fixes.
