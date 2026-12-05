"""P0 regressions: meaning, preserved evidence, and fail-closed research claims."""
from copy import deepcopy
from pathlib import Path

import pytest

from _scripts.editorial import evidence_fingerprint, key_moments, review_matches_card
from _scripts.extract import extract_cards_from_release, line_classification, load_theme_vocabulary
from _scripts.semantic_repair import repair_semantics
from _scripts.semantic_text import classification_text, non_event_markup
from _scripts.semantic_review import source_fingerprint, reviewed_theme, attach_theme_reviews, valid_theme_review
from _scripts.writer import extract_machine_regions, render_theme_markdown
import frontmatter

THEMES = load_theme_vocabulary(Path(__file__).resolve().parents[1] / '_scripts/themes.yaml')


@pytest.mark.parametrize('product,text,expected', [
    ('lm-studio', '[Mac] Added maximum-memory and Neural Engine Prefill controls for Splash models.', 'reliability-performance'),
    ('raycast', 'Long chats now stream faster while using less memory.', 'reliability-performance'),
    ('open-webui', 'User Agent in ComfyUI: Added default headers to fix access issues.', 'reliability-performance'),
    ('codex-cli', '#56495 Add paginated channel subscription queries to the local message board @felixxia-oai', '__candidate__'),
    ('chatgpt', 'Account switching is rolling out on iOS. Each account keeps its own chats and memory.', 'account-access'),
    ('synthesia', 'Preview three creative directions before generating a video; choose the look and music.', 'video-generation'),
    ('dify', 'Added a data model for workspace serialization.', '__candidate__'),
    ('dify', 'Added a data_model for workspace serialization.', '__candidate__'),
    ('codex-cli', 'Added channel_subscription_queries to the message board.', '__candidate__'),
    ('claude-code', 'Simplified the mental model with no behavior change.', '__candidate__'),
    ('codex-cli', 'Added pagination by @memory-agent in https://github.com/model/agent/pull/1', '__candidate__'),
    ('codex-cli', 'Added pagination [details](https://example.com/pricing/subscription/model)', '__candidate__'),
    # Positive neighbors must survive the exclusions.
    ('chatgpt', 'Saved memory now remembers preferences between conversations.', 'memory'),
    ('chatgpt', 'Improved persistent memory usage controls for saved memories.', 'memory'),
    ('claude-code', 'Agents have a memory tool that learns from past runs.', 'memory'),
    ('anythingllm', 'You can now use `@agent` to run skills through the API.', 'agent-mode'),
    ('cursor', 'User-Agent headers are configurable; autonomous agents can now execute tasks.', 'agent-mode'),
    ('chatgpt', 'The subscription plan now costs $20/month.', 'pricing-model'),
    ('dify', 'Added support for the GPT-5 model.', 'model-support'),
    ('gemini-cli', 'Add a memory monitor for runtime telemetry.', 'reliability-performance'),
    ('open-webui', 'Monitor system metrics including CPU, memory, garbage collection, and threads.', 'reliability-performance'),
    ('google-antigravity', 'Added support for reading rules from AGENTS.md in addition to GEMINI.md.', 'projects-workspaces'),
    ('descript', 'The audio libraries now include stock sound effects.', 'file-data'),
    ('superwhisper', 'Pause music/video while recording now works for more sources.', 'voice'),
    ('suno', 'You can now select multiple songs and add them to a playlist.', 'interface-experience'),
    ('heygen', 'One prompt produces a complete video: presenter, B-roll, music, and captions.', 'video-generation'),
    ('runway', 'Generate music with simple text prompts.', 'music-generation'),
    ('suno', 'Generate songs from lyrics with new styles.', 'music-generation'),
    ('chatgpt', 'Saved memory tools now report their own usage and activity.', 'memory'),
])
def test_semantic_boundaries_and_positive_neighbors(product, text, expected):
    assert line_classification(text, THEMES, product=product)['theme'] == expected


def test_cleaning_preserves_labels_and_real_commands_but_not_metadata():
    text = '<strong>Added [@agent](https://example.com/model) skills</strong> by @pricing in https://github.com/memory/repo/pull/1'
    assert classification_text(text) == 'Added @agent skills'


@pytest.mark.parametrize('media', [
    '<video src="https://example.com/agent.mp4"></video>',
    '<audio controls><source src="https://example.com/model.mp3">Your browser cannot play audio.</audio>',
    '<iframe title="Memory demo" src="https://example.com/memory">Watch the demo</iframe>',
    '<picture><source srcset="https://example.com/voice.webp"><img alt="Voice demo" src="demo.png"></picture>',
    '<VIDEO src="demo.mp4" />',
])
def test_embedded_players_do_not_invent_events_or_erase_adjacent_announcements(media):
    assert non_event_markup(media)
    assert classification_text(media) == ''
    assert line_classification(media, THEMES, product='chatgpt') is None
    announcement = f'Saved memory now remembers preferences between conversations. {media}'
    assert not non_event_markup(announcement)
    assert line_classification(announcement, THEMES, product='chatgpt')['theme'] == 'memory'
    card = sample_card(evidence=[{'quote': announcement, 'source_release': 'https://example.com/release'}])
    repaired, _ = repair_semantics([card], THEMES)
    assert repaired[0]['evidence'] == card['evidence']


def test_literal_media_tag_does_not_consume_the_rest_of_the_announcement():
    text = 'The `<video>` renderer now supports accessible keyboard navigation.'
    assert not non_event_markup(text)
    assert 'supports accessible keyboard navigation' in classification_text(text)
    assert '<video>' in classification_text(text)


@pytest.mark.parametrize('text', [
    'Added support for both `<video>` and `<audio>` elements with `src` attributes.',
    'feat: Web <video> and <audio> element support src attribute',
])
def test_literal_element_support_is_not_a_source_player(text):
    cleaned = classification_text(text)
    assert not non_event_markup(text)
    assert all(term in cleaned for term in ('video', 'audio', 'support', 'src', 'attribute'))


def test_markup_is_not_an_event_and_quotes_keep_raw_source_identity():
    quote = 'Added [model support](https://example.com/agent) for GPT-5 by @voice in https://github.com/x/y/pull/1'
    release = {'release_id': 'dify-release', 'product': 'dify', 'product_name': 'Dify',
               'date': '2026-11-04', 'title': 'v1', 'source_type': 'github_releases',
               'source_url': 'https://github.com/langgenius/dify/releases/tag/v1',
               'body': '<summary><strong>Improvements · accessibility, performance</strong></summary>\n- ' + quote}
    cards = extract_cards_from_release(release, THEMES)
    assert len(cards) == 1 and cards[0]['theme'] == 'model-support'
    assert cards[0]['evidence'][0]['quote'] == quote
    assert cards[0]['card_id'] == extract_cards_from_release(release, THEMES)[0]['card_id']


def sample_card(**kwargs):
    card = {'card_id': 'cursor-2025-05-15-aaaaaa', 'product': 'cursor', 'product_name': 'Cursor',
            'date': '2025-05-15', 'source_release': 'cursor-release', 'kind': 'launch',
            'theme': 'agent-mode', 'title': 'Background agents', 'slug': 'background-agents',
            'evidence': [{'quote': 'Agents can now run tasks in parallel remote environments.',
                          'source_release': 'https://cursor.com/changelog/0-50'}]}
    return {**card, **kwargs}


def review_for(card):
    return {'card_id': card['card_id'], 'status': 'reviewed', 'capability': 'Run tasks in parallel.',
            'scope': 'Preview; no claim of universal availability.', 'reviewer': 'Test reviewer',
            'reviewed_on': '2026-11-10', 'announcement_date': card['date'],
            'source_url': card['evidence'][0]['source_release'],
            'quote': card['evidence'][0]['quote'], 'evidence_sha256': evidence_fingerprint(card)}


def release_for(card):
    return {'release_id': card['source_release'], 'product': card['product'], 'date': card['date'],
            'source_url': card['evidence'][0]['source_release']}


def test_review_binds_to_exact_evidence_and_its_release():
    card = sample_card(); review = review_for(card); release = release_for(card)
    editorial = {'key_moments': {'agent-mode': [review]}}
    assert key_moments(editorial, [card], [release]) == ({'agent-mode': [review]}, [])
    for field, value in [('date', '2025-05-16'), ('theme', 'model-support'), ('source_release', 'other')]:
        assert not review_matches_card(review, {**card, field: value})
    changed = deepcopy(card); changed['evidence'][0]['quote'] += ' Updated.'
    assert not review_matches_card(review, changed)
    assert not key_moments(editorial, [card], [{**release, 'source_url': 'https://example.com'}])[0]
    assert not key_moments(editorial, [card], [])[0]
    # A valid-looking label or selection alone never grants review status.
    for incomplete in [card['card_id'], {**review, 'scope': ''}, {**review, 'status': 'pending'},
                       {**review, 'quote': 'This assertion does not appear in the official excerpt.'}]:
        assert not key_moments({'key_moments': {'agent-mode': [incomplete]}}, [card], [release])[0]


def test_unreviewed_first_match_and_invalid_selection_never_enter_comparison():
    reviewed = sample_card()
    earlier = sample_card(card_id='cursor-2024-01-01-bbbbbb', date='2024-01-01', kind='fix',
                          title='User Agent header repair')
    unknown = sample_card(card_id='open-webui-2024-01-02-cccccc', product='open-webui',
                          product_name='Open WebUI', date='2024-01-02')
    def render(reviews):
        page = frontmatter.loads(render_theme_markdown('agent-mode', [earlier, unknown, reviewed],
                                                      key_moments=reviews))
        return extract_machine_regions(page.content)['moments']
    text = render([review_for(reviewed)])
    comparison, archive = text.split('<summary>Earliest classified records', 1)
    assert 'Earliest reviewed evidence' in comparison and '2025-05-15' in comparison
    assert 'User Agent header repair' not in comparison
    assert 'Not verified' in comparison
    assert 'User Agent header repair' in archive
    assert 'not a product launch date' in comparison
    for reviews in [None, [reviewed['card_id']], [{**review_for(reviewed), 'evidence_sha256': 'stale'}]]:
        text = render(reviews)
        assert 'No capability evidence has been verified' in text
        assert '| Quarter |' not in text  # no automatic fallback


def test_historical_repair_keeps_identity_and_is_idempotent():
    ram = sample_card(theme='memory', title='Maximum-memory controls', product='lm-studio',
                      evidence=[{'quote': 'Added maximum-memory controls for local models.',
                                 'source_release': 'https://lmstudio.ai/changelog/lmstudio'}])
    html = sample_card(card_id='dify-2026-11-04-dcc9ec', theme='accessibility-localization',
                       evidence=[{'quote': '<summary><strong>Improvements: accessibility</strong></summary>',
                                  'source_release': 'https://github.com/langgenius/dify/releases/tag/1.19.0'}])
    repaired, changes = repair_semantics([ram, html], THEMES)
    assert len(repaired) == 1 and repaired[0]['theme'] == 'reliability-performance'
    for field in ('card_id', 'slug', 'evidence', 'source_release', 'date'):
        assert repaired[0][field] == ram[field]
    assert changes[-1]['to'] == 'retired'
    assert repair_semantics(repaired, THEMES) == (repaired, [])


def test_reviewed_digest_repairs_generated_labels_and_preserves_authored_text():
    original = sample_card(kind='digest', theme='voice',
                           title='2 Voice and Audio changes in v1',
                           description='Cursor — v1: 2 Voice and Audio changes')
    reviews = {original['card_id']: {'theme': 'interface-experience', 'source_sha256': source_fingerprint(original)}}
    repaired, changes = repair_semantics([original], THEMES, reviews)
    assert repaired[0]['title'] == '2 Interface Experience changes in v1'
    assert repaired[0]['description'] == 'Cursor — v1: 2 Interface Experience changes'
    assert source_fingerprint(repaired[0]) == source_fingerprint(original)
    assert repaired[0]['slug'] == original['slug']
    assert len(changes) == 1
    assert repair_semantics(repaired, THEMES, reviews) == (repaired, [])
    stale = {**repaired[0], 'description': original['description']}
    assert repair_semantics([stale], THEMES, reviews)[0] == repaired
    authored = {**original, 'title': 'A custom editorial heading', 'description': 'An authored summary.'}
    result, _ = repair_semantics([authored], THEMES, reviews)
    assert result[0]['title'] == authored['title'] and result[0]['description'] == authored['description']


def test_metadata_in_a_digest_does_not_discard_valid_capability_evidence():
    card = sample_card(kind='digest', title='2 Agent Mode changes', evidence=[
        sample_card()['evidence'][0],
        {'quote': '[Docs](https://example.com/agent)', 'source_release': 'https://cursor.com/changelog/0-50'}])
    assert repair_semantics([card], THEMES) == ([card], [])


def test_editorial_theme_decision_expires_when_source_evidence_changes():
    card = sample_card(theme='model-support', title='Skill invocation permission')
    reviews = {card['card_id']: {'theme': 'safety-privacy', 'source_sha256': source_fingerprint(card)}}
    repaired, changes = repair_semantics([card], THEMES, reviews)
    assert repaired[0]['theme'] == 'safety-privacy' and len(changes) == 1
    assert repair_semantics(repaired, THEMES, reviews) == (repaired, [])
    assert reviewed_theme({**card, 'title': 'A display-only title edit'}, reviews) == 'safety-privacy'
    for field, value in [('date', '2025-05-16'), ('source_release', 'different-release'),
                         ('evidence', [{'quote': 'Different official statement', 'source_release': 'https://cursor.com/new'}])]:
        assert reviewed_theme({**card, field: value}, reviews) is None


def test_extraction_reuses_evidence_bound_decisions_without_changing_ids():
    release = {'release_id': 'cursor-release', 'product': 'cursor', 'product_name': 'Cursor',
               'date': '2025-05-15', 'title': 'Update', 'source_type': 'cursor_changelog',
               'source_url': 'https://cursor.com/changelog/0-50',
               'body': 'A model selection control is added to the interface.'}
    card = extract_cards_from_release(release, THEMES)[0]
    reviews = {card['card_id']: {'theme': 'interface-experience', 'source_sha256': source_fingerprint(card)}}
    corrected = extract_cards_from_release(release, THEMES, semantic_reviews=reviews)[0]
    assert corrected['card_id'] == card['card_id'] and corrected['evidence'] == card['evidence']
    assert corrected['theme'] == 'interface-experience'
    reviews[card['card_id']]['theme'] = 'skip'
    assert extract_cards_from_release(release, THEMES, semantic_reviews=reviews) == []


def test_candidate_theme_never_enters_reviewed_timeline_and_stale_proof_expires():
    card = sample_card()
    candidate = sample_card(card_id='cursor-2024-01-01-bbbbbb', date='2024-01-01', title='Automatic candidate')
    decision = {'theme': card['theme'], 'source_sha256': source_fingerprint(card),
                'reviewer': 'Test reviewer', 'reviewed_on': '2026-11-10',
                'rationale': 'The quote explicitly describes agent task execution.'}
    reviewed = attach_theme_reviews([card], {card['card_id']: decision})[0]
    assert valid_theme_review(reviewed) == decision
    page = frontmatter.loads(render_theme_markdown('agent-mode', [reviewed, candidate]))
    regions = extract_machine_regions(page.content)
    shown, folded = regions['timeline'].split('<summary>Unreviewed archive candidates', 1)
    assert 'Background agents' in shown and 'Automatic candidate' not in shown
    assert 'Automatic candidate' in folded
    assert '1 reviewed' in regions['header'] and '1 unreviewed candidate' in regions['header']
    # A primary-theme review is not a capability-node review.
    assert 'No capability evidence has been verified' in regions['moments']
    changed = deepcopy(reviewed)
    changed['evidence'][0]['quote'] += ' Changed.'
    assert valid_theme_review(changed) is None
    assert 'theme_review' not in attach_theme_reviews([changed], {card['card_id']: decision})[0]
    assert 'theme_review' not in attach_theme_reviews([reviewed], {})[0]
