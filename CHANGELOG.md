# Changes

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
