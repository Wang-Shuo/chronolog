"""Repair semantic boundary violations in durable records without recollecting.

Only demonstrable sense/metadata contamination is reconsidered. Original evidence,
IDs and paths stay intact. Mixed digests remain archived under Other changes until
they can be split with their complete source; they must not imply one capability.
"""
from __future__ import annotations

import re

from _scripts.extract import (
    PRODUCT_MEMORY_RE, card_kind, classify_theme, feature_classification, rank_theme_matches,
    is_resource_memory, normalize_match_text, contains_phrase,
    semantic_preclassification_override, semantic_theme_hint, theme_display_name,
    primary_subject_theme,
)
from _scripts.semantic_text import classification_text, non_event_markup, non_event_text, theme_match_text
from _scripts.semantic_review import reviewed_theme


def sync_digest_labels(card: dict, themes: dict) -> dict:
    """Keep generated titles/descriptions consistent with a repaired theme.

    Only the extractor's count + theme + changes templates are rewritten.
    Authored titles, original evidence, slugs and stable identities are untouched.
    This also repairs a stale display label left by an earlier migration.
    """
    if card.get('kind') != 'digest':
        return card
    labels = sorted({'other', *(theme_display_name(slug, themes) for slug in themes)}, key=len, reverse=True)
    alternatives = '|'.join(re.escape(label) for label in labels)
    label = 'other' if card['theme'] == 'uncategorized' else theme_display_name(card['theme'], themes)
    updated = dict(card)
    updated['title'] = re.sub(rf'^(\d+ )(?:{alternatives})( changes in .+)$',
                              lambda match: match[1] + label + match[2], card['title'])
    description = card.get('description')
    if isinstance(description, str) and description.startswith(card.get('product_name', '') + ' — '):
        updated['description'] = re.sub(rf'(\d+ )(?:{alternatives})( changes)$',
                                        lambda match: match[1] + label + match[2], description)
    return updated


def violates_boundary(text: str, theme: str, themes: dict, product: str, *, sense_only: bool = False) -> bool:
    if non_event_markup(text):
        return not sense_only
    clean = classification_text(text)
    spec = themes.get(theme, {})
    scoped = theme_match_text(clean, spec)
    matched = lambda value: any(contains_phrase(normalize_match_text(value), term)
                                for term in spec.get('terms', ()))
    # Link/author-only matches and excluded non-capability senses.
    if matched(clean if sense_only else text) and not matched(scoped):
        return True
    if theme == 'memory' and is_resource_memory(clean):
        return True
    override = semantic_preclassification_override(clean, themes, product)
    if theme == 'memory' and override == 'account-access':
        return True
    if theme == 'music-generation' and override == 'video-generation':
        return True
    # Product-specific RAM defaults also apply to pre-existing LM Studio records.
    if theme == 'memory' and override == 'reliability-performance' and not PRODUCT_MEMORY_RE.search(clean):
        return True
    return False


def classify_evidence(text: str, themes: dict, product: str) -> dict:
    """Unlike extraction, do not drop historical fixes; correct their theme."""
    clean = classification_text(text)
    classification = classify_theme(clean, themes)
    override = semantic_preclassification_override(clean, themes, product)
    if override:
        return {'theme': override}
    if classification['theme'] == '__candidate__':
        hint = semantic_theme_hint(clean, themes)
        if hint:
            return {'theme': hint}
    return classification


def repair_semantics(cards: list[dict], themes: dict, reviews: dict | None = None) -> tuple[list[dict], list[dict]]:
    repaired, changes = [], []
    for card in cards:
        quotes = [item['quote'] for item in card.get('evidence', [])]
        reviewed = reviewed_theme(card, reviews or {})
        if reviewed == 'skip':
            changes.append({'card_id': card['card_id'], 'from': card['theme'],
                            'to': 'retired', 'reason': 'evidence-bound editorial decision'})
            continue
        if reviewed is not None:
            if reviewed == card['theme']:
                repaired.append(card)
                continue
            updated = {key: value for key, value in card.items()
                       if key not in {'theme_matches', 'theme_suggestion', 'theme_review_reason'}}
            updated.update(theme=reviewed, theme_resolution='evidence-bound-semantic-review-v1')
            if updated.get('kind') == 'pricing' and reviewed != 'pricing-model':
                updated['kind'] = card_kind([classification_text(q) for q in quotes], reviewed)
            repaired.append(updated)
            changes.append({'card_id': card['card_id'], 'from': card['theme'], 'to': reviewed,
                            'reason': 'evidence-bound editorial decision'})
            continue
        if quotes and all(non_event_markup(quote) or non_event_text(quote) for quote in quotes):
            changes.append({'card_id': card['card_id'], 'from': card['theme'],
                            'to': 'retired', 'reason': 'source controls or non-event instructions'})
            continue
        violations = [violates_boundary(quote, card['theme'], themes, card['product']) for quote in quotes]
        subject_override = semantic_preclassification_override(card['title'], themes, card['product'])
        subject_violation = card.get('kind') != 'digest' and (
            (card['theme'] == 'music-generation' and subject_override == 'video-generation')
            or (card['theme'] == 'memory' and subject_override == 'account-access'))
        sense_violation = subject_violation or any(violates_boundary(
            quote, card['theme'], themes, card['product'], sense_only=True) for quote in quotes)
        focus = None
        if card.get('kind') != 'digest':
            focus = primary_subject_theme(card['title'], themes) or primary_subject_theme('\n'.join(quotes), themes)
            title_matches = rank_theme_matches(card['title'], themes)
            context_heading = title_matches and all(
                set(match['matched_terms']) <= themes[match['theme']].get('context_terms', set())
                for match in title_matches)
            if focus is None and context_heading:
                candidate = feature_classification(card['title'], '\n'.join(quotes), themes, card['product'])
                if candidate['theme'] != '__candidate__':
                    focus = candidate['theme']
        focus_violation = focus is not None and focus != card['theme']
        # A documentation link or image in a larger, otherwise valid feature/digest
        # is not grounds to discard the feature's actual evidence. A genuine
        # conflicting sense (RAM, data model, etc.) still requires correction.
        contaminated = any(violations) and (len(quotes) == 1 or all(violations))
        if not (sense_violation or contaminated or focus_violation):
            repaired.append(card)
            continue
        if card.get('kind') == 'digest':
            classifications = [classify_evidence(quote, themes, card['product'])
                               for quote in quotes if not non_event_markup(quote)]
            choices = {item['theme'] for item in classifications}
            theme = next(iter(choices)) if len(choices) == 1 else 'uncategorized'
        else:
            # A source feature heading can be stronger than an incidental body word.
            # Use it only for subject-specific overrides, never a truncated display
            # title as a replacement for the original evidence.
            classification = classify_evidence('\n'.join(quotes), themes, card['product'])
            theme = focus or (subject_override if subject_violation else classification['theme'])
        if theme == '__candidate__':
            theme = 'uncategorized'
        if theme == card['theme']:
            repaired.append(card)
            continue
        updated = {key: value for key, value in card.items()
                   if key not in {'theme_matches', 'theme_suggestion', 'theme_review_reason'}}
        updated.update(theme=theme, theme_resolution='semantic-boundary-review-v1')
        if card.get('kind') == 'digest':
            old_name = theme_display_name(card['theme'], themes)
            new_name = 'other' if theme == 'uncategorized' else theme_display_name(theme, themes)
            updated['title'] = card['title'].replace(old_name, new_name, 1)
        elif card.get('kind') == 'pricing' and theme != 'pricing-model':
            updated['kind'] = card_kind([classification_text(quote) for quote in quotes], theme)
        if theme == 'uncategorized':
            updated['theme_review_reason'] = 'semantic boundary requires source-context review'
        repaired.append(updated)
        changes.append({'card_id': card['card_id'], 'from': card['theme'], 'to': theme,
                        'reason': 'non-capability sense or source metadata removed'})
    changed_ids = {change['card_id'] for change in changes}
    for index, card in enumerate(repaired):
        updated = sync_digest_labels(card, themes)
        if updated != card:
            repaired[index] = updated
            if card['card_id'] not in changed_ids:
                changes.append({'card_id': card['card_id'], 'from': card['theme'], 'to': card['theme'],
                                'reason': 'synchronize generated digest theme labels'})
    return repaired, changes
