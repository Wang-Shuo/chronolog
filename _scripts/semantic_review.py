"""Evidence-bound editorial theme decisions for cases that keywords cannot resolve."""
from __future__ import annotations

import hashlib
import json
from datetime import date
import re
from pathlib import Path
from _scripts.common import read_yaml


def source_fingerprint(card: dict) -> str:
    value = {key: card.get(key) for key in ('card_id', 'product', 'date', 'source_release', 'evidence')}
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def load_semantic_reviews(root: Path, themes: dict) -> dict:
    path = root / '_scripts/semantic_reviews.yaml'
    if not path.exists():
        return {}
    payload = read_yaml(path) or {}
    if payload.get('version') != 1:
        raise ValueError('unsupported semantic review schema version')
    reviews = payload.get('decisions', {})
    if not isinstance(reviews, dict):
        raise ValueError('semantic reviews must be a mapping of card ids to evidence reviews')
    for card_id, review in reviews.items():
        if (not isinstance(review, dict) or review.get('theme') not in {*themes, 'skip'}
                or any(not isinstance(review.get(key), str) or not review[key].strip()
                       for key in ('source_sha256', 'rationale', 'reviewer', 'reviewed_on'))):
            raise ValueError(f'invalid semantic evidence review: {card_id}')
        if not re.fullmatch(r'[a-f0-9]{64}', review['source_sha256']):
            raise ValueError(f'invalid semantic evidence fingerprint: {card_id}')
        date.fromisoformat(review['reviewed_on'])
    return reviews


def reviewed_theme(card: dict, reviews: dict) -> str | None:
    review = reviews.get(card['card_id'])
    if review and review['source_sha256'] == source_fingerprint(card):
        return review['theme']
    return None


def attach_theme_reviews(cards: list[dict], reviews: dict) -> list[dict]:
    """Rebuild display provenance from the registry; never trust stale metadata."""
    result = []
    for card in cards:
        updated = {key: value for key, value in card.items() if key != 'theme_review'}
        if reviewed_theme(card, reviews) == card['theme']:
            updated['theme_review'] = dict(reviews[card['card_id']])
        result.append(updated)
    return result


def valid_theme_review(card: dict) -> dict | None:
    """An ordinary theme review is not a capability/first-availability review."""
    review = card.get('theme_review')
    if (isinstance(review, dict) and review.get('theme') == card.get('theme')
            and review.get('source_sha256') == source_fingerprint(card)
            and all(isinstance(review.get(key), str) and review[key].strip()
                    for key in ('reviewer', 'reviewed_on', 'rationale'))):
        return review
    return None
