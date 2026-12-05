"""Text used for semantic matching, never for evidence or stable identities.

Link destinations, attribution and HTML controls describe the source document,
not the announced capability. Keep the original quote in every record.
"""
from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
import re


HTML_TAG = re.compile(
    r"</?(?:a|abbr|b|blockquote|br|code|dd|del|details|div|dl|dt|em|h[1-6]|hr|i|img|"
    r"li|ol|p|pre|s|small|span|strong|sub|summary|sup|table|tbody|td|th|thead|tr|ul|"
    r"video|audio|iframe|source|track|picture|object|embed|button|input)"
    r"(?:\s[^<>]*?)?/?>", re.I,
)
SUMMARY_CONTROL = re.compile(r"^\s*<summary\b[^>]*>.*?</summary>\s*$", re.I | re.S)
BARE_CONTROL = re.compile(r"^\s*(?:</?(?:details|div|br|hr)\b[^>]*>\s*)+$", re.I)
URL = re.compile(r"(?:https?://|www\.)[^\s<>]+|\b[\w.-]+\.(?:com|org|ai|dev|io)/[^\s<>]+", re.I)
NON_EVENT_TEXT = re.compile(
    r"^(?:Agent$|SDK Releases$|YouTube video player$|how it works:|document the built-in agents[.!]?$|this is a .{0,30}specific feature[!.]?$|"
    r"or using .{0,60}onboarding:|(?:create[sd]?|refactor) .{0,40}enterprise docs|"
    r"we[’']re preparing to do a new community idea-ranking activity|"
    r"if you have time please fill out this survey|"
    r"set `?[A-Z][A-Z0-9_]+=1`?.{0,160}before starting .{0,60}to enable it[.!]?$|"
    r"please go there and pick which video you like better|"
    r".{0,40}(?:free course|course launch).{0,60}(?:deeplearningai|deep learning ai))", re.I,
)


class _EmbeddedMediaText(HTMLParser):
    """Ignore player fallback text and attributes, while keeping nearby prose.

    A media element is source presentation, not evidence that a product acquired
    an audio/video capability. Do not treat arbitrary angle-bracket text as HTML.
    """
    containers = frozenset({'video', 'audio', 'iframe', 'picture', 'object'})
    empty = frozenset({'img', 'source', 'track', 'embed', 'input'})

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden: list[str] = []
        self.parts: list[str] = []
        self.found_media = False

    def handle_starttag(self, tag, attrs):
        if tag in self.containers:
            self.hidden.append(tag)
            self.found_media = True
        elif tag in self.empty:
            self.found_media = True
        elif not self.hidden:
            self.parts.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        if tag in self.containers | self.empty:
            self.found_media = True
        elif not self.hidden:
            self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if tag in self.hidden:
            # Also handles malformed nesting without leaking player fallback text.
            del self.hidden[self.hidden.index(tag):]
        elif not self.hidden:
            self.parts.append(f'</{tag}>')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def without_embedded_media(text: str) -> tuple[str, bool]:
    if not re.search(r'<(?:video|audio|iframe|picture|object|img|source|track|embed|input)\b', text, re.I):
        return text, False
    # A literal HTML tag inside Markdown code is not a live media container.
    literals = []
    def protect(match):
        literals.append(match.group(0))
        return f'\x00CHRONOLOG_LITERAL_{len(literals) - 1}\x00'
    text = re.sub(r'`+[^`]*`+', protect, text)
    # Changelog/PR prose often writes HTML element names without code quoting.
    # An unpaired, attribute-free tag embedded in prose is a literal name, not
    # a player whose remaining text should disappear as fallback content.
    outside = HTML_TAG.sub(' ', text).strip()
    if outside:
        for tag in _EmbeddedMediaText.containers:
            if not re.search(rf'</{tag}\s*>', text, re.I):
                text = re.sub(rf'<{tag}\s*>', f' {tag} ', text, flags=re.I)
    parser = _EmbeddedMediaText()
    parser.feed(text)
    parser.close()
    visible = ' '.join(parser.parts)
    for index, literal in enumerate(literals):
        visible = visible.replace(f'\x00CHRONOLOG_LITERAL_{index}\x00', literal)
    return visible, parser.found_media


def non_event_text(text: str) -> bool:
    return bool(NON_EVENT_TEXT.search(classification_text(text)))


def non_event_markup(text: str) -> bool:
    """Disclosure labels and empty HTML controls are not standalone events."""
    visible, media = without_embedded_media(text)
    if media and not classification_text(visible):
        return True
    return bool(SUMMARY_CONTROL.fullmatch(text) or BARE_CONTROL.fullmatch(text)
                or re.fullmatch(r'\s*<img\b[^>]*>\s*', text, re.I)
                or re.fullmatch(r'\s*!\[[^\]]*\]\([^)]*\)\s*', text)
                or re.fullmatch(r"\s*<!--.*?-->\s*", text, re.S))


def classification_text(text: str) -> str:
    text = unescape(text)
    code_literals = []
    def protect_code(match):
        code_literals.append(match.group(0))
        return f'\x00CHRONOLOG_CODE_{len(code_literals) - 1}\x00'
    text = re.sub(r'`+[^`]*`+', protect_code, text)
    text, _ = without_embedded_media(text)
    text = re.sub(r'^\s*>\s*', '', text)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", text)
    text = re.sub(r"\s+by\s+@[\w-]+\s+in\s+\S+\s*$", "", text, flags=re.I)
    text = HTML_TAG.sub(" ", text)
    for index, literal in enumerate(code_literals):
        text = text.replace(f'\x00CHRONOLOG_CODE_{index}\x00', literal)
    text = URL.sub(" ", text)
    text = re.sub(r'\b(?:cli|src|packages|tests)/[^\s`]+', ' ', text)
    text = re.sub(r"\bby\s+@[\w.-]+", " ", text, flags=re.I)
    # These are documented product commands, not author names. In particular,
    # AnythingLLM's @agent and Codex's @plugin are capability-bearing text.
    mentions = {'agent', 'plugin', 'context', 'folder', 'folders', 'file', 'files', 'web', 'codebase'}
    text = re.sub(r"(?<![\w/])@([\w.-]+)",
                  lambda m: m.group(0) if m.group(1).lower() in mentions else ' ', text)
    text = re.sub(r"\bsource link\b", " ", text, flags=re.I)
    # Markdown emphasis is decoration, but /memory, MEMORY.md and inline code
    # remain semantic input (they can name real product capabilities).
    text = re.sub(r"(?<!\w)[*_]+|[*_]+(?!\w)", "", text)
    return re.sub(r"\s+", " ", text).strip()


def theme_match_text(text: str, theme: dict) -> str:
    """Remove only the non-capability senses, leaving independent valid mentions.

    For example, a User-Agent header plus an autonomous agent announcement can
    still match Agent Mode. Exclusions never erase the whole source quote.
    """
    for pattern in theme.get("exclude_patterns", []):
        text = re.sub(pattern, " ", text, flags=re.I)
    return text
