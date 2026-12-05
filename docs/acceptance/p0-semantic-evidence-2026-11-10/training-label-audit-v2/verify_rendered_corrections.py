"""Check all10 source-bound corrections in persisted cards, HTML and search."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import frontmatter
import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _scripts.semantic_model import write_new_json
from _scripts.semantic_review import source_fingerprint, valid_theme_review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True)
    parser.add_argument('--cards', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    corrections = json.loads((OUT / 'production-corrections.json').read_text())['corrections']
    cards = {c['card_id']: c for c in json.loads(args.cards.read_text())['change_cards']}
    names = {t['slug']: t['display_name'] for t in yaml.safe_load((ROOT / '_scripts/themes.yaml').read_text())['themes']}
    index = json.loads((args.site / 'static/contentIndex.json').read_text())
    timeline_links = {}
    for path in sorted((args.site / 'Themes').glob('*.html')):
        if path.stem == 'index':
            continue
        soup = BeautifulSoup(path.read_text(), 'html.parser')
        links = []
        for timeline in soup.select('article div.timeline'):
            candidate = any(parent.name == 'details' and parent.find('summary', recursive=False)
                            and 'Unreviewed archive candidates' in parent.find('summary', recursive=False).get_text()
                            for parent in timeline.parents)
            if not candidate:
                links.extend(a['href'] for a in timeline.select('a[href]'))
        timeline_links[path.stem] = links
    checked = []
    for case in corrections:
        card = cards[case['card_id']]
        theme = case['after_theme']
        assert card['theme'] == theme and source_fingerprint(card) == case['source_sha256']
        assert valid_theme_review(card) == case['after']
        stem = f"{card['date']}-{card['slug']}"
        markdown = ROOT / 'Changes' / card['product_name'] / f'{stem}.md'
        post = frontmatter.load(markdown)
        assert post['theme'] == theme and post['record']['evidence'] == card['evidence']
        slug = f"Changes/{card['product_name'].replace(' ', '-')}/{stem}"
        html = args.site / f'{slug}.html'
        soup = BeautifulSoup(html.read_text(), 'html.parser')
        article = soup.select_one('article')
        assert article and article.select_one('h1').get_text(' ', strip=True) == card['title']
        assert 'Theme classification reviewed: 2026-11-11' in article.get_text(' ', strip=True)
        prefix = f"{card['product_name']} · {card['date']} · {names[theme]}:"
        assert soup.select_one('meta[name="description"]')['content'].startswith(prefix)
        search_header = f"{card['product_name']} · {card['date']} · {names[theme]} ·"
        assert search_header in index[slug]['content']
        assert 'Theme classification reviewed: 2026-11-11' in index[slug]['content']
        contains = lambda links: any(link.removesuffix('.html').endswith('/' + stem) for link in links)
        assert not contains(timeline_links[case['before']['theme']])
        if theme == 'uncategorized':
            assert not any(contains(links) for links in timeline_links.values())
        else:
            assert contains(timeline_links[theme])
            assert any(a['href'].removesuffix('.html').endswith('/Themes/' + theme) for a in article.select('a[href]'))
        checked.append({'audit_index': case['audit_index'], 'card_id': card['card_id'],
                        'old_theme': case['before']['theme'], 'new_theme': theme,
                        'source_preserved': True, 'review_date_rendered': True,
                        'search_content_correct': True, 'reviewed_timeline_scope_correct': True,
                        'html_sha256': hashlib.sha256(html.read_bytes()).hexdigest()})
    result = {'complete': True, 'corrected_cards_checked': len(checked), 'checks': checked,
              'browser_interaction_tested': False,
              'scope': 'Actual generated HTML, search content and timeline membership; no browser accessibility/interaction claim or classifier accuracy result.'}
    write_new_json(args.output, result)
    print(json.dumps({k:v for k,v in result.items() if k != 'checks'}))


if __name__ == '__main__':
    main()
