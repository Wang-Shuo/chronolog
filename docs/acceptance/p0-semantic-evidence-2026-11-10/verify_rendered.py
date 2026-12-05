"""Check the built HTML's review boundaries, not just Markdown templates."""
from pathlib import Path
import argparse
import json
import frontmatter
import yaml
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3]; OUT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--site',type=Path,default=ROOT/'_pipeline/p0-verification-20261110/site')
parser.add_argument('--output',type=Path,default=OUT/'rendered-verification.json')
parser.add_argument('--cards',type=Path,help='Also verify the r6 generated-title and description repairs against this frozen cards file.')
args=parser.parse_args()
site=args.site
checks=[]
for path in sorted((site/'Themes').glob('*.html')):
 if path.stem == 'index':
  continue  # Quartz-generated folder navigation is not a research theme page.
 soup=BeautifulSoup(path.read_text(),'html.parser'); article=soup.select_one('article'); assert article
 text=article.get_text(' ',strip=True)
 theme=path.stem
 assert 'Theme classification:' in text,theme
 candidate=next((d for d in article.find_all('details') if d.find('summary',recursive=False) and 'Unreviewed archive candidates' in d.find('summary',recursive=False).get_text()),None)
 assert candidate and not candidate.has_attr('open'),theme
 assert 'excluded from the reviewed timeline and capability comparison' in candidate.get_text(' ',strip=True),theme
 ids=[x['id'] for x in article.select('[id]')]
 assert len(ids)==len(set(ids)),(theme,'duplicate IDs')
 filters=article.select('fieldset.timeline-filter')
 assert len(filters)<=1,(theme,'duplicate product filters')
 if theme in ('agent-mode','pricing-model'):
  assert 'Earliest reviewed evidence' in text and 'Not verified' in text,theme
  scope=next((d for d in article.find_all('details') if d.find('summary',recursive=False) and 'Evidence and review scope'==d.find('summary',recursive=False).get_text()),None)
  assert scope and 'Evidence review:' in scope.get_text(),theme
 else:
  assert 'No capability evidence has been verified' in text,theme
 checks.append({'theme':theme,'candidate_archive_folded':True,'single_filter':True,'duplicate_ids':False})
a=json.loads((OUT/'archive-verification.json').read_text())
for example in a['examples']:
 path=site/(example['path'].removesuffix('.md').replace(' ','-')+'.html')
 if example['expected']=='skip':
  assert not path.exists(),path
 else:
  soup=BeautifulSoup(path.read_text(),'html.parser');text=soup.select_one('article').get_text(' ',strip=True)
  assert 'Theme classification reviewed:' in text,path
about=BeautifulSoup((site/'About.html').read_text(),'html.parser').select_one('article').get_text(' ',strip=True)
assert 'Every record is reviewed before it is published' not in about
assert 'A Codex review is agent-assisted, not human approval' in about
result={'theme_pages_checked':len(checks),'original_six_checks':True,'about_review_status':True,'checks':checks}
if args.cards:
 cards={c['card_id']:c for c in json.loads(args.cards.read_text())['change_cards']}
 theme_names={t['slug']:t['display_name'] for t in yaml.safe_load((ROOT/'_scripts/themes.yaml').read_text())['themes']}
 label_checks=[]
 for case in json.loads((OUT/'stale-digest-labels-diagnostic.json').read_text()):
  card=cards[case['card_id']]
  path=site/'Changes'/card['product_name'].replace(' ','-')/f'{card["date"]}-{card["slug"]}.html'
  soup=BeautifulSoup(path.read_text(),'html.parser')
  headings=soup.select('article h1')
  # Archived quotes may themselves contain Markdown headings. Check the page
  # heading and document title, without imposing a new source-rendering policy.
  assert headings and headings[0].get_text(' ',strip=True)==case['new_title'],path
  assert soup.find('title').get_text(' ',strip=True)==case['new_title'],path
  post=frontmatter.load(ROOT/'Changes'/card['product_name']/f'{card["date"]}-{card["slug"]}.md')
  assert post['record']['description']==case['new_description'],path
  description=soup.select_one('meta[name="description"]')['content']
  assert description==post['description'],path
  assert description.startswith(f'{card["product_name"]} · {card["date"]} · {theme_names[card["theme"]]}:'),path
  if card['card_id']=='dify-2025-05-27-72e01b':
   assert 'Theme classification reviewed:' in soup.select_one('article').get_text(' ',strip=True),path
  label_checks.append(card['card_id'])
 for name in [
  'Changes/AnythingLLM/2026-06-25-3-multimodal-input-changes-in-v1-15-0.html',
  'Changes/Ollama/2026-10-21-p-align-center-img-width-160-alt-flint-logo-src-https-github-com-user-attachment.html',
 ]:
  assert not (site/name).exists(),name
 result.update(repaired_digest_labels_checked=len(label_checks),retired_media_pages_absent=True)
args.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
