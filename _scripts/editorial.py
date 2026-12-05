"""Cited editorial narratives, activated only when their evidence is in the run."""
from pathlib import Path
from datetime import date
import hashlib
import json
import re
from typing import Any
from urllib.parse import urlsplit
from _scripts.common import read_yaml


def load_editorial(root: Path) -> dict[str, Any]:
    path = root / '_scripts/editorial.yaml'
    editorial = read_yaml(path) if path.exists() else {}
    reviews = root / '_scripts/capability_reviews.yaml'
    if reviews.exists():
        editorial['key_moments'] = (read_yaml(reviews) or {}).get('themes', {})
    return editorial


def attach_editorial(analysis: dict, releases: list[dict], editorial: dict) -> None:
    """Attach product positioning, era narrative and the eras whose cited releases
    are all in the run (an era with a missing release is left out)."""
    available = {r['release_id']: r for r in releases}
    for product, spec in editorial.get('products', {}).items():
        if product not in analysis['products']:
            continue
        eras = []
        for era in spec.get('eras', []):
            ids = era['releases']
            if not all(key in available for key in ids):
                continue
            evidence = [available[key] for key in ids]
            eras.append({**era, 'evidence': [
                {'release_id': r['release_id'], 'title': r['title'], 'date': r['date'],
                 'url': r['source_url']} for r in evidence]})
        analysis['products'][product].update(
            eras=eras, narrative_summary=spec.get('summary', ''),
            narrative_limitations=spec.get('limitations', ''),
            positioning=spec.get('positioning', ''))


NARRATIVE_MISSING_RELEASE = 'narrative cites an archived release that is not in this run; not shown'
RELEASE_LINK_RE = re.compile(r'\[\[(Releases/[^|\]]+)(?:\|[^\]]*)?\]\]')


def theme_narratives(editorial: dict, releases: list[dict]) -> tuple[dict[str, str], list[dict[str, str]]]:
    """Theme research summaries whose cited archived releases are all in the run.

    A narrative links each claim to the official source and to the archived Release
    page (``[[Releases/<Product>/<release_id>|archived]]``). Like a product era, a
    narrative citing a release the run does not have is left out (the theme page falls
    back to its default lead) and reported as an ``editorial_warnings`` entry.
    """
    available = {str(r['release_id']) for r in releases}
    shown: dict[str, str] = {}
    warnings: list[dict[str, str]] = []
    for theme, text in (editorial.get('themes') or {}).items():
        missing = sorted({target.rsplit('/', 1)[-1] for target in RELEASE_LINK_RE.findall(str(text))}
                         - available)
        if missing:
            warnings.extend({'theme': str(theme), 'card_id': '', 'release_id': release_id,
                             'reason': NARRATIVE_MISSING_RELEASE} for release_id in missing)
            continue
        shown[str(theme)] = str(text)
    return shown, warnings


KEY_MOMENT_UNKNOWN = 'not an active card of this theme; ignored'
KEY_MOMENT_DUPLICATE = 'listed more than once; later entries ignored'
KEY_MOMENT_NOT_A_LIST = 'key_moments entry must be a list of evidence reviews; ignored'
KEY_MOMENT_UNVERIFIED = 'missing, incomplete, or stale capability evidence review; not shown'


def evidence_fingerprint(card: dict) -> str:
    """Bind an editorial judgment to its exact dated evidence and theme.

    A changed quote, source, date, or classification must be reviewed again. Titles
    are presentation and may change without changing the underlying claim.
    """
    value = {key: card.get(key) for key in
             ('card_id', 'product', 'theme', 'date', 'source_release', 'evidence')}
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def review_matches_card(review: dict, card: dict) -> bool:
    if not isinstance(review, dict) or review.get('status') != 'reviewed':
        return False
    if card.get('kind') in {'digest', 'fix'} or card.get('theme') == 'uncategorized':
        return False
    fields = ('capability', 'scope', 'reviewer', 'reviewed_on', 'announcement_date',
              'source_url', 'quote', 'evidence_sha256')
    if any(not isinstance(review.get(key), str) or not review[key].strip() for key in fields):
        return False
    try:
        if date.fromisoformat(review['reviewed_on']) < date.fromisoformat(review['announcement_date']):
            return False
    except ValueError:
        return False
    return (review.get('card_id') == card.get('card_id')
            and review['announcement_date'] == card.get('date')
            and review['evidence_sha256'] == evidence_fingerprint(card)
            and len(review['quote'].strip()) >= 20
            and any(review['source_url'] == evidence.get('source_release')
                    and review['quote'] in evidence.get('quote', '')
                    for evidence in card.get('evidence', [])))


def key_moments(editorial: dict, cards: list[dict], releases: list[dict] | None = None
                ) -> tuple[dict[str, list[dict]], list[dict[str, str]]]:
    """Only reviewed capability evidence enters the research comparison.

    Missing/stale reviews are omitted with a manifest warning, with no automatic
    fallback. Release identity, date and official URL must agree with the archive.
    A bare legacy card id is a selection, not an evidence review.
    """
    spec = editorial.get('key_moments') or {}
    by_id = {str(card['card_id']): card for card in cards}
    release_by_id = {r['release_id']: r for r in releases or []}
    curated: dict[str, list[dict]] = {}
    warnings: list[dict[str, str]] = []
    if not isinstance(spec, dict):
        return {}, [{'theme': '', 'card_id': '', 'reason': KEY_MOMENT_NOT_A_LIST}]
    for theme, reviews in spec.items():
        if not isinstance(reviews, list):
            warnings.append({'theme': str(theme), 'card_id': '', 'reason': KEY_MOMENT_NOT_A_LIST})
            continue
        kept: list[dict] = []
        seen = set()
        for review in reviews:
            card_id = str(review.get('card_id', '')) if isinstance(review, dict) else str(review)
            card = by_id.get(card_id, {})
            release = release_by_id.get(card.get('source_release'), {})
            if card.get('theme') != theme:
                warnings.append({'theme': str(theme), 'card_id': card_id, 'reason': KEY_MOMENT_UNKNOWN})
            elif card_id in seen:
                warnings.append({'theme': str(theme), 'card_id': card_id, 'reason': KEY_MOMENT_DUPLICATE})
            elif (not review_matches_card(review, card)
                  or release.get('product') != card.get('product')
                  or release.get('date') != card.get('date')
                  or release.get('source_url') != review.get('source_url')
                  or urlsplit(review['source_url']).scheme != 'https'):
                warnings.append({'theme': str(theme), 'card_id': card_id, 'reason': KEY_MOMENT_UNVERIFIED})
            else:
                kept.append(review)
                seen.add(card_id)
        if kept:
            curated[str(theme)] = kept
    return curated, warnings


def source_coverage(source: dict | None, releases: list[dict], previous: dict | None = None) -> dict:
    state = dict(previous or {})
    if source and source.get('status') == 'failed':
        state['collection_status'] = 'delayed'
    # A replay's processing time must not masquerade as a successful live fetch.
    if source and source.get('status') == 'success' and source.get('coverage') != 'no-change':
        state.pop('collection_status', None)
        state.update({key: source[key] for key in (
            'acquired_at', 'acquisition', 'url', 'coverage', 'known_gaps', 'snapshot_sha256'
        ) if key in source})
        if source.get('acquisition') == 'http':
            state['last_successful_fetch'] = source.get('acquired_at') or source['collected_at']
        elif source.get('acquisition') == 'browser-snapshot':
            state['snapshot_captured_at'] = source.get('acquired_at') or 'unknown'
    if releases:
        state.update(earliest=min(r['date'] for r in releases), latest=max(r['date'] for r in releases),
                     release_count=len(releases))
    return state


def acquisition_line(state: dict) -> str:
    """How the archive was last acquired, on one line.

    ``quality.normalized_page`` masks the timestamp after these exact prefixes, so a
    refresh that only moves the acquisition time is not a content change.
    """
    if state.get('acquisition') == 'browser-snapshot':
        return (f"Official browser snapshot captured: {state.get('snapshot_captured_at', 'unknown')}. "
                'Imported snapshot; this is not a successful automatic HTTP fetch.')
    return f"Last successful fetch: {state.get('last_successful_fetch', 'not recorded')}."


def render_coverage(state: dict) -> str:
    if not state:
        return 'Source acquisition time has not been recorded.'
    lines = [f"Archived release dates: {state.get('earliest', 'unknown')} → {state.get('latest', 'unknown')}.",
             acquisition_line(state)]
    if state.get('url'):
        lines.append(f"[Source]({state['url']}).")
    if state.get('known_gaps'):
        lines.append(f"Coverage limits: {state['known_gaps']}")
    return '\n\n'.join(lines)


GITHUB_RELEASES_API_RE = re.compile(r'^https://api\.github\.com/repos/([^/\s]+)/([^/\s]+)/releases/?$')


def reader_source_url(url: str) -> str:
    """Human-readable page for a source URL (the GitHub releases page, not its API)."""
    match = GITHUB_RELEASES_API_RE.match(str(url).strip())
    return f'https://github.com/{match.group(1)}/{match.group(2)}/releases' if match else str(url).strip()


def source_label(product_name: str, url: str) -> str:
    host = urlsplit(str(url)).netloc
    if host.endswith('github.com'):
        return f'{product_name} GitHub releases'
    if 'changelog' in str(url).lower():
        return f'{product_name} changelog'
    return f'{product_name} release notes'


def _releases(count: int) -> str:
    return f"{count} release" if count == 1 else f"{count} releases"


def render_coverage_summary(state: dict, release_count: int | None = None) -> str:
    """One reader-facing line: releases, release date range, source and known gaps.

    Acquisition timestamps are left to the About page and run artifacts.
    """
    state = state or {}
    count = release_count if release_count is not None else int(state.get('release_count') or 0)
    parts = [_releases(count)]
    if state.get('earliest') and state.get('latest'):
        parts.append(f"{state['earliest']} → {state['latest']}")
    if state.get('url'):
        parts.append(f"[official source]({reader_source_url(state['url'])})")
    line = ' · '.join(parts)
    if state.get('collection_status') == 'delayed':
        line += ' · Collection delayed; previously archived content retained'
    if state.get('known_gaps'):
        line += ' · ' + ' '.join(str(state['known_gaps']).split())
    return line


def render_source_details(product_name: str, state: dict, release_count: int | None = None) -> str:
    """About-page block for one source; the acquisition sentence keeps its exact wording."""
    state = state or {}
    count = release_count if release_count is not None else int(state.get('release_count') or 0)
    lines = [f'### {product_name}']
    if state.get('url'):
        lines.append(f"- Official source: [{source_label(product_name, state['url'])}]"
                     f"({reader_source_url(state['url'])})")
    archived = f'- Archived releases: {count}'
    if state.get('earliest') and state.get('latest'):
        archived += f", dated {state['earliest']} → {state['latest']}"
    lines.append(archived)
    lines.append(f'- {acquisition_line(state)}' if state else
                 '- Source acquisition time has not been recorded.')
    if state.get('collection_status') == 'delayed':
        lines.append('- Collection delayed. Previously archived content is retained; newer releases may be missing.')
    if state.get('known_gaps'):
        lines.append(f"- Known gaps: {' '.join(str(state['known_gaps']).split())}")
    return '\n'.join(lines)
