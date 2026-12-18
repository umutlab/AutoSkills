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
