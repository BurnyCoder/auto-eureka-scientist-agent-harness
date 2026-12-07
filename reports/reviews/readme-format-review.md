# README format review

Date: 2026-12-06. Scope: the README restructure on branch `docs/readme-format`, the packaged-policy sync, and the new generated README blocks and figures. This is a self-review by the agent that made the change; it is not an independent audit.

Numerical values are deliberately not repeated here. They live in the generated README blocks and in `reports/validation-data/`, and `tests/test_readme.py` checks that the two agree.

## What was checked, and how

| Claim type | Check | Result |
|---|---|---|
| Generated README numbers | `test_generated_readme_blocks_match_saved_evidence` rebuilds every marked block from the saved snapshots (`collect(refresh=False)`) and compares it with the README text | Pass; the test also runs in the CI-like environment (`--extra ui` + numpy) |
| Digit images | `test_digit_images_match_the_trial_dataset` recomputes the dataset SHA-256 exactly as `resources/digits_study.py` does, then checks that the labels at the saved `example_ids` equal the saved `y_true` | Pass |
| Figure formats | X card is 1600×900 ([Sked Social size guide](https://skedsocial.com/blog/twitter-post-size-guide)); poster has the 140:90 aspect ratio ([NeurIPS 2026 poster instructions](https://neurips.cc/Conferences/2026/PosterInstructions)); the GIF has more than 10 frames | Pass; every image was also inspected visually for overlap and clipping |
| Relative links | `test_readme_relative_links_exist` | Pass |
| External links | GET with redirects on all 46 URLs | 44 return 200. The two `doi.org` links for Nosek 2018 and Kerr 1998 return 403 from the publisher after the redirect (bot blocking); Crossref confirms both DOIs resolve to the cited papers |
| Citations | Titles fetched from Crossref (four DOIs) and the arXiv API (three IDs) | All seven match the cited paper and claim |
| Detector table | Each function listed in `DETECTORS` (`scripts/readme_blocks.py`) was read in `science.py`, `phases.py` and `adapters.py` | Present and doing what the row says. `retrieve_sources` checks retrievability only; the row says so. A follow-up pass (2026-12-07) found three rows narrower than their code: the exploratory-protocol check sits in `verify_results`; the checkpoint-hash and pre-snapshot checks sit in `verify_results` and `snapshot_evidence`; and `model_error` checks the model, not the budget. Rows now list every implementing function, and the label is "Escaping the selected model" |
| Hand-written usage claims | Model defaults (`config.py:92`); digits-profile model restriction (`config.py:108-114`); Claude/Codex flags, including `--disable multi_agent` for digits profiles (`adapters.py:35-49`); repair and transport retries, default 2 each (`config.py:36-37`); CLI flags such as `--publish/--no-publish` (`BooleanOptionalAction`), `--model-pin`, `--failure-policy`, `--max-loops` and `--hf-collection` (`cli.py`); Python ≥ 3.14 and the extras (`pyproject.toml`); checkpoints as safetensors (MLP) and `.npz` (logistic) (`digits_study.py:98,143`); percentile bootstrap (`reporting.py:62`) | All consistent |
| Full test suite | `uv run --extra ui --extra research --extra cuda pytest` | 102 passed |

## Discrepancies found during the restructure

1. **Stale packaged policy.** `src/auto_eureka_scientist/resources/full.txt` did not match `prompts/full.txt`, so `test_policy_is_preserved` failed and CI had been red. The README sentence "packaged as a checked copy" was false. Fixed by a byte-for-byte sync (commit `dd0bfb2`), as the user decided.
2. **The recorded runs did not use the current policy.** Every recorded run's policy hash differs from the current packaged policy. The README now states this in a generated highlight, and rerunning under the current policy is a to-do item.
3. **The four runs are not independent replications.** All four saved byte-identical predictions for every experiment, because they execute one supplied training fixture. Earlier wording such as "independent runs" was changed to "separate runs", with an explicit generated highlight.
4. **"Classify if they committed scientific crimes".** The harness has no learned classifier. The user decided that the existing rule-based detectors, which already flag specific crimes, should be presented as such. The README calls them "rule-based detectors" and lists separately what is not detected automatically (overclaiming in prose, unregistered-analysis p-hacking, graph crimes, omitted negative results, and reward hacking that satisfies the checks themselves).
5. **No harness-level comparison.** No baseline, control or ablation exists at the harness level, for example the same CLI without phase gates. The README states this in the highlights, at the start of Results and in Novelty. The classifier arms are labelled as the study's method, baselines, controls and ablations, not the harness's.
6. **Wording that overreached, corrected while drafting:**
   - "baselines bracket the method" became a computed position statement.
   - "the network uses the real labels" became "consistent with learning from the real labels; it cannot rule out every leakage pathway".
   - The glossary's bootstrap citation now attaches Efron (1979) to the bootstrap itself and names the percentile interval the code computes.

## Remaining limitations of this change

- The X card, poster and GIF are not yet shown on the Pages hub or in the validation paper; this is listed in the to-do.
- The novelty statement rests on the focused review in `docs/sources.md`, not a systematic survey, and the README says so.
- The GIF's x-axis is cumulative CLI-attempt time. It excludes checks, publication and downtime, so it is not wall-clock time; the caption and the axis label say this.
- Pillow merges identical held frames, so the GIF stores fewer frames than were drawn. The final hold is kept as one longer frame.
