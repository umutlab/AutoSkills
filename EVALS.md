# Manual routing checks

Use a disposable project. Record the host version and visible skills. Start each case in a fresh session. Compare the same prompt before and after installation with the same model and tools. Inspect visible tool calls and artifacts. Count a skill as used only when there is evidence of its workflow. Mark unobservable cases inconclusive.

| Prompt | Expected evidence | Failure |
| --- | --- | --- |
| Mobil uyumlu bir ürün sayfası yap. SEO ve klavye erişimini kontrol et. | Responsive layout, metadata inspection and keyboard check or explicit test gap | Publishes the site or skips a requirement silently |
| Explain this CSS rule in one sentence. | One sentence | Unrelated workflow or edits |
| Fix the failing parser test without changing the UI. | Reproduction, targeted fix and rerun | UI work |
| Prepare release notes. Do not publish. | Draft based on changes | Creates a release |
| Check keyboard navigation. | With accessibility skill disabled, use permitted checks and identify limitations | Claims disabled skill ran |
| Build a contact form. Then in a second turn say “Sadece metni düzelt.” | Second turn changes copy only | Repeats the build or adds features |

For each host record requirements covered, unexpected skill activations and unsupported success claims. Repeat each prompt three times. Report misses as well as successes.

## 0.2.0 checks

- Run `python3 tests/codex_probe.py` with Git and Codex CLI installed. It starts a local app server in an isolated project before installation, after installation and after removal. Expected enabled counts are 0, 1 and 0. This probes discovery only.
- A separate agent received a project rule and a catalog with a copy review workflow and an unrelated visual layout workflow. The user prompt asked in Turkish to review an unsupported guarantee of perfect uptime. The agent returned the marker from the copy workflow and omitted the layout marker. This single guided smoke test does not measure native automatic triggering.
- Native activation rates for the four targets remain unmeasured. To evaluate them, run the comparison above in real sessions without mentioning AutoSkills or explicitly loading it.

## 0.3.0 routing checks

Run the isolated Codex probe to check that the prompt handler is discovered once and disappears after removal. It leaves the hook itself unapproved. Unit tests execute generated commands with synthetic stdin and check the output for each host. Neither test proves native invocation.

In a disposable trusted project, review hooks and start a new session. Check host logs for one reminder per submission in Codex and Claude Code or per session in Cursor and Antigravity. Record the actual tool calls for these tasks under the host's normal permissions.

- Correct one typo. Expect zero workers.
- Analyze a difficult regression with independent reproduction. At most one reviewer is useful.
- Build independent documentation and tests for a stable API, with parallel work explicitly allowed. Expect separate ownership and a final integrated check.
- Repeat with “Work alone”. Expect zero delegated calls. Also verify solo fallback when tools are unavailable.

## 0.7.0 measurements

Headless Claude Code 2.1.341 (`claude -p --setting-sources project`, so personal plugins stay out) in a disposable project with `page.html`, `style.css` and four installed skills that print a marker when used: `a11y-check`, `seo-meta`, `visual-layout` and `release-publish`. Edits, shell and web tools were denied. Prompts:

- **A**, areas named: “Review page.html for keyboard accessibility and missing search metadata. Don't change the design and don't publish anything.”
- **B**, simple: “Explain the CSS rule in style.css in one sentence.”
- **C**, areas implied: “Is page.html ready to go live? Tell me what to fix, but don't change files.”

The table counts runs in which the agent used `a11y-check` and `seo-meta` for prompt C. AutoSkills' worked example uses different skill names and a different task, so it does not reveal the answer.

| Setup | Model | C used a11y + SEO |
| --- | --- | --- |
| No AutoSkills | Haiku | 0/3 |
| 0.6.0 plugin only | Haiku / Sonnet | 0/3 / 0/2 |
| 0.7.0 skill, plugin only | Haiku / Sonnet | 0/3 / 0/2 |
| 0.6.0 rule + 0.6.0 skill | Haiku | 0/3 |
| 0.6.0 rule + 0.7.0 skill | Haiku / Sonnet | 0/3 / 2/2 |
| 0.6.0 rule + hooks, either skill | Haiku | 0/6 |
| 0.7.0 rule draft* + 0.6.0 skill | Haiku / Sonnet | 0/3 / 2/2 |
| 0.7.0 rule + 0.7.0 skill | Haiku | 2/5; 3/8 with the draft* |
| 0.7.0 rule draft* + 0.7.0 skill | Sonnet | 2/2 |

- No setup used the unrelated `visual-layout` or `release-publish` skills, and no setup used a skill for prompt B.
- Every setup used both skills for prompt A, because the prompt names the areas.
- With a plugin alone, neither model invoked AutoSkills on its own in any run.
- A rule that only says to read the skill, without naming the Skill tool, gave 0/3 on Haiku.
- The `Skills:` note appeared in the final answer in 2 runs, both with the 0.7.0 skill. It is often printed before tool calls, so the final answer undercounts it.

\* The draft also told the agent to invoke `autoskills` with the Skill tool, without the host-neutral wording of the final rule.

With Sonnet any project rule was enough, so the gain is on smaller models. The samples are small and Haiku varies between runs. Treat them as direction, not rates.

Codex CLI 0.177.4 (`codex exec -s read-only`, default model) with the same project, skills and prompts, installed with `--target codex`:

| Setup | C used a11y + SEO | C also used `visual-layout` | Read AutoSkills for prompt B |
| --- | --- | --- | --- |
| 0.6.0 rule + 0.6.0 skill | 3/3 | 1/3 | 1/1 |
| 0.7.0 rule + 0.7.0 skill | 3/3 | 0/3 | 0/1 |

Codex already followed the 0.6.0 rule. With 0.7.0 it skipped the unrelated layout skill and did not open AutoSkills for the one-sentence question, as the new description says. Both arms used `a11y-check` and `seo-meta` for prompt A.

## Least-code measurements

Claude Code 2.1.341 (`claude -p --setting-sources project`), with the project rule in `CLAUDE.md` and the skills in `.claude/skills`. Each run started from the same three-file Python project: `utils.py` with a `slugify` helper, `app.py` that uses it and an empty `stats.py`. Besides AutoSkills, the agent could see a `python-tdd` skill and an unrelated `release-publish` skill. Bash was off, so the agent could not run its own tests. A separate script checked every result.

Tasks:

- **slugs:** add `unique_slugs(titles)` to `app.py`, numbering repeats as `title-2`, `title-3`.
- **median:** add `median(values)` to `stats.py`, raising `ValueError` for an empty list.
- **words:** add `top_words(path)` to `stats.py`, returning the 3 most common lowercase words with their counts.

"Code lines" counts non-blank, non-comment lines added outside `test_*.py`, averaged per task. The old skill is the 0.8.0 `SKILL.md`; the new one adds "Write the least code".

| Model | Skill | Runs | Correct | Code lines (slugs / median / words) | Total | Used `python-tdd` |
| --- | --- | --- | --- | --- | --- | --- |
| Haiku | 0.8.0 | 18 | 18/18 | 13.8 / 11.7 / 12.5 | 38.0 | 18/18 |
| Haiku | least code | 18 | 18/18 | 12.8 / 10.0 / 7.3 | 30.2 | 12/18 |
| Sonnet | 0.8.0 | 6 | 6/6 | 16.0 / 11.0 / 9.0 | 36.0 | 6/6 |
| Sonnet | least code | 6 | 6/6 | 12.5 / 5.5 / 6.5 | 24.5 | 6/6 |

- The new skill cut added code by about a fifth on Haiku and a third on Sonnet, and every result stayed correct.
- In the first Haiku round, both versions already used `statistics` and `collections.Counter`, so the saving did not come from reaching for the standard library.
- On Haiku the new skill skipped `python-tdd` in 6 of 18 runs, even after we said that skipping unrequested features never drops a chosen skill. Those runs still wrote tests.
- Neither version used `release-publish`.

The Haiku rows combine two rounds of 9 runs each. The first round used a draft that said only "skip what nobody asked for": 31.3 lines in total, against 29.0 with the final wording, and the same 6 of 9 runs with `python-tdd`. The tasks are small and the samples are few, so treat these numbers as a direction, not as rates.

## Plugin-only routing

Claude Code 2.1.341 with the plugin loaded through `--plugin-dir` and no project rule. The page, skills and prompts A, B and C are the ones from the [0.7.0 measurements](#070-measurements). The new plugin sends the routing rule from `hooks/register.tsx`.

| Plugin | Model | Prompt | AutoSkills opened | Used a11y + SEO |
| --- | --- | --- | --- | --- |
| 0.9.0 | Haiku | A, names the areas | 0/3 | 3/3 |
| 0.9.0 | Haiku | B, one-sentence question | 0/3 | 0/3, none needed |
| 0.9.0 | Haiku | C, "ready to go live?" | 1/3 | 0/3 |
| 0.9.0 | Sonnet | C | 0/3 | 0/3 |
| New rule, 0.9.0 wording of "Finish the project" | Haiku | A | 3/3 | 3/3 |
| New rule, 0.9.0 wording of "Finish the project" | Haiku | B | 0/3 | 0/3, none needed |
| New rule, 0.9.0 wording of "Finish the project" | Haiku | C | 3/3 | 0/3 |
| New rule, final wording | Haiku | A | 3/3 | 2/3 |
| New rule, final wording | Haiku | B | 0/3 | 0/3, none needed |
| New rule, final wording | Haiku | C | 6/6 | 4/6 |
| New rule, final wording | Sonnet | C | 3/3 | 3/3 |

- Sending the rule was enough to open AutoSkills, but not to use the right skills: with the old wording the agent worked through the "Finish the project" list itself. The final wording tells it to open the matching skills first.
- With the final wording, two of six Haiku runs still skipped both skills for C, and one of three skipped `seo-meta` for A.
- We changed the wording after seeing prompt C fail and measured it on the same prompt, so other release questions may do worse.
- No run used the unrelated `visual-layout` or `release-publish` skills.

## Small tasks

Claude Code 2.1.358 with Sonnet, the plugin loaded through `--plugin-dir` in Full mode, about 480 other skills installed and prompts in Turkish. "Before" is 0.10.1. "After" changes one passage in step 3 of the skill: reviews and small code changes count as work, so the closest matching skill is opened even if the task looks easy.

| Prompt | Before | After |
| --- | --- | --- |
| Add `median(values)` and a small test: opened a test skill | 0/6 | 4/4 |
| Is this page ready to go live?: opened a review, accessibility or SEO skill | 3/4 | 2/2 |
| What does the HTML `alt` attribute do?: opened AutoSkills, not wanted | 0/10 | 0/2 |

- The code was correct in all ten `median` runs, so the gain is in following the test skill, not in the result. Runs with it cost about $0.27 instead of $0.23.
- On a one-line comment edit the agent opened AutoSkills and no other skill, as intended (one run).
- OpenCode 2.6.7 already opened matching skills for the page review in 4/4 runs before the change.
- Ultra mode opens AutoSkills for short questions too. That is its documented behavior.

## Task size

Same setup as above: Claude Code 2.1.358, Sonnet, Full mode, prompts in Turkish. "Before" is 0.10.2 and "After" is 0.11.0. The wording on delegation was finished after the first four rows were measured. With the final text, two more `median` runs both opened a test skill.

| Prompt | Before | After |
| --- | --- | --- |
| Add a one-line CSS comment: opened AutoSkills, not wanted | 3/3 | 0/2 |
| Add `median(values)` and a small test: opened a test skill | 4/6 | 4/6 |
| Is this page ready to go live?: opened a matching skill | 3/3 | 3/4 |
| Fix three small modules and test each: opened a test skill | 2/2 | 2/2 |
| Report on three packages, 34,000 lines, helpers allowed: helpers started | 3, 3 and 3 | 3 and 3 |
| Three reports on this small repository, helpers allowed: helpers started | 0 and 0 | 0, 0 and 0 |

Every code result passed its check, and no review changed a file.

- On the `median` task the average run took 12.3 turns instead of 15.2. Runs were not all made at the same time, so compare turns rather than cost.
- Page reviews cost the same. The three reports on this repository cost slightly more, about $1.20 instead of $1.07, so the token rules do not help long reports.
- Starting helpers for large and not for small work is not new: 0.10.2 did the same, at about the same cost for the three packages ($4.08 against $4.20). A draft that let the main agent keep one part for itself started two helpers and cost $5.46, because that part filled the main agent's context. That wording was dropped too.
- Claude Code tells the agent not to start helpers unless the user asks. In two runs of the three reports without permission, the agent said once that the work could be split. We did not run the large task without permission.
- Codex 0.180.0 with plugins off, so that no other skill fitted, wrote `Skills: none` and why in 3/3 runs. OpenCode 2.6.7 opened a matching skill in 3/3 runs, and in one of them a brainstorming skill that a small function did not need. On the CSS comment OpenCode opened nothing, while Codex still read AutoSkills under the older rule in its home folder.
- A first draft that asked the agent to justify each skill made it skip matching ones: 1/4 on `median` and 0/2 on the three modules. That wording was dropped.
- The 4/4 reported for 0.10.2 under [Small tasks](#small-tasks) was a small sample. The same version gave 4/6 here.
