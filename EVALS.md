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
