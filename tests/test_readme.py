"""README contracts: generated sections equal the saved-evidence generator and links resolve.

Local context: the README mixes authored prose with blocks between <!-- NAME:START/END --> markers.
Global context: the user's policy requires every public number to come from a script reading saved
results (reports/validation-data). These tests fail when README numbers drift from that generator.
"""
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
# The README builders live beside summarize_validation.py, which is run as a script, not a package.
sys.path.insert(0, str(ROOT/'scripts'))


def test_fill_markers_replaces_only_marked_spans():
    from readme_blocks import fill_markers
    text = 'intro\n<!-- A:START -->old<!-- A:END -->\nmiddle\n<!-- B:START -->\nold\n<!-- B:END -->\nend'
    # Each block is rewritten as START, content, END on separate lines; text outside is untouched.
    assert fill_markers(text, {'A': 'new a', 'B': 'new b'}) == (
        'intro\n<!-- A:START -->\nnew a\n<!-- A:END -->\nmiddle\n<!-- B:START -->\nnew b\n<!-- B:END -->\nend')


def test_fill_markers_requires_markers_except_legacy_validation():
    from readme_blocks import fill_markers
    with pytest.raises(ValueError):
        fill_markers('no markers here', {'HIGHLIGHTS': 'x'})
    # VALIDATION predates the other blocks and keeps its historical append behaviour.
    assert fill_markers('text', {'VALIDATION': 'x'}).endswith('<!-- VALIDATION:START -->\nx\n<!-- VALIDATION:END -->\n')


def test_readme_relative_links_exist():
    text = (ROOT/'README.md').read_text(encoding='utf-8')
    # `](target)` catches plain links, images and nested image links; HTML attributes catch <img>/<a>.
    targets = re.findall(r'\]\(([^)\s]+)\)', text) + re.findall(r'(?:src|href)="([^"]+)"', text)
    local = [target for target in targets if not re.match(r'[a-z][a-z0-9+.-]*:|#', target)]
    missing = [target for target in local if not (ROOT/target.split('#')[0]).exists()]
    assert local and not missing


def test_generated_readme_blocks_match_saved_evidence():
    pytest.importorskip('numpy')
    import summarize_validation
    from readme_blocks import extract_blocks
    # Saved snapshots only: the test must never rewrite reports/validation-data from local workspaces.
    trials = summarize_validation.collect(ROOT, refresh=False)
    expected = summarize_validation.readme_sections(ROOT, trials)
    actual = extract_blocks((ROOT/'README.md').read_text(encoding='utf-8'))
    assert set(expected) <= set(actual)
    for name, content in expected.items():
        assert actual[name] == content, f'README block {name} is stale; run scripts/summarize_validation.py'


def test_digit_images_match_the_trial_dataset():
    pytest.importorskip('sklearn')
    import summarize_validation
    from readme_figures import digits_dataset
    trials = summarize_validation.collect(ROOT, refresh=False)
    record = next(r for r in trials[-1]['records'] if r['split'] == 'test')
    images, labels = digits_dataset(record['dataset_sha256'])
    assert images.shape[1:] == (8, 8)
    assert [int(labels[i]) for i in record['example_ids']] == record['y_true']


def test_readme_figures_render_expected_assets(tmp_path):
    pytest.importorskip('matplotlib')
    pytest.importorskip('sklearn')
    from PIL import Image
    import summarize_validation
    from readme_figures import render_readme_figures
    trials = summarize_validation.collect(ROOT, refresh=False)
    render_readme_figures(trials, tmp_path)
    with Image.open(tmp_path/'summary-x.png') as image:
        assert image.size == (1600, 900)
    with Image.open(tmp_path/'poster.png') as image:
        # NeurIPS 2026 main-conference posters are 140 cm x 90 cm landscape.
        assert abs(image.size[0]/image.size[1] - 140/90) < 0.01
    with Image.open(tmp_path/'agent-timeline.gif') as image:
        assert image.n_frames > 10
    for name in ('poster.svg', 'agent-timeline.png', 'digit-examples.png', 'method-comparison.png'):
        assert (tmp_path/name).stat().st_size > 0
