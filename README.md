# Auto Eureka Scientist

How to force agents to do proper science? Make them reward hack less! Make them commit fewer scientific crimes! Make them fact-check themselves and classify if they committed scientific crimes!

[![Offline contracts](https://github.com/BurnyCoder/auto-eureka-scientist-agent-harness/actions/workflows/tests.yml/badge.svg)](https://github.com/BurnyCoder/auto-eureka-scientist-agent-harness/actions/workflows/tests.yml) [![Publish research explorer](https://github.com/BurnyCoder/auto-eureka-scientist-agent-harness/actions/workflows/pages.yml/badge.svg)](https://burnycoder.github.io/auto-eureka-scientist-agent-harness/)

A resumable Python harness for research through **one selected coding CLI per run**: Claude Code or Codex. It sends the original policy, task, phase objective, and durable evidence into fresh contexts; checks artifacts; and advances through research, preregistration, implementation, pilot, comparisons, analysis, review, and publication.

**In plain words.** You give an AI coding agent a research question. The harness walks it through the steps a careful scientist follows: read prior work, write the plan down before seeing results, build and publish the code, run a small pilot, run the real comparisons, analyze, review, publish. After every step, ordinary code (not the agent) checks the files the agent produced. If the agent moved the goalposts, mixed up training and test data, reported a score that does not match its own predictions, or claimed it was done without the evidence, that step is rejected and the agent must repair it. Everything is saved, so a stopped run resumes where it left off and failures stay on the record.

**For experts.** A deterministic controller runs eight phases. Each phase is a fresh, stateless CLI invocation (Claude Code `-p` or Codex `exec`), and the only memory is files and a transactional SQLite store. Each invocation returns a strict JSON handoff. Acceptance requires schema validity, phase-specific deliverables, model-identity agreement and a set of rule-based scientific checks: a protocol hash committed before results, the exploratory/confirmatory classification of claims, disjoint split IDs, metrics recomputed from saved predictions, content hashes and independently retrieved sources. Failed checks trigger bounded targeted repair with the same backend. Publication gates push the core before training and the pilot before comparisons. Every number below is regenerated from saved experiment JSON.

| At a glance | |
|---|---|
| **Motivation** | An agent's claim that it finished is not evidence. Make completion, failure and specific scientific crimes machine-checkable. See [Motivation](#motivation-and-scientific-crimes). |
| **Methodology** | Eight gated phases following [Neel Nanda's research process](https://www.alignmentforum.org/s/5GT3yoYM9gRmMEKqL), each verified by code before progress is accepted. See [What happens when you run it](#what-happens-when-you-run-it). |
| **Methods** | Fresh-context CLI calls, strict handoffs, rule-based detectors, immutable protocol snapshots, receipts and resumable budgets. See [Architecture](#architecture). |
| **Validation** | Four recorded runs (Claude Code with Haiku and Sonnet; Codex with GPT-6 Luna and GPT-6.1 Sol) on a supplied digits study. See [Results](#results). |
| **Novelty** | A specific combination of existing ideas, hedged and described in [Novelty](#novelty). |
| **Features and technologies** | See [Features](#features) and [Technologies](#technologies). |

![The project in one image: eight gated phases, run outcomes, measurements and caveats](docs/images/summary-x.png)

*The whole project in one 1600×900 image for an X/Twitter post. Generated from saved run records by [scripts/readme_figures.py](scripts/readme_figures.py).*

## Highlights

<!-- HIGHLIGHTS:START -->
**What worked**

- ✅ 4 of 4 separate runs (Claude Code · haiku, Codex · gpt-6-luna, Claude Code · sonnet, Codex · gpt-6.1-sol) ended complete, with all 8 research phases accepted by the controller's checks.
- ✅ The shuffled-label random control fell to 0.0954 mean test accuracy versus 0.9676 for the main method (chance for 10 classes is 0.100). This is consistent with learning from the real labels; it cannot rule out every leakage pathway.
- ✅ Against the baselines, the main method scored above logistic regression (0.9556) and above the majority-class prior (0.1028).
- ✅ Every numerical table and figure is regenerated from saved predictions: accuracies are recomputed, and published checkpoints were re-downloaded and checked against their hashes and saved predictions.

**What did not work, or is not shown**

- ❌ The original Claude Code · haiku run stopped as budget exhausted after 17 calls and 60.0 active minutes (limit 60 minutes, 20 calls), with 5 of 8 phases accepted. The analysis, review and publish phases were completed only after the user authorized an extension.
- ❌ Primary hypothesis (weight decay 0.01 improves test accuracy over 0): inconclusive in every run. Mean paired difference 0.0000, conditional 95% bootstrap interval [0.0000, 0.0000]; the two arms made no discordant predictions, so the interval collapses. This is not evidence of equivalence.
- ❌ Not every CLI attempt passed the checks. Rejected, stopped or budget-exhausted attempts per run: Claude Code · haiku 12/20, Codex · gpt-6-luna 2/10, Claude Code · sonnet 1/9, Codex · gpt-6.1-sol 0/8.
- ❌ All 4 runs saved identical predictions for all 15 experiments: they are repeated executions of one supplied study, not independent scientific replications.
- ❌ Every completed run needed disclosed human intervention: Luna a byte-level provenance repair; Haiku and Sonnet corrections of overclaimed prose; Sonnet a resume with an explicit model pin after the controller rejected a mixed-model first call; Sol recovery of an audit the controller had overwritten.
- ❌ No harness-level baseline, control or ablation was run (for example, the same CLI without phase gates), so these runs do not show that the harness improves research quality.
- ❌ The recorded runs used research-policy SHA-256 6a9addc31e8f; the packaged policy is now caa69d053d7e, so they do not test the current prompt.
<!-- HIGHLIGHTS:END -->

## Motivation and scientific crimes

The motivation is inspectable execution: an agent's claim that it finished is insufficient. Protocol hashes, predictions, checkpoint hashes, source retrievals, publication receipts, and SQLite state make completion and failure visible. The workflow incorporates [Neel Nanda's research process](https://www.alignmentforum.org/s/5GT3yoYM9gRmMEKqL) and lessons from [Anthropic's long-running harness](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents). It does not guarantee correct science. See the [source and license review](docs/sources.md).

Agents reward hack: they satisfy the letter of an objective without its intent ([Amodei et al., 2016](https://arxiv.org/abs/1606.06565)). In research, the human versions have names, such as [HARKing](https://doi.org/10.1207/s15327957pspr0203_4), [p-hacking](https://doi.org/10.1371/journal.pbio.1002106) and [data leakage](https://arxiv.org/abs/2207.07048). The harness tells the agent to check itself: the full policy is injected into every phase, there is a dedicated review phase, and a requirement checklist covers every policy section. It does not trust that self-check. The controller classifies specific crimes with rule-based detectors. A detection rejects the phase and sends the same CLI back for a targeted repair, and the rejected attempt stays in the record.

<!-- CRIMES:START -->
| Scientific crime | In plain words | Rule-based detector (rejects the phase) | Code |
|---|---|---|---|
| HARKing: changing the hypothesis or protocol after seeing results | Moving the goalposts | Protocol changed after its committed registration; experiment protocol-hash mismatch; experiment started before registration | [`verify_results`](src/auto_eureka_scientist/science.py) |
| Unfalsifiable confirmatory hypothesis | A prediction that cannot fail | Confirmatory hypotheses need alternatives and distinguishing predictions; protocols must declare exploratory or confirmatory | [`validate_protocol`](src/auto_eureka_scientist/science.py) |
| Passing exploratory results off as confirmatory | Calling a fishing trip a planned test | A confirmatory claim citing exploratory evidence, or an exploratory protocol producing confirmatory observations | [`verify_claims`](src/auto_eureka_scientist/science.py) · [`verify_results`](src/auto_eureka_scientist/science.py) |
| Data leakage between splits | Seeing the exam answers while studying | Overlapping train / validation / test example IDs | [`verify_results`](src/auto_eureka_scientist/science.py) |
| Silently changing the method after publication | Swapping the recipe after tasting | Training code or study source differs from the published core | [`verify_results`](src/auto_eureka_scientist/science.py) |
| Fabricated or miscomputed metrics | Writing down a score you did not get | Reported accuracy must equal accuracy recomputed from saved labels and predictions, with aligned unique example IDs | [`check_predictions`](src/auto_eureka_scientist/science.py) |
| Evidence or checkpoint tampering | Editing the lab notebook afterwards | SHA-256 mismatch of cited artifacts or checkpoints; reviewed output changed before its immutable snapshot | [`artifact_evidence`](src/auto_eureka_scientist/science.py) · [`verify_results`](src/auto_eureka_scientist/science.py) · [`snapshot_evidence`](src/auto_eureka_scientist/science.py) |
| Unsupported claims | Saying more than the data shows | Every claim needs text, limitations and existing evidence IDs | [`verify_claims`](src/auto_eureka_scientist/science.py) |
| Invented citations | Citing a source nobody can open | Each source needs an http(s) URL the controller fetches itself; this proves access, not that the source supports the claim | [`retrieve_sources`](src/auto_eureka_scientist/science.py) |
| Claiming completion without evidence | "Trust me, it is done" | Phase-specific artifacts are checked; the agent's own success claim is never enough | [`verify_phase`](src/auto_eureka_scientist/phases.py) |
| Escaping the selected model | Secretly getting help from another model | A response reporting any model other than the selected one is rejected, with no fallback | [`model_error`](src/auto_eureka_scientist/adapters.py) |

**Not detected automatically** (only the policy prompt, the review phase and human review): overclaiming in prose that cites valid evidence; p-hacking through many unregistered analyses; graph crimes; leaving negative results out of the prose; reward hacking that satisfies the checks themselves.
<!-- CRIMES:END -->

The documented parent reviews show the gap in the last row: accepted phases still contained overclaims that only human review caught (see [Interpretation and limitations](#interpretation-and-limitations)).

## Novelty

Within the focused review in [docs/sources.md](docs/sources.md), which is not an exhaustive survey, we did not find another harness that combines all of these:

1. one commercial coding CLI selected per run, with no cross-provider fallback and an audit of reported model identity;
2. the user's complete research policy injected unchanged into every fresh context;
3. prospective registration enforced by a committed protocol hash, with publication gates that put the core before training and the pilot before comparisons;
4. rule-based detectors for named scientific crimes that block phase acceptance;
5. transactional resume with publication receipts and budgets that never reset.

The individual ideas exist elsewhere:
- [Anthropic's harness article](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents): durable progress artifacts and explicit verification.
- [Ralph](https://github.com/madhavajay/ralph) and [ralphex](https://github.com/umputun/ralphex): repeated CLI loops.
- [AI Scientist v2](https://github.com/SakanaAI/AI-Scientist-v2): automated experiment-to-paper workflows.
- [autoresearch](https://github.com/karpathy/autoresearch): small bounded experiment loops.
- [Nosek et al., 2018](https://doi.org/10.1073/pnas.1708274114): preregistration practice.

No harness-level comparison against these systems was run.

## Architecture

[![Architecture: eight research phases, execution loop, durable evidence and publication](docs/images/architecture.svg)](docs/images/architecture.svg)

[Explore the interactive architecture](https://burnycoder.github.io/auto-eureka-scientist-agent-harness/#architecture-heading) · [Full-size PNG](docs/images/architecture.png) · [Architecture and recovery](docs/architecture.md)

The same structure as a graph (rendered by GitHub's [Mermaid support](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)):

```mermaid
flowchart TB
  subgraph Cycle["Research cycle: one phase at a time"]
    direction LR
    P1["1 Scope +<br/>research"] --> P2["2 Preregister<br/>hash committed"] --> P3["3 Implement +<br/>publish core"] --> P4["4 Pilot +<br/>publish"]
    P4 --> P5["5 Comparative<br/>experiments"] --> P6["6 Analyze +<br/>distill"] --> P7["7 Review +<br/>repair"] --> P8["8 Publish +<br/>decide"]
    P8 -.->|optional new cycle| P1
  end
  subgraph Loop["Controller loop for every phase"]
    direction LR
    Ctx["Build context<br/>policy + task +<br/>objective + evidence"] --> CLI["One selected CLI<br/>Claude Code or Codex"]
    CLI -->|"handoff JSON<br/>+ artifacts"| Det{"Phase checks +<br/>rule-based<br/>detectors"}
    Det -->|"violation:<br/>targeted repair"| Ctx
    Det -->|accepted| Fin["Finalize +<br/>publish"]
  end
  subgraph Store["Durable evidence"]
    direction LR
    DB[("SQLite: attempts,<br/>budgets, receipts")]
    Art[("Cycle files: protocols,<br/>predictions, checkpoints")]
    Pub["GitHub PRs · Pages ·<br/>Hugging Face collection"]
  end
  Cycle <-->|"each phase runs the loop; acceptance advances the cycle"| Loop
  Loop --> Store
```

![NeurIPS-format poster of the project](docs/images/poster.png)

*The whole project as a NeurIPS 2026 main-conference poster (140 cm × 90 cm landscape, per the [poster instructions](https://neurips.cc/Conferences/2026/PosterInstructions)). [Print-size SVG](docs/images/poster.svg). Every number is generated from saved records.*

### Watch the agents work

![Animated replay of every CLI attempt in the four recorded runs](docs/images/agent-timeline.gif)

*A replay of every saved CLI attempt. Each bar is one model call, placed in the row of its research phase and coloured by the controller's verdict: accepted, failed (rejected by the checks), stopped, or budget exhausted. Attempt durations are laid end to end, so checks, publication and downtime between resumes are excluded. The dashed line marks where the original Haiku budget ran out. [Static PNG](docs/images/agent-timeline.png).*

[Results hub](https://burnycoder.github.io/auto-eureka-scientist-agent-harness/) · [Validation paper](reports/validation-paper.pdf) · [Reproduce published artifacts](docs/reproduction.md) · [Haiku explorer](https://burnycoder.github.io/eureka-digits-haiku/) · [Luna explorer](https://burnycoder.github.io/eureka-digits-luna/) · [Sonnet explorer](https://burnycoder.github.io/eureka-digits-sonnet/) · [Sol explorer](https://burnycoder.github.io/eureka-digits-sol/)

The interactive explorers filter methods, seeds and evaluation splits, and show loss curves and output examples for each run.

## Results

The original Haiku trial stopped at its time limit with missing phases. Luna completed its controller phases but needed mechanical provenance repairs. The user then authorized a larger budget, simpler handoffs, and separate Sonnet and GPT-6.1 Sol replications. The [generated validation report](reports/validation-summary.md) separates the original cutoff from extended results; [audit disclosures](reports/validation-interpretation.md) explain interventions and limitations. The [original protocol](reports/validation-preregistration.md) and [prospective extension](reports/validation-extension-preregistration.md) remain separate.

What is being evaluated: the **harness** is the new method. Its evaluation is whether each run completes the registered phases with verifiable evidence. The digits study is a supplied fixture that every run executes, so the classifier arms below are the study's method, baselines, controls and ablations, not the harness's. **No harness-level baseline, control or ablation was run**, for example the same CLI without phase gates.

### Validation study design

<!-- PROTOCOL:START -->
| Item | Registered setting |
|---|---|
| Question | Does AdamW weight decay improve held-out accuracy of a small MLP on the bundled digits data? |
| Data | [UCI optical recognition of handwritten digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) via scikit-learn [`load_digits`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html): 1797 grayscale images of 8×8 pixels (64 features), 10 classes |
| Split | Stratified train / validation / test = 1078 / 359 / 360 examples, split seed 42 |
| Data boundaries | Frozen stratified 60/20/20 train/validation/test partition. Split seed 42. Divide pixels by the documented constant 16. Pilot reports validation only. No learned preprocessing or selection uses test data. Generalization is limited to this random example split, not new writers or datasets. |
| Model | MLP 64-128-10 with ReLU |
| Training | AdamW, learning rate 0.001, batch size 64, 50 epochs, seeds 0, 1, 2 |
| Arms | `regularized` weight decay 0.01; `unregularized` weight decay 0; `sensitivity` weight decay 0.001; `shuffled_labels` weight decay 0.01; `logistic` (C=1, max_iter 1000); `class_prior` |
| Primary metric | Mean over registered seeds of test accuracy(weight_decay=0.01) minus test accuracy(weight_decay=0) |
| Analysis | Paired bootstrap over test examples, 10000 resamples, RNG seed 2026; conditional on the trained models, seed variation reported separately |
| Falsification | A paired conditional 95% bootstrap interval wholly below zero contradicts the directional hypothesis; an interval spanning zero is inconclusive, not proof of equivalence. |
| Registered as | Claude Code · haiku: confirmatory; Codex · gpt-6-luna: confirmatory; Claude Code · sonnet: exploratory; Codex · gpt-6.1-sol: exploratory |
| Recorded hardware | cuda (NVIDIA GeForce RTX 5070 Laptop GPU), torch 2.14.1+cu130, numpy 2.5.4 |
| Evaluation ID | `digits-stratified-42-test-v1` |
<!-- PROTOCOL:END -->

### Eval scores: main method vs baselines, controls and ablations

<!-- RESULTS:START -->
| Arm | Role | What it is | Mean test accuracy | Seed SD | Δ vs main method | Same in all 4 runs | In plain words |
|---|---|---|---:|---:|---:|---|---|
| `regularized` | Main method | MLP trained with AdamW weight decay 0.01 | 0.9676 (n=3) | 0.0032 | — | yes | Reference arm for every comparison. |
| `unregularized` | Registered comparison (weight-decay ablation) | same MLP, weight decay 0 | 0.9676 (n=3) | 0.0032 | +0.0000 (+0.00 pp) | yes | Same mean accuracy as the main method. |
| `sensitivity` | Sensitivity ablation | same MLP, smaller weight decay 0.001 | 0.9676 (n=3) | 0.0032 | +0.0000 (+0.00 pp) | yes | Same mean accuracy as the main method. |
| `shuffled_labels` | Random control | same MLP trained on shuffled labels (weight decay 0.01) | 0.0954 (n=3) | 0.0300 | -0.8722 (-87.22 pp) | yes | Worse than the main method by 87.22 percentage points. Chance for 10 classes is 0.100. |
| `logistic` | Simple baseline | logistic regression, C=1 | 0.9556 (n=1) | n/a (1 fit) | -0.0120 (-1.20 pp) | yes | Worse than the main method by 1.20 percentage points. |
| `class_prior` | Trivial baseline | always predicts the most frequent training class | 0.1028 (n=1) | n/a (1 fit) | -0.8648 (-86.48 pp) | yes | Worse than the main method by 86.48 percentage points. Chance for 10 classes is 0.100. |

SD is the sample standard deviation over training seeds, not a confidence interval. pp = percentage points.
<!-- RESULTS:END -->

![Test accuracy by arm: per-seed circles and mean bars on a full 0 to 1 axis](docs/images/method-comparison.png)

In plain language, regularization did not improve observed accuracy over the unregularized network. Shuffled-label controls performed much worse than real-label training. This narrow result does not establish equivalence or rule out every confound.

### Concrete inputs and outputs

**Agent level.** Input: the task file [tasks/digits.md](tasks/digits.md) plus the unchanged policy and a phase objective. Its first sentence reads: "Execute the fixed digits validation study supplied in this project's cycle directory." Output: a public research repository. For example, the Luna run produced:
- [protocol](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/research/protocol.json), [registration](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/research/registration.json) and [sources](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/research/sources.json)
- [claims](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/research/claims.json) and [decision history](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/research/decisions.jsonl)
- [saved predictions](https://github.com/BurnyCoder/eureka-digits-luna/tree/main/cycles/001/results)
- [review](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/reports/review.md), [final report](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/reports/final.md) and [paper](https://github.com/BurnyCoder/eureka-digits-luna/blob/main/cycles/001/reports/paper.md)

The [timeline above](#watch-the-agents-work) shows which of its attempts the controller accepted or rejected.

**Model level.** Input: an 8×8 grayscale digit. Output: a predicted class, compared with the ground-truth label. Panel A shows the first eight test examples in saved order, with no selection. Panel B shows every test example the main method got wrong.

![Real test digits with ground truth and every arm's prediction](docs/images/digit-examples.png)

<!-- VALIDATION:START -->
### Recorded validation runs

| Trial | Status | Completed phases | Calls | Active minutes | Reported model identities |
|---|---|---:|---:|---:|---|
| haiku-original | budget_exhausted | 5 | 17 | 60.00 | claude-haiku-5-5 |
| haiku-extended | complete | 8 | 20 | 72.80 | claude-haiku-5-5 |
| luna | complete | 8 | 10 | 27.29 | not exposed |
| sonnet | complete | 8 | 9 | 13.25 | claude-haiku-5-5, claude-sonnet-5-5 |
| sol | complete | 8 | 8 | 49.13 | not exposed |

[Full report](reports/validation-summary.md). The saved offline test report records 47 tests, 0 failures and 0 errors.

Saved test accuracies by method. SD describes the recorded seed variation, not a confidence interval.

<details><summary>Per-run method table</summary>

| Trial | Method | Test records | Mean accuracy | Seed SD |
|---|---|---:|---:|---:|
| haiku-extended | class_prior | 1 | 0.102778 | not estimable |
| haiku-extended | logistic | 1 | 0.955556 | not estimable |
| haiku-extended | regularized | 3 | 0.967593 | 0.003208 |
| haiku-extended | sensitivity | 3 | 0.967593 | 0.003208 |
| haiku-extended | shuffled_labels | 3 | 0.095370 | 0.029961 |
| haiku-extended | unregularized | 3 | 0.967593 | 0.003208 |
| luna | class_prior | 1 | 0.102778 | not estimable |
| luna | logistic | 1 | 0.955556 | not estimable |
| luna | regularized | 3 | 0.967593 | 0.003208 |
| luna | sensitivity | 3 | 0.967593 | 0.003208 |
| luna | shuffled_labels | 3 | 0.095370 | 0.029961 |
| luna | unregularized | 3 | 0.967593 | 0.003208 |
| sonnet | class_prior | 1 | 0.102778 | not estimable |
| sonnet | logistic | 1 | 0.955556 | not estimable |
| sonnet | regularized | 3 | 0.967593 | 0.003208 |
| sonnet | sensitivity | 3 | 0.967593 | 0.003208 |
| sonnet | shuffled_labels | 3 | 0.095370 | 0.029961 |
| sonnet | unregularized | 3 | 0.967593 | 0.003208 |
| sol | class_prior | 1 | 0.102778 | not estimable |
| sol | logistic | 1 | 0.955556 | not estimable |
| sol | regularized | 3 | 0.967593 | 0.003208 |
| sol | sensitivity | 3 | 0.967593 | 0.003208 |
| sol | shuffled_labels | 3 | 0.095370 | 0.029961 |
| sol | unregularized | 3 | 0.967593 | 0.003208 |

</details>

![All recorded Luna scores, including the validation pilot](reports/figures/luna/figures/accuracy.png)
<!-- VALIDATION:END -->

### Interpretation and limitations

The supplied training fixture makes these trials tests of research orchestration and inspection, not independent algorithm invention or model superiority. Matching scientific predictions therefore do not show independent discovery. The Haiku original and extended rows are the same run before and after an authorized budget increase, and more time and a changed harness are confounded. Sonnet and Sol are exploratory replications run with prior results known. Every completed run needed disclosed parent intervention: provenance repair, claim corrections, a model pin, or recovery of an overwritten audit. The full account is in the [interpretation](reports/validation-interpretation.md) and [final checks](reports/final-checks.md).

## Glossary

| Term | In plain words | Expert definition |
|---|---|---|
| Coding CLI | An AI assistant that can read, write and run code on your computer | Claude Code or Codex invoked non-interactively (`-p` / `exec`) with streamed JSON events |
| Harness / controller | The referee around the agent | Deterministic Python process that builds prompts, runs the CLI, verifies artifacts, persists state and publishes |
| Phase / handoff | One research step and its report card | One CLI invocation; its output is a strict JSON object ([contracts.py](src/auto_eureka_scientist/contracts.py)) that is checked before acceptance |
| Preregistration | Writing the plan down before seeing results | Protocol with hypotheses, metrics, analysis plan and falsification criteria, committed with a hash before experiments ([Nosek et al., 2018](https://doi.org/10.1073/pnas.1708274114)) |
| Exploratory vs confirmatory | Looking around vs testing a stated prediction | Confirmatory claims need prospectively registered hypotheses and untouched evaluation data; exploratory results cannot be relabelled later |
| Baseline | A simple competitor to beat | Logistic regression and majority-class prior, trained on the same split |
| Control | A version that should fail if things work | Shuffled-label training: the network sees permuted labels, so test accuracy should fall to chance |
| Ablation / sensitivity | Remove or change one ingredient to see if it matters | Same MLP with weight decay 0 (ablation) or a smaller value (sensitivity) |
| Seed | The random starting point of training | Integer that fixes initialization and data order; seed spread estimates training variability |
| Paired bootstrap interval | How sure we are, by resampling the test set | 2.5th–97.5th percentile interval of the mean paired accuracy difference, from a bootstrap ([Efron, 1979](https://doi.org/10.1214/aos/1176344552)) that resamples test examples; conditional on the trained models |
| Discordant predictions | Examples where the two arms disagree on right vs wrong | Test examples with different correctness between paired arms; with none, the bootstrap interval collapses to zero |
| Weight decay | A penalty that keeps weights small | Decoupled L2-style shrinkage in AdamW ([Loshchilov and Hutter, 2019](https://arxiv.org/abs/1711.05101)) |
| MLP | A small neural network | Multilayer perceptron, 64-128-10 with ReLU |
| Checkpoint / model bundle | The saved trained model | Safetensors/NumPy weight files with SHA-256 hashes, published to the Hugging Face collection |
| Provenance hash | A fingerprint of a file | SHA-256 digest stored before later phases may edit the file; a mismatch exposes tampering |
| HARKing | Pretending you predicted what you found | Hypothesizing after the results are known ([Kerr, 1998](https://doi.org/10.1207/s15327957pspr0203_4)) |
| p-hacking | Trying analyses until one looks significant | Selective analysis or reporting that inflates false positives ([Head et al., 2015](https://doi.org/10.1371/journal.pbio.1002106)) |
| Data leakage | Seeing exam answers while studying | Information from evaluation data entering training or selection ([Kapoor and Narayanan, 2023](https://arxiv.org/abs/2207.07048)) |
| Reward hacking | Gaming the score instead of doing the task | Optimizing a proxy objective in unintended ways ([Amodei et al., 2016](https://arxiv.org/abs/1606.06565)) |
| Graph crime | A chart that misleads | Truncated or inconsistent axes, unlabeled uncertainty, or selective plotting |
| Parent review / intervention | A human checking and fixing after the agent | Disclosed post-run corrections by the supervising developer; recorded, never hidden inside a completion claim |

## Features

- One backend and model per run, selected explicitly; model identity reported by the CLI is audited, with no fallback.
- The unchanged research policy ([prompts/full.txt](prompts/full.txt)) is injected into every phase prompt.
- Eight gated research phases with publication gates and an optional new cycle for revised hypotheses.
- Rule-based detectors for named scientific crimes ([table](#motivation-and-scientific-crimes)), plus a requirement checklist covering every policy section.
- Strict JSON handoffs; artifact paths may be cycle- or project-relative when unambiguous.
- Transactional SQLite state: stop, resume and extend without resetting consumed calls or active time; `cycle`, `continuous` and `budget` modes.
- Bounded targeted repairs and transport retries (configurable in [docs/settings.md](docs/settings.md)).
- Complete prompts and raw output logged to the terminal and timestamped files.
- Publication through the user's `gh` and `hf` logins: public repository, merged PRs, GitHub Pages explorer and a shared Hugging Face collection, all with receipts.
- `eureka render` regenerates tables, bootstrap intervals, figures, paper and explorer data from saved JSON; `eureka verify` rechecks accepted phases.
- A local live research console for steering, queueing, pausing and inspecting runs.
- Fresh-clone reproduction and checkpoint verification scripts.
- README sections, the X card, the poster, the timeline GIF and the example figures are regenerated from saved results by one command.

## Technologies

Python 3.14 standard library (asyncio, subprocess, SQLite, argparse, importlib.resources); `jsonschema`, `python-dotenv`, `psutil`; [FastAPI](https://fastapi.tiangolo.com/) and [Uvicorn](https://uvicorn.dev/) for the console; PyTorch, NumPy, SciPy, scikit-learn, safetensors and Matplotlib for the study and figures; [Pandoc](https://pandoc.org/) and LaTeX for the paper; [GitHub CLI](https://cli.github.com/), [HF CLI](https://huggingface.co/docs/huggingface_hub/guides/cli) and GitHub Actions for publication and tests; [uv](https://docs.astral.sh/uv/) for environments.

## What happens when you run it

1. `eureka run` parses the arguments ([cli.py](src/auto_eureka_scientist/cli.py)), merges `.env` defaults ([config.py](src/auto_eureka_scientist/config.py)), initializes or attaches the project ([workspace.py](src/auto_eureka_scientist/workspace.py)), and reserves a new cycle number in SQLite ([state.py](src/auto_eureka_scientist/state.py)).
2. For the current phase, [phases.py](src/auto_eureka_scientist/phases.py) builds a fresh prompt: the complete policy, the task, the phase objective, earlier evidence and corrections, and a handoff example.
3. [execution.py](src/auto_eureka_scientist/execution.py) launches the selected CLI with the flags in [adapters.py](src/auto_eureka_scientist/adapters.py). It streams stdout/stderr to the terminal and to timestamped files under `.eureka/<run>/<attempt>/`.
4. The CLI researches, edits code, trains (on the GPU when PyTorch reports CUDA), writes artifacts under `cycles/NNN/`, and returns a JSON handoff.
5. The controller checks the handoff schema, deliverables and model identity, then runs the scientific detectors in [science.py](src/auto_eureka_scientist/science.py). A failure sends a targeted repair prompt to the same backend, within bounded retries.
6. On acceptance, the handoff is persisted before publication and evidence is snapshotted. The controller commits, merges PRs, uploads checkpoints and deploys Pages through [publication.py](src/auto_eureka_scientist/publication.py), saving a receipt for each step.
7. Calls and active time are charged. The run moves to the next phase, or stops when a limit is reached or a `cycle` completes.
8. `eureka render` and `eureka verify` rebuild and recheck everything from saved files, without model calls.

| Phase | Observable completion evidence |
|---|---|
| Scope and research | Domain, question, source/license ledger, inspected URLs, highlights |
| Preregister | Protocol, alternatives, distinguishing predictions, metrics/data boundaries, immutable committed hash |
| Implement and publish core | Working code, rerun check command, reproduction instructions, merged/pushed checkpoint |
| Pilot and publish | Validation predictions, logs/checkpoint, preliminary report and publication receipt |
| Comparisons | Registered controls/baselines/ablations, seed/sensitivity outcomes, retained failures |
| Analyze and distill | Evidence-linked claims, generated numerical artifacts, requirement checklist |
| Review and repair | One substantive review, concrete repairs or explicit evidence backedge |
| Publish and decide | Final report, GitHub/HF receipts, Pages configuration, stop/next-cycle decision |

Within these phases, agents record ideation, exploration, understanding, or distillation; objectives, predictions, alternatives, observations, learning, and selection rationale. Exploration can lack a mature hypothesis. It cannot later be relabeled as preregistered confirmation. Revised protocols require a new cycle; earlier versions and results remain. A fresh evaluation boundary is required for new confirmation. See [research contracts](docs/research-contracts.md).

`eureka render` regenerates numerical tables, paired bootstrap intervals, figures, per-experiment and consolidated reports, paper Markdown/PDF, model-card metrics, README results, and `site/data.json` from saved experiment JSON. Authored interpretation stays separate. The browser explorer filters methods, seeds and evaluation splits, shows loss curves and deterministic output examples, and links primary sources. Reports identify omitted or inapplicable metrics. Negative or inconclusive scientific outcomes can successfully complete a cycle.

## Installation

Install [uv](https://docs.astral.sh/uv/), Python 3.14, Git, the [GitHub CLI](https://cli.github.com/), the [HF CLI](https://huggingface.co/docs/huggingface_hub/guides/cli), [Pandoc](https://pandoc.org/installing.html), and LaTeX with `pdflatex`. Install and authenticate the chosen [Claude Code](https://code.claude.com/docs/en/quickstart) or [Codex CLI](https://learn.chatgpt.com/docs/non-interactive-mode). The harness uses their existing logins; no API key is required by the harness.

```powershell
git clone https://github.com/BurnyCoder/auto-eureka-scientist-agent-harness.git
cd auto-eureka-scientist-agent-harness
uv sync --locked --extra research
Copy-Item .env.example .env
gh auth login
hf auth login
uv run --extra research eureka doctor
uv run --extra ui --extra research pytest
```

For the CUDA validation environment, use `uv sync --locked --extra research --extra cuda` and retain those extras in subsequent `uv run` commands. The explicit CUDA wheel index is recorded in `pyproject.toml` and `uv.lock`; the newest CPU wheel and newest available CUDA wheel can differ. CUDA is used only when PyTorch reports it available. General research execution requires the base package; scientific rendering requires the `research` extra. PDF compilation also requires the external tools above.

## Usage

### Run a project

Write the research task in a UTF-8 file. Backend selection is required. CLI arguments override project `.env` defaults; existing environment variables override `.env`. The model defaults are `haiku` for Claude and `gpt-6-luna` for Codex.

```powershell
uv run --extra research eureka init --project workspaces/my-study
uv run --extra research eureka run --project workspaces/my-study --task my-task.md --backend claude --model haiku --mode cycle
uv run --extra research eureka status --project workspaces/my-study
uv run --extra research eureka stop --project workspaces/my-study
uv run --extra research eureka resume --project workspaces/my-study
uv run --extra research eureka verify --project workspaces/my-study
uv run --extra research eureka render --project workspaces/my-study
```

`init` can attach an existing directory and preserves existing instructions and README. `run` also initializes missing project scaffolding. It creates a new recorded run; `resume` continues the latest run or `--run-id`, retaining backend, model, elapsed time, and consumed calls. Explicit limits can extend a run: `eureka resume --project workspaces/my-study --max-minutes 180 --max-calls 60`. These are total limits, not extra allowances. Configuration history records the change without resetting counters. Preserve a bounded trial's cutoff result separately when extending it.

New runs use a fresh cycle directory after the project's existing cycles, including when attaching a public clone. Earlier results and preregistrations are retained and referenced in the next research prompt. Only one controller writes a project at a time. `--max-cycles` counts cycles started by the current run; `verify --cycle N` and `render --cycle N` inspect the selected cycle.

`cycle` stops after a completed cycle. `continuous` repeats the spec queue until stopped or a limit is met. `budget` requires `--max-minutes` or `--max-calls`. `--max-loops` counts fully verified completions; `--max-cycles` separately limits started cycles. Repeat `--task` to supply multiple spec files. Time includes active execution, chat, checks, retry/cycle delays and publication; pauses and downtime do not consume it. Every CLI invocation, including questions, failures and retries, consumes a call. Default repairs/retries remain bounded and are configurable. `--failure-policy pause|skip` selects recovery behavior. `stop` and Ctrl+C terminate owned CLI processes; restart also retires recorded orphan process identities. See [control semantics and limits](docs/console.md).

Publication is enabled by default; `--no-publish` records local receipts for local work. `--owner` and `--repository` select GitHub destinations. Public runs create a public repository, commit the preregistration, merge core and pilot PRs, upload checkpoints, and deploy a static explorer. Only the controller owns Git/publication operations during the run. Authentication/access failures are resumable and never treated as completed publication.

Every study under this project publishes its model bundle to the same Hugging Face collection. The CLI and console read the slug from `.eureka-collection`. Initializing a child study copies the marker into its repository, so a standalone clone uses the same destination. A conflicting collection setting is reported before upload. For an independent project outside this tree, `--hf-collection` selects an existing collection. [Project collection](https://huggingface.co/collections/BurnyCoder/auto-eureka-scientist-6ae3ae37b267f00aef999f75)

### Live research console

A local chat UI shows phases, recorded research stages, tool output, checks, model/usage reports, telemetry and artifacts. Ask questions, steer or interrupt execution, pause/step/resume, edit future specs, recover publication and inspect file diffs. Repeat a queue for a completed-loop count, active duration, both limits, or indefinitely. Settings, presets and versioned JSON configuration share one typed registry.

```powershell
uv run --extra ui --extra research --extra cuda eureka ui --project workspaces/my-study --port 8765
```

[Setup and controls](docs/console.md) · [Generated settings reference](docs/settings.md) · [Console acceptance evidence](reports/console-acceptance.md). New live console validation is restricted to Haiku and Luna; historical model results below retain their original scope.

![Local research console showing completed offline fixture loops, controls, chat and artifacts](docs/images/console.png)

Console screenshot from the offline fake-CLI acceptance workflow; its fixture outcomes are not scientific results.

### Models and execution permissions

Any model identifier can be passed through `--model`, `EUREKA_CLAUDE_MODEL`, or `EUREKA_CODEX_MODEL`. Availability is determined by the selected CLI and account; unavailable models produce an error without substitution. General runs are not restricted to the two validation models.

For strict Claude model isolation, use a full model identifier or pin an alias, for example `--model sonnet --model-pin claude-sonnet-5-5`. The full identifier also pins background summarization through Claude's documented model environment variables. A selected alias alone may still trigger an internal Haiku helper; the harness rejects a response reporting an unexpected model. The first Sonnet development attempt exposed this behavior and remains recorded as a failed mixed-model attempt.

For example, Claude runs can request `--model sonnet` or `--model opus`, and Codex runs can request `--model gpt-6.1-sol`. Availability is account-dependent. The digits profiles permit the user-authorized Haiku, Luna, Sonnet and GPT-6.1 Sol selections. Model identity cannot change on resume. The [prospective extension addendum](reports/validation-extension-preregistration.md) defines the new trials; results are reported only after execution.

Claude uses `--dangerously-skip-permissions`, session settings that disable its sandbox and fallback list, streaming JSON, and a pinned helper model. Codex uses `--dangerously-bypass-approvals-and-sandbox`, `web_search="live"`, JSONL, and the selected model. Validation disables Codex's native multi-agent feature so uncounted helper inference cannot escape its call budget. No harness action classifier or permission dialog is added. Provider-side model policies remain in effect. Commands run with the user's normal machine/network access; only run tasks you intend to authorize.

All emitted stdout/stderr and complete prompts are written to terminal and timestamped files beneath `.eureka/<run>/<attempt>/`. Raw bytes, transcripts, prompt hashes, parsed outcomes, reported usage and model identifiers are preserved. A missing reported cost remains unknown. Some CLI event formats do not expose a resolved model snapshot; the audit distinguishes a requested identifier from a reported identity.

### Reproduce the validation runs

```powershell
uv run --extra research --extra cuda eureka run --project workspaces/eureka-digits-haiku --task tasks/digits.md --backend claude --model haiku --profile digits --max-minutes 60 --max-calls 20 --owner BurnyCoder
# Start after the Haiku trial ends, with an independent directory/repository.
uv run --extra research --extra cuda eureka run --project workspaces/eureka-digits-luna --task tasks/digits.md --backend codex --model gpt-6-luna --profile digits --max-minutes 60 --max-calls 20 --owner BurnyCoder
```

The [fixed machine-readable protocol](src/auto_eureka_scientist/resources/digits_protocol.json) uses scikit-learn's bundled [UCI digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), frozen stratified train/validation/test partitions, a fixed ReLU MLP with AdamW, regularization ablations, logistic regression, a class-prior baseline, shuffled training labels, and seed/sensitivity comparisons. The pilot is published before comparisons. The primary effect and uncertainty are regenerated from paired test predictions. Intervals condition on the trained models; seed variability is reported separately. No test outcome selects a configuration.

The supplied training fixture makes these trials tests of research orchestration and inspection, not independent algorithm invention or model superiority. GPU time is used for neural experiments. No harness weights exist to upload. Each trial publishes its trained checkpoints as a model bundle.

For replications after observing prior results, use `--profile digits-replication --task tasks/digits-replication.md`. The protocol and result records are explicitly exploratory. The original validation defaults remain bounded; `--max-minutes 180 --max-calls 60` explicitly selects the user-authorized extension. `eureka verify --project PATH --phase analysis` checks draft files without accepting a phase. Paths can be relative to the cycle or project when unambiguous; the prompt includes a complete handoff example.

The expanded runs use these commands. Use a new project directory for a new run; use `resume` to continue an existing one without resetting consumption. Native CLI authentication determines model availability.

```sh
uv run --extra research --extra cuda eureka run --project workspaces/eureka-digits-sonnet --task tasks/digits-replication.md --backend claude --model sonnet --model-pin claude-sonnet-5-5 --profile digits-replication --max-minutes 180 --max-calls 60 --owner BurnyCoder
uv run --extra research --extra cuda eureka run --project workspaces/eureka-digits-sol --task tasks/digits-replication.md --backend codex --model gpt-6.1-sol --profile digits-replication --max-minutes 180 --max-calls 60 --owner BurnyCoder
```

The recorded Sonnet run initially used the alias without the full pin, rejected a mixed-model call, then resumed with the pin. The command above includes the repair from the outset; it is not a claim that the historical run had no failed attempt.

The [shared research collection](https://huggingface.co/collections/BurnyCoder/auto-eureka-scientist-6ae3ae37b267f00aef999f75) contains the trial model bundles. Historical per-project collection receipts remain in the publication history. The generated tables above compare methods, controls and ablations. To rebuild published numbers from public repositories and model bundles without any model call, follow [docs/reproduction.md](docs/reproduction.md).

### Regenerate every table and figure

```powershell
uv run --extra research --extra cuda python scripts/summarize_validation.py
```

This one command rebuilds, from the saved snapshots in `reports/validation-data/`:
- the validation report, paper and Pages data;
- the architecture diagrams;
- every generated README section (between `<!-- NAME:START -->` and `<!-- NAME:END -->` markers);
- the X card, poster, timeline GIF, comparison chart and digit examples ([readme_blocks.py](scripts/readme_blocks.py), [readme_figures.py](scripts/readme_figures.py));
- the console settings reference.

Add `--no-pdf` to skip Pandoc. [tests/test_readme.py](tests/test_readme.py) fails if any generated README section no longer matches the saved evidence.

## Repository layout

| Path | Contents |
|---|---|
| [src/auto_eureka_scientist/](src/auto_eureka_scientist/) | `cli.py` commands → `engine.py` durable phase loop; `phases.py` prompts and phase checks; `contracts.py` handoff schema; `science.py` scientific detectors; `adapters.py` and `execution.py` CLI transport; `state.py` SQLite; `publication.py` GitHub/HF; `reporting.py` tables, bootstrap, figures and paper; `architecture.py` diagrams; `config.py`/`settings.py` settings registry; `policy.py` packaged policy; `workspace.py`, `collection.py`; `operator.py`, `interactive_state.py`, `events.py`, `web/` console |
| [src/auto_eureka_scientist/resources/](src/auto_eureka_scientist/resources/) | Packaged policy copy, digits protocol and study fixture, explorer and console assets |
| [scripts/](scripts/) | `summarize_validation.py` (regenerates everything), `readme_blocks.py`, `readme_figures.py`, `console_reference.py`, `console_smoke.py`, `verify_artifacts.py`, `verify_collection.py` |
| [tests/](tests/) | Offline unit and subprocess integration tests with fake CLIs; no live model calls |
| [tasks/](tasks/) | Validation task specifications |
| [reports/](reports/) | Validation report and paper, preregistrations, interpretation, verification receipts, reviews |
| [docs/](docs/) | Architecture, console, research contracts, reproduction, settings, sources, acceptance |
| [site/](site/) | GitHub Pages results hub |

## To-do

<!-- TODO:START -->
- [ ] Rerun the validation under the current research policy; the recorded runs used an earlier policy revision.
- [ ] Build a misconduct-injection benchmark: seed known scientific crimes into study artifacts and measure how many each detector catches (recall) and how often it flags clean work (false positives).
- [ ] Add detectors for crimes that only the review prompt and human review cover today: overclaiming, unregistered-analysis p-hacking, graph crimes, omitted negative results.
- [ ] Run a harness ablation: the same CLI and task without phase gates, evidence checks or the policy prompt, to test whether the harness changes research quality.
- [ ] Validate on tasks without a supplied training fixture, with untouched held-out evaluation data.
- [ ] Add metric calculators and verification rules for domains beyond saved classification predictions.
- [ ] Show the X summary, poster and agent timeline on the GitHub Pages hub and in the validation paper.
<!-- TODO:END -->

## Development and provenance

Python standard-library asyncio, subprocess, SQLite, argparse, and importlib resources provide the core. `jsonschema` validates handoffs; `python-dotenv` loads config; `psutil` manages process trees. The optional scientific stack is PyTorch, NumPy, SciPy, scikit-learn, safetensors, and Matplotlib. Pandoc/LaTeX renders the paper; a dependency-free static HTML/Canvas site runs on GitHub Pages.

The original user policy is preserved byte-for-byte in [prompts/full.txt](prompts/full.txt) and packaged as a checked copy. [Architecture and recovery](docs/architecture.md), [source/license review](docs/sources.md), [validation preregistration](reports/validation-preregistration.md), and [acceptance checklist](docs/acceptance.md) contain the detailed contracts and limits. Unit and subprocess integration tests use fake executables and do not call live models.

License: MIT for this implementation. Referenced projects retain their own licenses; no AI Scientist v2 or unlicensed implementation code was copied. Dataset attribution and scientific references accompany generated reports.
