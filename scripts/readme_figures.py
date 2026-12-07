"""README figures from saved validation evidence: X card, NeurIPS poster, agent timeline, examples, comparison.

Local context: Matplotlib drawings that read only the trial list from summarize_validation.collect() and the
authored text constants in readme_blocks.py. No value is typed into a figure by hand.
Global context: summarize_validation.build() writes these files to docs/images for README.md; the poster and
X card reuse the same chart functions as the standalone figures, so every view shows the same numbers.
Sources:
- Diagram primitives (boxes, text, arrows) are reused from src/auto_eureka_scientist/architecture.py.
- Animated GIF export: https://matplotlib.org/stable/api/_as_gen/matplotlib.animation.PillowWriter.html
  and https://matplotlib.org/stable/api/_as_gen/matplotlib.animation.FuncAnimation.html
- Colour-blind-safe Okabe-Ito palette: https://jfly.uni-koeln.de/color/
- Digit images: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html
- NeurIPS 2026 main-conference poster, 140 cm x 90 cm landscape: https://neurips.cc/Conferences/2026/PosterInstructions
- X single-image posts, 16:9 at 1600 x 900: https://skedsocial.com/blog/twitter-post-size-guide
"""
from datetime import datetime
import hashlib
import statistics
import textwrap

from auto_eureka_scientist.architecture import BLUE, Diagram, INK, MUTED, PHASE_DETAILS, RUNTIME, TEAL, VIOLET
from auto_eureka_scientist.contracts import PHASES
import readme_blocks as rb

OKABE = {'green': '#009E73', 'vermillion': '#D55E00', 'orange': '#E69F00', 'blue': '#0072B2',
         'sky': '#56B4E9', 'purple': '#CC79A7', 'grey': '#999999'}
STATUS_COLORS = {'accepted': OKABE['green'], 'failed': OKABE['vermillion'], 'stopped': OKABE['grey'],
                 'budget_exhausted': OKABE['orange']}
ARM_COLORS = {'regularized': OKABE['blue'], 'unregularized': OKABE['sky'], 'sensitivity': OKABE['purple'],
              'shuffled_labels': OKABE['vermillion'], 'logistic': OKABE['orange'], 'class_prior': OKABE['grey']}
REPOSITORY = 'github.com/BurnyCoder/auto-eureka-scientist-agent-harness'
POINT = 0.72  # One Diagram coordinate unit is 0.01 inch, i.e. 0.72 typographic points.


def digits_dataset(expected_sha: str):
    """8x8 digit images, refusing data that differ from the arrays the trials hashed.

    The hash repeats resources/digits_study.py exactly: float32 pixels divided by 16, then int64 labels.
    """
    import numpy as np
    from sklearn.datasets import load_digits
    data = load_digits()
    x, y = data.data.astype(np.float32)/16, data.target.astype(np.int64)
    if hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest() != expected_sha:
        raise ValueError('The installed scikit-learn digits differ from the data used by the recorded trials')
    return data.images, y


def seed0_records(trial: dict) -> dict:
    """The seed-0 test record of every registered arm, keyed by method."""
    return {method: next(r for r in trial['records'] if r['method'] == method and r['split'] == 'test' and r['seed'] == 0)
            for method in rb.ROLES}


def attempt_bars(trial: dict) -> list:
    """(phase row, start minute, duration minutes, status), with attempts laid end to end in saved order."""
    bars, clock = [], 0.0
    for attempt in trial['run']['attempts']:
        if attempt['phase'] not in PHASES:
            continue
        minutes = (datetime.fromisoformat(attempt['ended'])-datetime.fromisoformat(attempt['started'])).total_seconds()/60
        bars.append((PHASES.index(attempt['phase']), clock, minutes, attempt['status']))
        clock += minutes
    return bars


def style(ax, size):
    ax.tick_params(labelsize=size, colors=INK)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    ax.set_facecolor('white')


def draw_comparison(ax, trials, size=10, roles=True):
    """Per-seed test accuracies (dots) and their mean (bar) for every arm, on a full 0-1 accuracy axis."""
    run = rb.independent_runs(trials)[0]
    scores = rb.scores_by_method(run)
    k = rb.classes(run)
    for row, method in enumerate(rb.ROLES):
        values, color = scores[method], ARM_COLORS[method]
        mean = statistics.mean(values)
        ax.scatter(values, [row]*len(values), s=size*5, facecolors='none', edgecolors=color, linewidths=1.5, zorder=3)
        ax.plot([mean, mean], [row-.32, row+.32], color=color, linewidth=3, solid_capstyle='butt', zorder=4)
        ax.text(mean, row-.36, f'{mean:.4f}', ha='center', va='bottom', fontsize=size*.85, color=INK)
    ax.axvline(1/k, color=MUTED, linestyle=':', linewidth=1)
    ax.text(1/k+.01, -.62, f'chance = 1/{k}', fontsize=size*.8, color=MUTED, va='center')
    ax.set(xlim=(0, 1), ylim=(len(rb.ROLES)-.5, -.8), yticks=range(len(rb.ROLES)))
    ax.set_yticklabels([f'{method}\n{role}' if roles else method for method, (role, _) in rb.ROLES.items()], fontsize=size*.85)
    ax.set_xlabel('Test accuracy (fraction correct)', fontsize=size)
    ax.grid(axis='x', alpha=.25)
    style(ax, size*.85)


def draw_phase_bars(ax, trials, size=10, short=False):
    """Accepted phases per recorded snapshot, with calls and active minutes printed beside each bar."""
    cut = {trial['name'] for trial in rb.cutoffs(trials)}
    for row, trial in enumerate(trials):
        run = trial['run']
        done = len(run['completed_phases'])
        ax.barh(row, done, height=.6, color=OKABE['green'] if run['status'] == 'complete' else OKABE['orange'])
        ax.text(len(PHASES)+.2, row, f"{done}/{len(PHASES)} · {run['calls']} calls · {run['active_seconds']/60:.0f} min",
                va='center', fontsize=size*.85, color=INK)
    ax.axvline(len(PHASES), color=MUTED, linestyle=':', linewidth=1)
    ax.set(xlim=(0, len(PHASES)*2.05), ylim=(len(trials)-.5, -.5), yticks=range(len(trials)), xticks=range(0, len(PHASES)+1, 2))
    names = [t['run']['requested_model'] if short else rb.label(t) for t in trials]
    ax.set_yticklabels([name+(' (original cutoff)' if t['name'] in cut else '') for name, t in zip(names, trials)], fontsize=size*.85)
    ax.set_xlabel('Accepted research phases (of 8)', fontsize=size)
    style(ax, size*.85)


def draw_timeline(axes, trials, until=None, size=9):
    """One panel per run: each CLI attempt as a bar in its phase row, coloured by the controller's verdict."""
    runs = rb.independent_runs(trials)
    cut = {trial['run']['id']: len(trial['run']['attempts']) for trial in rb.cutoffs(trials)}
    horizon = max(sum(bar[2] for bar in attempt_bars(run)) for run in runs)
    for ax, run in zip(axes, runs):
        ax.clear()
        bars = attempt_bars(run)
        for phase, start, minutes, status in bars:
            if until is not None and start >= until:
                break
            width = minutes if until is None else min(minutes, until-start)
            ax.barh(phase, width, left=start, height=.72, color=STATUS_COLORS.get(status, OKABE['grey']),
                    edgecolor='white', linewidth=.5)
        if run['run']['id'] in cut:
            boundary = sum(bar[2] for bar in bars[:cut[run['run']['id']]])
            if until is None or boundary <= until:
                ax.axvline(boundary, color=INK, linestyle='--', linewidth=1)
                ax.text(boundary+horizon*.008, -.4, f"original budget exhausted\n(after attempt {cut[run['run']['id']]})",
                        fontsize=size*.8, color=INK, va='top')
        done = run['run']
        ax.set_title(f"{rb.label(run)}: {done['status']}, {len(done['completed_phases'])}/{len(PHASES)} phases, "
                     f"{len(done['attempts'])} attempts", fontsize=size, loc='left', color=INK)
        ax.set(xlim=(0, horizon*1.02), ylim=(len(PHASES)-.5, -.5), yticks=range(len(PHASES)))
        ax.set_yticklabels(PHASES, fontsize=size*.8)
        ax.grid(axis='x', alpha=.25)
        style(ax, size*.8)
    axes[-1].set_xlabel('Cumulative CLI-attempt minutes (attempt durations end to end; excludes checks, publication, downtime)',
                        fontsize=size*.9)


def status_legend(fig, size=9, **where):
    from matplotlib.patches import Patch
    handles = [Patch(color=color, label=status.replace('_', ' ')) for status, color in STATUS_COLORS.items()]
    fig.legend(handles=handles, ncol=len(handles), frameon=False, fontsize=size, **where)


def timeline_figure(trials, destination):
    """Static timeline PNG plus an animated GIF that replays the same saved attempts over time."""
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    runs = rb.independent_runs(trials)
    fig, axes = plt.subplots(len(runs), 1, figsize=(12, 2.2*len(runs)+1.2), sharex=True, facecolor='white')
    fig.suptitle('Agent research runs replayed from saved attempt records (bar = one CLI call)', fontsize=13, color=INK)
    status_legend(fig, loc='upper center', bbox_to_anchor=(.5, .955))
    fig.subplots_adjust(left=.12, right=.98, top=.87, bottom=.08, hspace=.55)
    draw_timeline(axes, trials)
    fig.savefig(destination/'agent-timeline.png', dpi=110)
    horizon = max(sum(bar[2] for bar in attempt_bars(run)) for run in runs)
    clock = fig.text(.98, .965, '', ha='right', fontsize=11, color=TEAL, weight='bold')
    frames = [horizon*(i+1)/48 for i in range(48)]+[None]*16  # 48 growth frames, then a held final frame.

    def update(until):
        draw_timeline(axes, trials, until)
        clock.set_text(f'{(horizon if until is None else until):.0f} min')
        return []

    FuncAnimation(fig, update, frames=frames, blit=False).save(destination/'agent-timeline.gif', writer=PillowWriter(fps=10), dpi=80)
    plt.close(fig)


def comparison_figure(trials, destination):
    import matplotlib.pyplot as plt
    runs = rb.independent_runs(trials)
    fig, ax = plt.subplots(figsize=(11, 5.6), facecolor='white')
    same = rb.same_predictions(runs)
    draw_comparison(ax, trials, size=11)
    ax.set_title(f"Test accuracy by arm{f', identical in all {len(runs)} runs' if same else f' ({rb.label(runs[0])})'}: "
                 'circles = training seeds, bar = mean', fontsize=12, color=INK, loc='left')
    fig.tight_layout()
    fig.savefig(destination/'method-comparison.png', dpi=130)
    plt.close(fig)


def examples_figure(trials, destination):
    """Real test digits with the true label and every arm's seed-0 prediction (green correct, red wrong).

    Selection is fixed in advance: the first eight test examples in saved order, and the complete set of
    test examples the main method misclassified. No example is chosen by inspecting the figure.
    """
    import matplotlib.pyplot as plt
    records = seed0_records(rb.independent_runs(trials)[0])
    main = records[rb.MAIN]
    images, _ = digits_dataset(main['dataset_sha256'])
    errors = [i for i, (truth, guess) in enumerate(zip(main['y_true'], main['y_pred'])) if truth != guess]
    panels = [('A  First 8 test examples in saved split order (no selection)', list(range(8))),
              (f"B  All {len(errors)} test examples the main method ({main['id']}) got wrong (complete set)", errors)]
    width = max(len(columns) for _, columns in panels)
    fig, axes = plt.subplots(len(panels), 1, figsize=(2.6+.86*width, 8.2), facecolor='white')
    for ax, (title, columns) in zip(axes, panels):
        ax.axis('off')
        ax.set(xlim=(-2.4, width), ylim=(1.25+.42*len(records), -.3))
        ax.set_title(title, loc='left', fontsize=11, color=INK)
        ax.text(-.15, 1.05, 'true label', ha='right', va='center', fontsize=9, color=INK, weight='bold')
        for row, method in enumerate(records):
            ax.text(-.15, 1.47+.42*row, f'{method} · {rb.ROLES[method][0].lower()}', ha='right', va='center', fontsize=8.5, color=INK)
        for column, position in enumerate(columns):
            ax.imshow(images[main['example_ids'][position]], cmap='gray_r', extent=(column, column+.82, .82, 0), vmin=0, vmax=16)
            ax.text(column+.41, -.08, f"ID {main['example_ids'][position]}", ha='center', fontsize=7, color=MUTED)
            ax.text(column+.41, 1.05, str(main['y_true'][position]), ha='center', va='center', fontsize=10, color=INK, weight='bold')
            for row, record in enumerate(records.values()):
                guess = record['y_pred'][position]
                correct = guess == record['y_true'][position]
                ax.text(column+.41, 1.47+.42*row, str(guess), ha='center', va='center', fontsize=9, color=INK,
                        bbox={'boxstyle': 'round,pad=.25', 'facecolor': '#e3f3ec' if correct else '#fbe1d3',
                              'edgecolor': OKABE['green'] if correct else OKABE['vermillion'], 'linewidth': .8})
    fig.suptitle('Concrete inputs and outputs: real 8×8 test digits, ground-truth label and each arm\'s seed-0 prediction',
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(destination/'digit-examples.png', dpi=110)
    plt.close(fig)


def inset(drawing, x, y, width, height):
    """Matplotlib axes placed in the Diagram's top-left pixel grid."""
    return drawing.fig.add_axes((x/drawing.width, 1-(y+height)/drawing.height, width/drawing.width, height/drawing.height))


def flow(drawing, x, y, text, size, width, color=INK, weight='normal', spacing=1.32, gap=0.0):
    """Wrap text to a column width, draw it, and return the y coordinate below it."""
    lines = textwrap.fill(rb.plain(text), max(12, int(width*POINT/(.56*size))))
    drawing.text(x, y, lines, size, color, weight, linespacing=spacing)
    return y+(lines.count('\n')+1)*size*spacing/POINT+gap


def fits(y, bottom):
    """Fail loudly instead of publishing a poster whose text runs past its column."""
    if y > bottom-30:
        raise ValueError(f'Poster column overflows by {y-bottom+30:.0f} units; shorten its text')


def caveats(trials, policy_now):
    """Short caveat list for the X card and poster; conditional items are computed from the evidence."""
    runs = rb.independent_runs(trials)
    items = ['fixed supplied study']
    if rb.same_predictions(runs):
        items.append(f'identical predictions in all {len(runs)} runs')
    items += ['disclosed human repairs', 'no harness ablation yet']
    if policy_now not in {run['run']['policy_sha256'] for run in runs}:
        items.append('runs used an earlier policy revision')
    return items


def summary_card(trials, destination, policy_now):
    """One 1600 x 900 image for an X/Twitter post: question, method, outcomes, measurements, caveats."""
    runs = rb.independent_runs(trials)
    primary = runs[0]['summary']['primary']
    drawing = Diagram(1600, 900)
    drawing.text(54, 30, 'AUTO EUREKA SCIENTIST  /  THE PROJECT IN ONE IMAGE', 11, TEAL, 'bold')
    drawing.text(54, 54, 'How to force agents to do proper science?', 30, INK, 'bold')
    drawing.text(54, 112, 'One coding CLI per run, 8 evidence-gated research phases, and rule-based detectors for scientific crimes. '
                          'Code, not the agent, decides when a phase is done.', 12.5, MUTED)
    columns = [(54, 'THE LOOP', TEAL), (554, 'WHAT HAPPENED', BLUE), (1054, 'WHAT THE AGENTS MEASURED', VIOLET)]
    for x, title, color in columns:
        drawing.box(x, 160, 470, 565)
        drawing.text(x+22, 176, title, 11, color, 'bold')
    for index, key in enumerate(PHASES):
        y = 212+index*36
        drawing.box(76, y, 30, 24, PHASE_DETAILS[key][3], PHASE_DETAILS[key][3], 6)
        drawing.text(91, y+4, f'{index+1:02}', 9, 'white', 'bold', ha='center')
        drawing.text(118, y+2, PHASE_DETAILS[key][0].replace('\n', ' '), 13, INK)
    y = flow(drawing, 76, 512, 'Detectors reject the phase on:', 11, 425, TEAL, 'bold')
    flow(drawing, 76, y+2, ', '.join(crime.split(':')[0] for crime, *_ in rb.DETECTORS)+'.', 10.5, 425, MUTED)
    draw_phase_bars(inset(drawing, 700, 205, 200, 280), trials, size=9, short=True)
    flow(drawing, 576, 540, 'Rejected or stopped attempts: '+', '.join(
        f"{run['run']['requested_model']} {rb.failed_attempts(run)}/{len(run['run']['attempts'])}" for run in runs)+'.', 11, 425, INK)
    flow(drawing, 576, 612, 'Every completed run still needed a disclosed human repair: provenance bytes, overclaimed prose, '
         'a model pin or a recovered audit.', 11, 425, MUTED)
    draw_comparison(inset(drawing, 1160, 205, 340, 300), trials, size=8, roles=False)
    flow(drawing, 1076, 580, f"Weight decay helps? {primary['conclusion']}: paired difference {primary['mean_difference']:.4f}, "
                             f"95% CI [{primary['ci95'][0]:.4f}, {primary['ci95'][1]:.4f}]. The shuffled-label control "
                             'falls to chance, consistent with learning from the real labels.', 11, 425, INK)
    drawing.box(54, 748, 1470, 112, INK, INK)
    drawing.text(78, 764, 'CAVEATS', 10, '#8bddd5', 'bold')
    flow(drawing, 78, 788, ' · '.join(caveats(trials, policy_now)), 11.5, 1420, 'white')
    drawing.text(78, 826, REPOSITORY, 12, '#8bddd5')
    drawing.fig.savefig(destination/'summary-x.png', dpi=100)
    drawing.plt.close(drawing.fig)


def poster(trials, destination, policy_now):
    """NeurIPS 2026 main-conference poster at true print size (140 cm x 90 cm landscape)."""
    width, height = round(140/2.54*100), round(90/2.54*100)
    drawing = Diagram(width, height)
    drawing.text(120, 90, 'AUTO EUREKA SCIENTIST  ·  POSTER', 34, TEAL, 'bold')
    drawing.text(120, 150, 'Forcing coding agents through evidence-gated research cycles', 92, INK, 'bold')
    drawing.text(120, 320, 'Libor “Burny” Burian  ·  Hypercurious Lab', 44, MUTED)
    drawing.text(120, 410, 'How to force agents to do proper science? Make them reward hack less, commit fewer scientific crimes, '
                           'and check themselves.', 38, TEAL)
    drawing.text(width-120, 330, REPOSITORY, 34, BLUE, ha='right')
    column, gap, top, bottom = 1250, 90, 560, height-100
    xs = [120+i*(column+gap) for i in range(4)]
    titles = ['1  Motivation and method', '2  Detectors and study design', '3  Results', '4  Findings and next steps']
    for x, title in zip(xs, titles):
        drawing.box(x, top, column, bottom-top, radius=30)
        drawing.text(x+50, top+40, title, 50, INK, 'bold')
    inner = column-100
    # Column 1: motivation, the eight phases and the execution loop.
    y = flow(drawing, xs[0]+50, top+160, 'Coding agents can claim a study is finished, change hypotheses after seeing results, or '
             'report numbers nobody recomputed. This harness makes completion and failure inspectable: one selected CLI works in '
             'fresh contexts, and a deterministic controller checks evidence before it accepts any phase.', 32, inner, gap=50)
    for index, key in enumerate(PHASES):
        title, body, note, color = PHASE_DETAILS[key]
        drawing.box(xs[0]+50, y, 76, 56, color, color, 14)
        drawing.text(xs[0]+88, y+9, f'{index+1:02}', 26, 'white', 'bold', ha='center')
        drawing.text(xs[0]+150, y+4, title.replace('\n', ' '), 34, INK, 'bold')
        y = flow(drawing, xs[0]+150, y+64, body.replace('\n', ' · '), 25, inner-100, MUTED, gap=34)
    y = flow(drawing, xs[0]+50, y+20, 'Every phase runs the same loop', 30, inner, TEAL, 'bold', gap=8)
    y = flow(drawing, xs[0]+50, y, ' → '.join(name for name, *_ in RUNTIME)+'. Failed checks return to the same CLI for a '
         'bounded targeted repair; SQLite keeps attempts, budgets and receipts so runs resume after interruption.', 27, inner, MUTED)
    fits(y, bottom)
    # Column 2: rule-based detectors, then the registered validation protocol.
    y = top+160
    for crime, plain, detector, (functions, _) in rb.DETECTORS:
        y = flow(drawing, xs[1]+50, y, crime, 25, inner, INK, 'bold', gap=2)
        y = flow(drawing, xs[1]+50, y, f"{detector} ({', '.join(functions)})", 21, inner, MUTED, gap=10)
    y = flow(drawing, xs[1]+50, y+6, 'Not detected automatically: '+'; '.join(rb.UNDETECTED)+'.', 23, inner, OKABE['vermillion'], gap=40)
    drawing.text(xs[1]+50, y, 'Validation study (supplied fixture)', 32, TEAL, 'bold')
    y += 66
    for key, value in rb.protocol_rows(trials):
        if key in ('Data', 'Split', 'Model', 'Training', 'Arms', 'Primary metric', 'Analysis'):
            y = flow(drawing, xs[1]+50, y, f'{key}: {value}', 22, inner, INK, gap=10)
    fits(y, bottom)
    # Column 3: the three shared charts.
    drawing.text(xs[2]+50, top+160, 'Accepted phases per recorded run', 30, TEAL, 'bold')
    draw_phase_bars(inset(drawing, xs[2]+330, top+230, 860, 520), trials, size=22, short=True)
    drawing.text(xs[2]+50, top+870, 'Every CLI attempt, coloured by the controller verdict', 30, TEAL, 'bold')
    runs = rb.independent_runs(trials)
    slot = 1050/len(runs)
    axes = [inset(drawing, xs[2]+230, top+960+i*slot, 960, slot-110) for i in range(len(runs))]
    draw_timeline(axes, trials, size=14)
    status_legend(drawing.fig, size=20, loc='upper left', bbox_to_anchor=((xs[2]+50)/width, 1-(top+2080)/height))
    drawing.text(xs[2]+50, top+2180, 'Test accuracy by arm (circles = seeds, bar = mean)', 30, TEAL, 'bold')
    draw_comparison(inset(drawing, xs[2]+330, top+2260, 860, bottom-top-2330), trials, size=18, roles=False)
    # Column 4: generated findings, then planned work and links.
    y = top+160
    for good, text in rb.highlight_items(trials, policy_now):
        drawing.text(xs[3]+50, y, '✓' if good else '✗', 30, OKABE['green'] if good else OKABE['vermillion'], 'bold')
        y = flow(drawing, xs[3]+100, y, text, 21, inner-50, INK, gap=14)
    y = flow(drawing, xs[3]+50, y+20, 'Next steps', 32, inner, TEAL, 'bold', gap=10)
    for item in rb.TODO:
        y = flow(drawing, xs[3]+50, y, '• '+item, 20, inner, MUTED, gap=8)
    fits(y, bottom)
    drawing.fig.savefig(destination/'poster.png', dpi=60)
    drawing.fig.savefig(destination/'poster.svg', metadata={'Date': None, 'Title': 'Auto Eureka Scientist poster'})
    drawing.plt.close(drawing.fig)


def render_readme_figures(trials, destination, policy_now=None):
    """Write every README figure; numbers come from trials, text from readme_blocks constants."""
    import matplotlib
    matplotlib.use('Agg')
    from auto_eureka_scientist.policy import policy_hash
    policy_now = policy_now or policy_hash()
    destination.mkdir(parents=True, exist_ok=True)
    rc = {'font.family': 'DejaVu Sans', 'svg.hashsalt': 'auto-eureka-readme', 'svg.fonttype': 'none'}
    with matplotlib.rc_context(rc):
        comparison_figure(trials, destination)
        examples_figure(trials, destination)
        timeline_figure(trials, destination)
        summary_card(trials, destination, policy_now)
        poster(trials, destination, policy_now)
