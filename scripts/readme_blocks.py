"""README sections generated from saved validation evidence, so no README number is hand-typed.

Local context: pure functions that turn the trial list from summarize_validation.collect() into Markdown.
Global context: summarize_validation.build() writes each block between <!-- NAME:START --> and
<!-- NAME:END --> markers in README.md, and tests/test_readme.py fails when the README drifts from this
output. DETECTORS, UNDETECTED and TODO are authored once here and also drawn on the X card and poster
(readme_figures.py), so the same text is never maintained in two places.
"""
import re
import statistics

from auto_eureka_scientist.contracts import PHASES

LEGACY = {'VALIDATION'}  # The only block that existed before markers became mandatory.
BACKENDS = {'claude': 'Claude Code', 'codex': 'Codex'}
MAIN = 'regularized'  # The registered hypothesis compares this arm (weight decay on) with 'unregularized'.
SCIENCE = 'src/auto_eureka_scientist/science.py'
# Role and meaning of each registered arm; numerical settings are filled in from the saved protocol.
ROLES = {
    'regularized': ('Main method', 'MLP trained with AdamW weight decay {wd:g}'),
    'unregularized': ('Registered comparison (weight-decay ablation)', 'same MLP, weight decay {wd:g}'),
    'sensitivity': ('Sensitivity ablation', 'same MLP, smaller weight decay {wd:g}'),
    'shuffled_labels': ('Random control', 'same MLP trained on shuffled labels (weight decay {wd:g})'),
    'logistic': ('Simple baseline', 'logistic regression, C={C:g}'),
    'class_prior': ('Trivial baseline', 'always predicts the most frequent training class'),
}
# (crime, plain words, rule-based detector, (functions, file)). Each detector rejects the phase and asks the
# same CLI for a targeted repair. Every function that implements a row is listed; each was read in the source.
DETECTORS = [
    ('HARKing: changing the hypothesis or protocol after seeing results', 'Moving the goalposts',
     'Protocol changed after its committed registration; experiment protocol-hash mismatch; experiment started before registration',
     (('verify_results',), SCIENCE)),
    ('Unfalsifiable confirmatory hypothesis', 'A prediction that cannot fail',
     'Confirmatory hypotheses need alternatives and distinguishing predictions; protocols must declare exploratory or confirmatory',
     (('validate_protocol',), SCIENCE)),
    ('Passing exploratory results off as confirmatory', 'Calling a fishing trip a planned test',
     'A confirmatory claim citing exploratory evidence, or an exploratory protocol producing confirmatory observations',
     (('verify_claims', 'verify_results'), SCIENCE)),
    ('Data leakage between splits', 'Seeing the exam answers while studying',
     'Overlapping train / validation / test example IDs', (('verify_results',), SCIENCE)),
    ('Silently changing the method after publication', 'Swapping the recipe after tasting',
     'Training code or study source differs from the published core', (('verify_results',), SCIENCE)),
    ('Fabricated or miscomputed metrics', 'Writing down a score you did not get',
     'Reported accuracy must equal accuracy recomputed from saved labels and predictions, with aligned unique example IDs',
     (('check_predictions',), SCIENCE)),
    ('Evidence or checkpoint tampering', 'Editing the lab notebook afterwards',
     'SHA-256 mismatch of cited artifacts or checkpoints; reviewed output changed before its immutable snapshot',
     (('artifact_evidence', 'verify_results', 'snapshot_evidence'), SCIENCE)),
    ('Unsupported claims', 'Saying more than the data shows',
     'Every claim needs text, limitations and existing evidence IDs', (('verify_claims',), SCIENCE)),
    ('Invented citations', 'Citing a source nobody can open',
     'Each source needs an http(s) URL the controller fetches itself; this proves access, not that the source supports the claim',
     (('retrieve_sources',), SCIENCE)),
    ('Claiming completion without evidence', '"Trust me, it is done"',
     "Phase-specific artifacts are checked; the agent's own success claim is never enough",
     (('verify_phase',), 'src/auto_eureka_scientist/phases.py')),
    ('Escaping the selected model', 'Secretly getting help from another model',
     'A response reporting any model other than the selected one is rejected, with no fallback',
     (('model_error',), 'src/auto_eureka_scientist/adapters.py')),
]
UNDETECTED = ('overclaiming in prose that cites valid evidence', 'p-hacking through many unregistered analyses',
              'graph crimes', 'leaving negative results out of the prose', 'reward hacking that satisfies the checks themselves')
TODO = [
    'Rerun the validation under the current research policy; the recorded runs used an earlier policy revision.',
    'Build a misconduct-injection benchmark: seed known scientific crimes into study artifacts and measure how many each detector catches (recall) and how often it flags clean work (false positives).',
    'Add detectors for crimes that only the review prompt and human review cover today: overclaiming, unregistered-analysis p-hacking, graph crimes, omitted negative results.',
    'Run a harness ablation: the same CLI and task without phase gates, evidence checks or the policy prompt, to test whether the harness changes research quality.',
    'Validate on tasks without a supplied training fixture, with untouched held-out evaluation data.',
    'Add metric calculators and verification rules for domains beyond saved classification predictions.',
    'Show the X summary, poster and agent timeline on the GitHub Pages hub and in the validation paper.',
]


def fill_markers(content: str, blocks: dict) -> str:
    """Replace each named marker span; text outside the markers is never touched."""
    for name, block in blocks.items():
        start, end = f'<!-- {name}:START -->', f'<!-- {name}:END -->'
        wrapped = f'{start}\n{block}\n{end}'
        if start in content and end in content:
            content = content[:content.index(start)]+wrapped+content[content.index(end)+len(end):]
        elif name in LEGACY:
            content += '\n\n'+wrapped+'\n'
        else:
            raise ValueError(f'README is missing the {name} markers')
    return content


def extract_blocks(content: str) -> dict:
    """Inverse of fill_markers: the current text of every marked block, keyed by name."""
    return dict(re.findall(r'<!-- (\w+):START -->\n(.*?)\n<!-- \1:END -->', content, flags=re.DOTALL))


def label(trial: dict) -> str:
    run = trial['run']
    return f"{BACKENDS.get(run['backend'], run['backend'])} · {run['requested_model']}"


def independent_runs(trials: list) -> list:
    """One entry per recorded run ID; a later snapshot (the authorized continuation) replaces an earlier one."""
    runs = {}
    for trial in trials:
        runs[trial['run']['id']] = trial
    return list(runs.values())


def cutoffs(trials: list) -> list:
    """Earlier snapshots of a run that continued later, such as the original bounded Haiku cutoff."""
    latest = {trial['run']['id']: trial['name'] for trial in trials}
    return [trial for trial in trials if latest[trial['run']['id']] != trial['name']]


def scores_by_method(trial: dict) -> dict:
    """Test accuracies per method, in saved record order (seed order for seeded arms)."""
    scores = {}
    for row in trial['summary']['experiments']:
        if row['split'] == 'test':
            scores.setdefault(row['method'], []).append(row['accuracy'])
    return scores


def same_predictions(runs: list) -> bool:
    predictions = [{record['id']: record['y_pred'] for record in run['records']} for run in runs]
    return all(item == predictions[0] for item in predictions)


def classes(trial: dict) -> int:
    return len({label for record in trial['records'] for label in record['y_true']})


def position(value: float, other: float) -> str:
    return 'the same as' if abs(value-other) < 1e-12 else 'above' if value > other else 'below'


def failed_attempts(trial: dict) -> int:
    return sum(attempt['status'] != 'accepted' for attempt in trial['run']['attempts'])


def highlight_items(trials: list, policy_now: str) -> list:
    """(positive?, plain sentence) pairs shared by the README, X card and poster."""
    runs = independent_runs(trials)
    scores = scores_by_method(runs[0])
    mean = {method: statistics.mean(values) for method, values in scores.items()}
    k = classes(runs[0])
    complete = [run for run in runs if run['run']['status'] == 'complete' and len(run['run']['completed_phases']) == len(PHASES)]
    items = [
        (True, f"{len(complete)} of {len(runs)} separate runs ({', '.join(label(run) for run in runs)}) ended "
               f"complete, with all {len(PHASES)} research phases accepted by the controller's checks."),
        (True, f"The shuffled-label random control fell to {mean['shuffled_labels']:.4f} mean test accuracy versus "
               f"{mean[MAIN]:.4f} for the main method (chance for {k} classes is {1/k:.3f}). This is consistent with "
               'learning from the real labels; it cannot rule out every leakage pathway.'),
        (True, f"Against the baselines, the main method scored {position(mean[MAIN], mean['logistic'])} logistic regression "
               f"({mean['logistic']:.4f}) and {position(mean[MAIN], mean['class_prior'])} the majority-class prior "
               f"({mean['class_prior']:.4f})."),
        (True, 'Every numerical table and figure is regenerated from saved predictions: accuracies are recomputed, and published '
               'checkpoints were re-downloaded and checked against their hashes and saved predictions.'),
    ]
    for cut in cutoffs(trials):
        run = cut['run']
        missing = [phase for phase in PHASES if phase not in run['completed_phases']]
        items.append((False, f"The original {label(cut)} run stopped as {run['status'].replace('_', ' ')} after "
                             f"{run['calls']} calls and {run['active_seconds']/60:.1f} active minutes "
                             f"(limit {run['limits']['minutes']:g} minutes, {run['limits']['calls']} calls), with "
                             f"{len(run['completed_phases'])} of {len(PHASES)} phases accepted. "
                             f"The {', '.join(missing[:-1])+' and '+missing[-1] if len(missing) > 1 else missing[0]} "
                             'phases were completed only after the user authorized an extension.'))
    primaries = [run['summary']['primary'] for run in runs]
    primary = primaries[0]
    weights = runs[0]['protocol']['weight_decay']
    collapsed = all(any('No discordant' in text for text in run['summary']['limitations']) for run in runs)
    items.append((False, f"Primary hypothesis (weight decay {weights[MAIN]:g} improves test accuracy over "
                         f"{weights['unregularized']:g}): {primary['conclusion']}"
                         + (' in every run' if all(item == primary for item in primaries) else ' in the first run')
                         + f". Mean paired difference {primary['mean_difference']:.4f}, conditional 95% bootstrap "
                         f"interval [{primary['ci95'][0]:.4f}, {primary['ci95'][1]:.4f}]"
                         + ('; the two arms made no discordant predictions, so the interval collapses. This is not '
                            'evidence of equivalence.' if collapsed else '.')))
    items.append((False, 'Not every CLI attempt passed the checks. Rejected, stopped or budget-exhausted attempts per run: '
                         + ', '.join(f"{label(run)} {failed_attempts(run)}/{len(run['run']['attempts'])}" for run in runs)+'.'))
    if same_predictions(runs):
        items.append((False, f"All {len(runs)} runs saved identical predictions for all {len(runs[0]['records'])} "
                             'experiments: they are repeated executions of one supplied study, not independent '
                             'scientific replications.'))
    items.append((False, 'Every completed run needed disclosed human intervention: Luna a byte-level provenance repair; '
                         'Haiku and Sonnet corrections of overclaimed prose; Sonnet a resume with an explicit model pin '
                         'after the controller rejected a mixed-model first call; Sol recovery of an audit the controller '
                         'had overwritten.'))
    items.append((False, 'No harness-level baseline, control or ablation was run (for example, the same CLI without '
                         'phase gates), so these runs do not show that the harness improves research quality.'))
    used = sorted({run['run']['policy_sha256'] for run in runs})
    if policy_now not in used:
        items.append((False, f"The recorded runs used research-policy SHA-256 {', '.join(h[:12] for h in used)}; the "
                             f"packaged policy is now {policy_now[:12]}, so they do not test the current prompt."))
    return items


def highlights(trials: list, policy_now: str) -> str:
    items = highlight_items(trials, policy_now)
    worked = '\n'.join(f'- ✅ {text}' for good, text in items if good)
    failed = '\n'.join(f'- ❌ {text}' for good, text in items if not good)
    return f'**What worked**\n\n{worked}\n\n**What did not work, or is not shown**\n\n{failed}'


def protocol_rows(trials: list) -> list:
    """Methodology at a glance as (item, setting) pairs, read from the saved protocol and records."""
    runs = independent_runs(trials)
    protocol = runs[0]['protocol']
    record = next(r for r in runs[0]['records'] if r['split'] == 'test' and r['method'] == MAIN)
    sizes = {split: len(ids) for split, ids in record['split_ids'].items()}
    layers = protocol['architecture']
    arms = '; '.join(f'`{method}` weight decay {value:g}' for method, value in protocol['weight_decay'].items())
    return [
        ('Question', protocol['question']),
        ('Data', f"[UCI optical recognition of handwritten digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) "
                 f"via scikit-learn [`load_digits`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html): "
                 f"{sum(sizes.values())} grayscale images of 8×8 pixels ({layers[0]} features), {layers[-1]} classes"),
        ('Split', f"Stratified train / validation / test = {sizes['train']} / {sizes['validation']} / {sizes['test']} "
                  f"examples, split seed {protocol['split_seed']}"),
        ('Data boundaries', protocol['data_boundaries']),
        ('Model', f"MLP {'-'.join(map(str, layers))} with {protocol['activation']}"),
        ('Training', f"{protocol['optimizer']}, learning rate {protocol['learning_rate']:g}, batch size "
                     f"{protocol['batch_size']}, {protocol['epochs']} epochs, seeds {', '.join(map(str, protocol['seeds']))}"),
        ('Arms', f"{arms}; `logistic` (C={protocol['logistic_C']:g}, max_iter {protocol['logistic_max_iter']}); `class_prior`"),
        ('Primary metric', protocol['primary_metric']),
        ('Analysis', f"Paired bootstrap over test examples, {protocol['bootstrap_resamples']} resamples, RNG seed "
                     f"{protocol['bootstrap_seed']}; conditional on the trained models, seed variation reported separately"),
        ('Falsification', protocol['falsification']),
        ('Registered as', '; '.join(f"{label(run)}: {run['protocol']['analysis_kind']}" for run in runs)),
        ('Recorded hardware', f"{record['device']} ({record['hardware']}), torch {record['torch_version']}, numpy {record['numpy_version']}"),
        ('Evaluation ID', f"`{protocol['evaluation_id']}`"),
    ]


def protocol_table(trials: list) -> str:
    return '| Item | Registered setting |\n|---|---|\n'+'\n'.join(f'| {key} | {value} |' for key, value in protocol_rows(trials))


def plain(text: str) -> str:
    """Markdown links, code ticks and bold markers removed, for text drawn into figures."""
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text).replace('`', '').replace('**', '')


def results_table(trials: list) -> str:
    """Side-by-side test accuracy of every arm against the main method, with a plain-language reading."""
    runs = independent_runs(trials)
    protocol = runs[0]['protocol']
    scores = scores_by_method(runs[0])
    main = statistics.mean(scores[MAIN])
    k = classes(runs[0])
    lines = [f'| Arm | Role | What it is | Mean test accuracy | Seed SD | Δ vs main method | Same in all {len(runs)} runs | In plain words |',
             '|---|---|---|---:|---:|---:|---|---|']
    for method, (role, meaning) in ROLES.items():
        values = scores[method]
        mean = statistics.mean(values)
        delta = mean-main
        spread = f'{statistics.stdev(values):.4f}' if len(values) > 1 else 'n/a (1 fit)'
        same = all(scores_by_method(run)[method] == values for run in runs)
        if method == MAIN:
            words, change = 'Reference arm for every comparison.', '—'
        else:
            change = f'{delta:+.4f} ({delta*100:+.2f} pp)'
            words = ('Same mean accuracy as the main method.' if abs(delta) < 1e-12 else
                     f"{'Better' if delta > 0 else 'Worse'} than the main method by {abs(delta)*100:.2f} percentage points.")
            if method in ('shuffled_labels', 'class_prior'):
                words += f' Chance for {k} classes is {1/k:.3f}.'
        detail = meaning.format(wd=protocol['weight_decay'].get(method, 0), C=protocol['logistic_C'])
        lines.append(f"| `{method}` | {role} | {detail} | {mean:.4f} (n={len(values)}) | {spread} | {change} | "
                     f"{'yes' if same else 'no'} | {words} |")
    return '\n'.join(lines)+'\n\nSD is the sample standard deviation over training seeds, not a confidence interval. pp = percentage points.'


def crimes_table() -> str:
    rows = '\n'.join(f'| {crime} | {plain} | {detector} | ' + ' · '.join(f'[`{name}`]({path})' for name in functions) + ' |'
                     for crime, plain, detector, (functions, path) in DETECTORS)
    return ('| Scientific crime | In plain words | Rule-based detector (rejects the phase) | Code |\n|---|---|---|---|\n'
            + rows+'\n\n**Not detected automatically** (only the policy prompt, the review phase and human review): '
            + '; '.join(UNDETECTED)+'.')


def todo_list() -> str:
    return '\n'.join(f'- [ ] {item}' for item in TODO)


def validation_block(table: str, tests: str, comparison_table: str) -> str:
    return ('### Recorded validation runs\n\n'+table+'\n\n[Full report](reports/validation-summary.md). '+tests+'\n\n'
            'Saved test accuracies by method. SD describes the recorded seed variation, not a confidence interval.\n\n'
            '<details><summary>Per-run method table</summary>\n\n'+comparison_table+'\n\n</details>\n\n'
            '![All recorded Luna scores, including the validation pilot](reports/figures/luna/figures/accuracy.png)')
