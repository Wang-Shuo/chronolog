"""Verify the four editorial corrections in source, HTML and theme timelines."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import frontmatter
import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from _scripts.semantic_review import source_fingerprint, valid_theme_review

OUT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--site', type=Path, required=True)
parser.add_argument('--cards', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
assert not args.output.exists()
corrections = json.loads((OUT / 'production-review-boundary-corrections-v1.json').read_text())['corrections']
cards = {c['card_id']: c for c in json.loads(args.cards.read_text())['change_cards']}
names = {t['slug']: t['display_name'] for t in yaml.safe_load((ROOT / '_scripts/themes.yaml').read_text())['themes']}
index = json.loads((args.site / 'static/contentIndex.json').read_text())

def reviewed_links(theme):
    soup = BeautifulSoup((args.site / 'Themes' / f'{theme}.html').read_text(), 'html.parser')
    result = []
    for timeline in soup.select('article div.timeline'):
        in_candidates = any(parent.name == 'details' and parent.find('summary', recursive=False)
                            and 'Unreviewed archive candidates' in parent.find('summary', recursive=False).get_text()
                            for parent in timeline.parents)
        if not in_candidates:
            result.extend(a['href'] for a in timeline.select('a[href]'))
    return result

checked = []
for case in corrections:
    card = cards[case['card_id']]; theme = case['after_theme']
    assert card['theme'] == theme and source_fingerprint(card) == case['before']['source_sha256']
    assert valid_theme_review(card)['reviewed_on'] == '2026-11-11'
    stem = f"{card['date']}-{card['slug']}"
    markdown = ROOT / 'Changes' / card['product_name'] / f'{stem}.md'
    post = frontmatter.load(markdown)
    assert post['theme'] == theme and post['record']['evidence'] == card['evidence']
    slug = f"Changes/{card['product_name'].replace(' ', '-')}/{stem}"
    html = args.site / f'{slug}.html'
    soup = BeautifulSoup(html.read_text(), 'html.parser'); article = soup.select_one('article')
    assert article and article.select_one('h1').get_text(' ', strip=True) == card['title']
    assert 'Theme classification reviewed: 2026-11-11' in article.get_text(' ', strip=True)
    assert any(a['href'].removesuffix('.html').endswith('/Themes/' + theme) for a in article.select('a[href]'))
    prefix = f"{card['product_name']} · {card['date']} · {names[theme]}:"
    assert soup.select_one('meta[name="description"]')['content'].startswith(prefix)
    # Quartz indexes rendered body text, not the meta-description field.
    search_header = f"{card['product_name']} · {card['date']} · {names[theme]} ·"
    assert search_header in index[slug]['content']
    assert 'Theme classification reviewed: 2026-11-11' in index[slug]['content']
    contains = lambda links: any(link.removesuffix('.html').endswith('/' + stem) for link in links)
    assert contains(reviewed_links(theme)), (card['card_id'], 'missing from corrected reviewed timeline')
    assert not contains(reviewed_links(case['before']['theme'])), (card['card_id'], 'still in old reviewed timeline')
    checked.append({'card_id': card['card_id'], 'old_theme': case['before']['theme'], 'new_theme': theme,
                    'source_preserved': True, 'review_date_rendered': True, 'search_content_correct': True,
                    'reviewed_timeline_move_verified': True, 'html_sha256': hashlib.sha256(html.read_bytes()).hexdigest()})
args.output.write_text(json.dumps({'corrected_cards_checked': len(checked), 'checks': checked}, indent=2) + '\n')
print(json.dumps({'corrected_cards_checked': len(checked), 'status': 'passed'}))
