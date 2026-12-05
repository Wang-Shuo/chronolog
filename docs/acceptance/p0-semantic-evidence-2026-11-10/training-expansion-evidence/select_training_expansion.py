"""Predeclare and select additional training evidence, never the final holdout."""
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.common import read_yaml
from _scripts.semantic_model import prepare_request, write_new_json

lab = ROOT / '_pipeline/semantic-lab'
out = lab / 'training-expansion-v1'
evidence = ROOT / 'docs/acceptance/p0-semantic-evidence-2026-11-10'
assert not out.exists()
out.mkdir()
population_path = ROOT / '_pipeline/p0-20261110/before-cards.json'
release_path = ROOT / '_pipeline/p0-refresh-20261110-r5-media/03-merged/releases.json'
population = json.loads(population_path.read_text())
known_ids = {c['card_id'] for c in population}
extra_path = evidence / 'development-exclusions-v2.json'
extra = json.loads(extra_path.read_text())
sources = [
    ROOT / '_scripts/semantic_reviews.yaml',
    ROOT / 'docs/review-2026-11-10/latest-samples.json',
    evidence / 'semantic-calibration.json',
    evidence / 'semantic-review-samples.json',
    evidence / 'semantic-diagnostic-extensions.json',
    evidence / 'confirmatory-sample.json',
    evidence / 'original-six.json',
    extra_path,
]
sources += sorted((ROOT / 'tests').rglob('*.json'))
sources += sorted((ROOT / 'tests').rglob('*.py'))
id_pattern = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*-\d{4}-\d{2}-\d{2}-[a-f0-9]{6,}')
excluded = set()
for path in sources:
    excluded.update(set(id_pattern.findall(path.read_text())) & known_ids)
old_cases = json.loads((evidence / 'confirmatory-sample.json').read_text())['cases']
old_development_releases = {r['card']['source_release'] for r in old_cases}
excluded.update(c['card_id'] for c in population if c['source_release'] in old_development_releases)
protocol = {
    'purpose': 'Additional training labels only; not independent evaluation or a production review registry.',
    'seed': 'p0-semantic-training-expansion-20261111-v1',
    'selection': 'Split original non-digest cards within each product by (date, card_id) at floor(n/2). Remove previously inspected IDs and all old-90 development source releases. Select up to four records per half in ascending SHA256(seed|card_id), at most one per source release per half, always leaving at least two eligible records per half.',
    'target_maximum': 360,
    'annotation_view': 'Product, date, original title, full archived quotations, and source release title. Hide old themes, model predictions, and model rationales.',
    'labels': 'Exactly one frozen taxonomy theme or skip, with a short evidence-based reason. Agent annotation is not independent human signoff.',
    'future_holdout': 'Every selected card is added to development-exclusions-v2 before review. The 180-case final holdout remains unselected.',
    'source_population_sha256': hashlib.sha256(population_path.read_bytes()).hexdigest(),
    'source_releases_sha256': hashlib.sha256(release_path.read_bytes()).hexdigest(),
    'taxonomy_sha256': hashlib.sha256((ROOT / '_scripts/themes.yaml').read_bytes()).hexdigest(),
    'selection_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'existing_exclusions_sha256': hashlib.sha256(extra_path.read_bytes()).hexdigest(),
    'prior_exclusion_ids': sorted(excluded),
}
write_new_json(out / 'protocol.json', protocol)
groups = defaultdict(list)
for card in population:
    if card.get('kind') != 'digest':
        groups[card['product']].append(card)
selected = []
strata = []
for product, cards in sorted(groups.items()):
    cards.sort(key=lambda c: (c['date'], c['card_id']))
    for period, half in [('earlier', cards[:len(cards)//2]), ('later', cards[len(cards)//2:])]:
        eligible = [c for c in half if c['card_id'] not in excluded]
        target = min(4, max(0, len(eligible)-2))
        ranked = sorted(eligible, key=lambda c: hashlib.sha256((protocol['seed']+'|'+c['card_id']).encode()).hexdigest())
        used = set()
        chosen = []
        for card in ranked:
            if len(chosen) >= target:
                break
            if card['source_release'] in used:
                continue
            chosen.append(card)
            used.add(card['source_release'])
        strata.append({'product': product, 'period': period, 'original': len(half), 'eligible': len(eligible), 'selected': len(chosen)})
        selected.extend((product, period, c) for c in chosen)
assert len(groups) == 45
assert not ({c['card_id'] for _,_,c in selected} & excluded)
write_new_json(out / 'selection.json', {'strata': strata, 'records': [{'card_id': c['card_id'], 'product': p, 'period': period, 'source_release': c['source_release']} for p,period,c in selected]})
write_new_json(out / 'development-exclusions-before.json', extra)
previous_extra_ids = {r['card_id'] for r in extra['records']}
extra['records'].extend({'card_id': c['card_id'], 'reason': 'Selected for representative training expansion v1 before evidence review; never eligible for the unseen v2 evaluation.'} for _,_,c in selected if c['card_id'] not in previous_extra_ids)
extra_path.write_text(json.dumps(extra, ensure_ascii=False, indent=2)+'\n')
releases = {r['release_id']: r for r in json.loads(release_path.read_text())['releases']}
packets = []
for i, (product, period, card) in enumerate(selected):
    release = releases[card['source_release']]
    packets.append({'index': i, 'card_id': card['card_id'], 'product': card.get('product_name', product), 'period': period, 'date': card['date'], 'title': card['title'], 'release_title': release['title'], 'evidence': [e['quote'] for e in card['evidence']], 'source_release': card['source_release'], 'request': prepare_request(card, release)})
write_new_json(out / 'review-packets.json', packets)
write_new_json(out / 'completion.json', {'selected': len(selected), 'products': len(groups), 'review_packets_sha256': hashlib.sha256((out / 'review-packets.json').read_bytes()).hexdigest(), 'exclusions_after_sha256': hashlib.sha256(extra_path.read_bytes()).hexdigest(), 'final_holdout_selected': False})
print(json.dumps({'selected': len(selected), 'products': len(groups), 'short_strata': [r for r in strata if r['selected'] < 4], 'reviewed': False}))
