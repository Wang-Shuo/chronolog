"""Verify preserved source identity, review gates and the six original P0 examples."""
from pathlib import Path
import argparse
import gzip
import json
import subprocess
import sys
import frontmatter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from _scripts.collect import load_sources
from _scripts.editorial import load_editorial, key_moments
from _scripts.extract import load_theme_vocabulary
from _scripts.history import read_history
from _scripts.semantic_review import load_semantic_reviews, source_fingerprint, valid_theme_review
from _scripts.writer import extract_machine_regions

OUT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, default=OUT / 'archive-verification.json')
args = parser.parse_args()
baseline = json.loads(gzip.decompress((OUT / 'before-source-fingerprints.json.gz').read_bytes()))
products = {s['name'] for s in load_sources(ROOT / '_scripts/sources.yaml')}
releases, cards, pending = read_history(ROOT, products)
active = {c['card_id']: c for c in cards}
all_records, paths = {}, {}
for path in (ROOT / 'Changes').rglob('*.md'):
    post = frontmatter.load(path)
    card = post.get('record')
    if card:
        all_records[card['card_id']] = card
        paths[card['card_id']] = str(path.relative_to(ROOT))
errors = []
for cid, old in baseline.items():
    card = all_records.get(cid)
    if not card or source_fingerprint(card) != old['source_sha256'] or card['slug'] != old['slug']:
        errors.append(f'Changed source evidence/identity/slug: {cid}')
tracked = subprocess.check_output(['git', 'ls-files', '--', 'Changes'], cwd=ROOT, text=True).splitlines()
errors += [f'Removed tracked archive path: {name}' for name in tracked if not (ROOT / name).is_file()]
coverage_before = json.loads((OUT / 'coverage-before-refresh.json').read_text())
coverage_after = {p.stem: frontmatter.load(p).get('coverage', {}) for p in (ROOT / 'Products').glob('*.md')}
if coverage_before != coverage_after:
    errors.append('Source coverage/acquisition metadata changed during offline refresh')
examples = json.loads((OUT / 'original-six.json').read_text())
for case in examples:
    cid = case['card_id']; expected = case['expected']; card = active.get(cid)
    actual = card['theme'] if card else 'skip'
    case.update(actual=actual, path=paths[cid], passed=actual == expected)
    if actual != expected:
        errors.append(f'Original P0 example not corrected: {cid}')
    if expected == 'skip' and not frontmatter.load(ROOT / paths[cid]).get('superseded'):
        errors.append(f'Retired example lost its superseded marker: {cid}')
vocab = load_theme_vocabulary(ROOT / '_scripts/themes.yaml')
reviews = load_semantic_reviews(ROOT, vocab)
for cid, review in reviews.items():
    card = active.get(cid)
    if review['theme'] == 'skip':
        if card:
            errors.append(f'Reviewed non-event still active: {cid}')
    elif card is None or card['theme'] != review['theme'] or not valid_theme_review(card):
        errors.append(f'Editorial theme decision not applied: {cid}')
moments, warnings = key_moments(load_editorial(ROOT), cards, releases)
if warnings:
    errors.extend(str(w) for w in warnings)
if sum(map(len, moments.values())) != 25:
    errors.append('Expected 25 validated capability nodes')
for theme in vocab:
    path = ROOT / 'Themes' / f'{theme}.md'
    if not path.exists():
        continue
    regions = extract_machine_regions(frontmatter.load(path).content)
    timeline = regions['timeline']
    expected_reviewed = {c['card_id'] for c in cards if c['theme'] == theme and valid_theme_review(c)}
    if expected_reviewed and '### Reviewed classifications' not in timeline:
        errors.append(f'Reviewed timeline missing: {theme}')
    if theme not in moments and 'No capability evidence has been verified' not in regions['moments']:
        errors.append(f'Automatic fallback in capability comparison: {theme}')
result = {
    'original_source_records_checked': len(baseline), 'source_identity_and_quotes_preserved': not any('source evidence' in e for e in errors),
    'tracked_archive_paths_preserved': all((ROOT / name).is_file() for name in tracked),
    'source_coverage_unchanged': coverage_before == coverage_after,
    'active_releases': len(releases), 'active_cards': len(cards), 'retired_original_cards': len(set(baseline) - set(active)),
    'pending_extraction_review': len(pending), 'semantic_decisions': len(reviews),
    'active_reviewed_classifications': sum(bool(valid_theme_review(c)) for c in cards),
    'capability_reviews': {theme: len(items) for theme, items in moments.items()},
    'examples': examples, 'errors': errors,
}
args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k:v for k,v in result.items() if k != 'examples'}, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors))
