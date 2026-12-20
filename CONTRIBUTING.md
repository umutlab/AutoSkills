# Contributing

1. Edit the source skill in `skills/autoskills/SKILL.md`. Keep generated installations out of this repository.
2. After changing hook commands in `install.py`, regenerate `skills/autoskills/references/hooks.md` with `python3 -B -c "import install; open('skills/autoskills/references/hooks.md','w',newline='\n').write(install.hooks_reference())"`. A test fails if it is out of date.
3. Add a regression test for installer changes (`test_install.py`, `test_hooks.py`, `test_status.py`, `test_plugins.py`). For routing behavior, add a manual case to [EVALS.md](EVALS.md).
4. Run `python3 -B -m unittest -bv` from the repository root. The installer must keep working on Python 3.9 without third-party packages.
5. Update [CHANGELOG.md](CHANGELOG.md) for user-visible changes. Releases bump `VERSION` in `install.py` and the `version` fields in `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/` and `gemini-extension.json`; `test_plugins.py` fails if they differ, and the release workflow checks that the tag matches.

## Reporting routing problems

Use the **Routing report** issue form. Give the host version, the exact prompt, the skills the agent could see and the actions it actually took. Remove private data first.

## Releasing

Bump `VERSION` and the changelog, merge to `main`, then publish a GitHub release tagged `vX.Y.Z`. The release workflow runs the tests and attaches `autoskills.zip` for Claude uploads and `autoskills-flat.zip` for marketplaces.
