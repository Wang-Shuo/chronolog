"""Register conservatively bounded filename exposure; do not select any cards."""
from collections import defaultdict
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import frontmatter

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
EVIDENCE = OUT.parent
REGISTRY = EVIDENCE / 'development-exclusions-v2.json'
POPULATION = ROOT / '_pipeline/p0-20261110/before-cards.json'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def payload(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def save(path, value):
    with path.open('x') as stream:
        stream.write(payload(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    population = read(POPULATION)
    by_id = {row['card_id']: row for row in population}
    old_protocol = read(EVIDENCE / 'evaluation-protocol-v3.json')
    old_allocation = read(ROOT / old_protocol['allocation_path'])
    old_excluded = set(read(ROOT / old_protocol['exclusion_snapshot'])['card_ids'])
    old_registry_path = OUT / 'development-exclusions-before-status-exposure.json'
    paths_path = OUT / 'status-exposure-paths.json'
    if not args.check:
        assert not old_registry_path.exists() and not paths_path.exists()
        assert sha(REGISTRY) == old_allocation['current_development_registry_sha256']
        status = subprocess.run(['git', 'status', '--short', '-z'], cwd=ROOT,
                                capture_output=True, check=True).stdout
        paths = [row.decode('utf-8')[3:] for row in status.split(b'\0') if row]
        exposed = sorted(path for path in paths if
            (path.startswith('Changes/Aider/') and path.rsplit('/', 1)[-1][:10] <= '2024-08-08')
            or (path.startswith('Releases/') and path.split('/')[1] in
                {'Raycast', 'Recraft', 'Replit', 'Runway', 'Suno', 'Superwhisper', 'Synthesia', 'Windsurf'}
                and (not path.startswith('Releases/Raycast/')
                     or path.rsplit('/', 1)[-1] >= 'raycast-2021-07-29')))
        save(paths_path, {'paths': exposed, 'scope': 'Conservative superset of visible filename ranges in truncated git status. All original cards belonging to these release paths are excluded; no additional source text was displayed.'})
        with old_registry_path.open('xb') as stream:
            stream.write(REGISTRY.read_bytes())
    exposed = read(paths_path)['paths']
    assert len(exposed) == len(set(exposed))
    direct_ids, releases = set(), set()
    for path in exposed:
        metadata = frontmatter.load(ROOT / path).metadata
        if path.startswith('Changes/'):
            direct_ids.add(str(metadata['card_id']))
        else:
            releases.add(str(metadata['release_id']))
    exposed_ids = (direct_ids & set(by_id)) | {
        row['card_id'] for row in population if row['source_release'] in releases}
    before = read(old_registry_path)
    already = {row['card_id'] for row in before['records']}
    additions = sorted(exposed_ids - old_excluded)
    assert already <= old_excluded and not already.intersection(additions)
    after = {**before, 'records': before['records'] + [
        {'card_id': cid, 'reason': 'Conservative exclusion after git status displayed a card/release filename during evaluation-tooling work; no holdout was selected.'}
        for cid in additions]}
    if args.check:
        assert read(REGISTRY) == after
    else:
        REGISTRY.write_text(payload(after))
    excluded = old_excluded | exposed_ids
    exclusion_path = OUT / 'current-exclusion-ids.json'
    exclusion_snapshot = {'card_ids': sorted(excluded), 'previous_snapshot': old_protocol['exclusion_snapshot'],
                          'previous_snapshot_sha256': sha(ROOT / old_protocol['exclusion_snapshot']),
                          'registry_sha256': sha(REGISTRY)}
    groups = defaultdict(list)
    for card in population:
        if card['kind'] != 'digest':
            groups[card['product']].append((card['date'], card['card_id']))
    counts = {}
    for product, values in groups.items():
        ordered = sorted(values)
        mid = len(ordered) // 2
        for period, half in [('earlier', ordered[:mid]), ('later', ordered[mid:])]:
            counts[product, period] = len(half), sum(cid not in excluded for _, cid in half)
    assert len(counts) == 90 and len(groups) == 45
    # Hash only stratum metadata, never the record-selection seed with card IDs.
    ranked = sorted((key for key, (_, n) in counts.items() if n >= 3),
                    key=lambda key: hashlib.sha256((old_protocol['quota_seed'] + '|' + '|'.join(key)).encode()).hexdigest())
    extra = []
    for key in ranked:
        if key[0] not in {other[0] for other in extra}:
            extra.append(key)
        if len(extra) == 2:
            break
    strata = []
    for row in old_allocation['strata']:
        key = row['product'], row['period']
        total, eligible = counts[key]
        quota = min(2, eligible) + int(key in extra)
        assert quota == row['sample_quota'] and 1 <= quota <= eligible
        strata.append({**row, 'population_count': total, 'eligible_count': eligible,
                       'sample_quota': quota, 'estimation_weight_per_record': str(Fraction(1, 90 * quota)),
                       'census_of_current_eligible_stratum': quota == eligible})
    assert sum(row['sample_quota'] for row in strata) == 180
    for path, value in [(exclusion_path, exclusion_snapshot)]:
        if args.check:
            assert read(path) == value
        else:
            save(path, value)
    allocation = {**old_allocation, 'status': 'v3 counts reconciled after filename exposure; no card selection',
                  'strata': strata, 'current_exclusion_snapshot_sha256': sha(exclusion_path),
                  'current_development_registry_sha256': sha(REGISTRY)}
    for field, quota in [('extra_quota_strata', 3), ('sparse_strata', 1)]:
        allocation[field] = [{k: row[k] for k in ('product', 'period', 'eligible_count', 'sample_quota')}
                             for row in strata if row['sample_quota'] == quota]
    allocation_path = OUT / 'allocation-current.json'
    if args.check:
        assert read(allocation_path) == allocation
    else:
        save(allocation_path, allocation)
    inputs = dict(old_protocol['input_artifacts_sha256'])
    inputs[str(REGISTRY.relative_to(ROOT))] = sha(REGISTRY)
    inputs[str(Path(__file__).relative_to(ROOT))] = sha(Path(__file__))
    inputs[str(paths_path.relative_to(ROOT))] = sha(paths_path)
    inputs[str(exclusion_path.relative_to(ROOT))] = sha(exclusion_path)
    protocol = {**old_protocol,
                'status': 'v3 count reconciliation only; classifier not frozen and no holdout selected',
                'prior_design_protocol': str((EVIDENCE / 'evaluation-protocol-v3.json').relative_to(ROOT)),
                'prior_design_protocol_sha256': sha(EVIDENCE / 'evaluation-protocol-v3.json'),
                'exclusion_snapshot': str(exclusion_path.relative_to(ROOT)),
                'allocation_path': str(allocation_path.relative_to(ROOT)),
                'allocation_sha256': sha(allocation_path), 'input_artifacts_sha256': inputs}
    result = {'verified': True, 'registration_script_sha256': sha(Path(__file__)),
              'exposed_paths_conservative_superset': len(exposed), 'associated_original_cards': len(exposed_ids),
              'new_exclusions': len(additions), 'supplemental_registry_count': len(after['records']),
              'merged_exclusion_count': len(excluded), 'eligible_ordinary_cards': sum(v[1] for v in counts.values()),
              'products': 45, 'strata': 90, 'sample_size': 180,
              'previous_quotas_and_both90_percent_targets_unchanged': True,
              'all_strata_still_sufficient': True, 'card_selection_hashes_computed': False,
              'new_holdout_selected': False, 'classifier_frozen': False, 'selection_allowed_now': False,
              'previous_registry_sha256': sha(old_registry_path), 'current_registry_sha256': sha(REGISTRY),
              'added_ids': additions,
              'scope': 'Filename exposure reconciliation only; no source text/labels/predictions examined, no model result or P0 acceptance.'}
    for name, value in [('protocol-current.json', protocol), ('status-exposure-reconciliation.json', result)]:
        if args.check:
            assert read(OUT / name) == value
        else:
            save(OUT / name, value)
    print(payload({k: v for k, v in result.items() if k != 'added_ids'}))


if __name__ == '__main__':
    main()
