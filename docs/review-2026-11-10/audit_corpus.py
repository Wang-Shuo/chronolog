"""Read-only inventory of the current vault, using the public active-record filter.

Examples are the two latest non-digest cards per enabled product, sorted by date
and title. They are a diagnostic sample, not a random estimate of accuracy.
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
import yaml, json, re

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent
LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

def load(path):
    text = path.read_text()
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.S)
    return (yaml.load(match[1], Loader=LOADER) or {}, text[match.end():]) if match else ({}, text)

catalog = yaml.load((ROOT / '_scripts/sources.yaml').read_text(), Loader=LOADER)['products']
enabled = {p['name']: p for p in catalog if p.get('enabled', True)}
def active(m):
    return str(m.get('superseded', False)).lower() != 'true' and m.get('source_type') != 'fixture' and m.get('publication') != 'fixture' and m.get('product') in enabled

data = {}
for folder in ['Changes', 'Releases', 'Products', 'Themes']:
    data[folder] = []
    for path in sorted((ROOT / folder).rglob('*.md')):
        meta, body = load(path)
        if (folder == 'Themes' and meta.get('status') == 'official') or active(meta):
            data[folder].append({'path': str(path.relative_to(ROOT)), 'm': meta, 'body': body})
cards, releases, products, themes = [data[f] for f in ['Changes', 'Releases', 'Products', 'Themes']]
counts = Counter(c['m']['product'] for c in cards)
releasecounts = Counter(c['m']['product'] for c in releases)
titlegroups, quotegroups = defaultdict(list), defaultdict(list)
for c in cards:
    m = c['m']
    titlegroups[(m['product'], str(m.get('date')), m.get('title'))].append(c['path'])
    quotegroups[(m['product'], str(m.get('date')), tuple(e.get('quote', '') for e in m.get('record', {}).get('evidence', [])))].append(c['path'])

flags = {
    'title_ellipsis': [c for c in cards if str(c['m'].get('title', '')).endswith(('…', '...'))],
    'title_source_link': [c for c in cards if 'source link' in str(c['m'].get('title', '')).lower()],
    'title_generic_digest': [c for c in cards if re.match(r'^\d+ .+ changes in ', str(c['m'].get('title', '')))],
    'missing_evidence': [c for c in cards if not c['m'].get('record', {}).get('evidence')],
    'empty_evidence_quote': [c for c in cards if any(not e.get('quote') for e in c['m'].get('record', {}).get('evidence', []))],
    'missing_evidence_url': [c for c in cards if any(not e.get('source_release') for e in c['m'].get('record', {}).get('evidence', []))],
}
editorial = yaml.load((ROOT / '_scripts/editorial.yaml').read_text(), Loader=LOADER)
coverage = []
for p in products:
    m = p['m']; c = m.get('coverage', {})
    fetch = c.get('acquired_at') or c.get('snapshot_captured_at') or c.get('last_successful_fetch')
    coverage.append({'product': m['product'], 'name': m.get('product_name'), 'releases': releasecounts[m['product']], 'cards': counts[m['product']], 'acquired_at': fetch, 'age_calendar_days': (date(2026,11,10) - date.fromisoformat(str(fetch)[:10])).days if fetch else None, 'max_staleness_days': enabled[m['product']].get('max_staleness_days'), 'earliest': c.get('earliest'), 'latest': c.get('latest'), 'has_editorial': m['product'] in editorial.get('products', {})})

theme_pages = []
for x in themes:
    match = re.search(r'chronolog:begin region="narrative" -->(.*?)<!-- chronolog:end', x['body'], re.S)
    theme_pages.append({'path': x['path'], 'products': len(x['m'].get('products_involved', [])), 'bytes': len(x['body'].encode()), 'research_summary': match[1].strip() if match else ''})
summary = {'audit_date': '2026-11-10', 'active_products': len(products), 'active_releases': len(releases), 'active_cards': len(cards), 'themes': len(themes), 'kinds': dict(Counter(c['m'].get('kind') for c in cards)), 'theme_counts': dict(Counter(c['m'].get('theme') for c in cards)), 'title_flags': {k: len(v) for k,v in flags.items()}, 'same_product_date_title_groups': sum(len(v)>1 for v in titlegroups.values()), 'same_product_date_quote_groups': sum(len(v)>1 for v in quotegroups.values()), 'editorial_products': list(editorial.get('products', {})), 'editorial_era_products': [k for k,v in editorial.get('products', {}).items() if v.get('eras')], 'editorial_themes': list(editorial.get('themes', {})), 'editorial_review': editorial.get('review'), 'product_distribution': coverage, 'theme_pages': theme_pages, 'source_metadata_older_than_configured_threshold': sum(c['age_calendar_days'] is not None and c['max_staleness_days'] is not None and c['age_calendar_days'] > c['max_staleness_days'] for c in coverage)}
(OUT / 'corpus-audit.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
flag_examples = {k: [{'path': c['path'], 'title': c['m'].get('title'), 'date': str(c['m'].get('date')), 'theme': c['m'].get('theme')} for c in sorted(v, key=lambda c: str(c['m'].get('date')), reverse=True)[:12]] for k,v in flags.items()}
(OUT / 'content-flags.json').write_text(json.dumps(flag_examples, ensure_ascii=False, indent=2))
samples = []
for pid in sorted(enabled):
    rows = [c for c in cards if c['m']['product'] == pid and c['m'].get('kind') != 'digest']
    for c in sorted(rows, key=lambda c: (str(c['m'].get('date')), c['m'].get('title')), reverse=True)[:2]:
        samples.append({'path': c['path'], 'product': pid, 'date': str(c['m'].get('date')), 'title': c['m'].get('title'), 'theme': c['m'].get('theme'), 'kind': c['m'].get('kind'), 'quotes': [e.get('quote', '') for e in c['m'].get('record', {}).get('evidence', [])]})
(OUT / 'latest-samples.json').write_text(json.dumps(samples, ensure_ascii=False, indent=2))
(OUT / 'duplicate-candidates.json').write_text(json.dumps([v for v in quotegroups.values() if len(v)>1], ensure_ascii=False, indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ['theme_pages', 'product_distribution']}, ensure_ascii=False, indent=2))
print('TOP PRODUCTS', counts.most_common(8))
print('SOURCE AGE COUNTS', Counter(c['age_calendar_days'] for c in coverage))
