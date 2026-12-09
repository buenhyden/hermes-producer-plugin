#!/usr/bin/env python3
"""Grammar constants and parser state records shared by the CommonMark phases."""

from __future__ import annotations

import re
from dataclasses import dataclass


COMMONMARK_RAW_TEXT_TAGS = ("pre", "script", "style", "textarea")
ADDITIONAL_CODE_TAGS = ("code",)
RAW_SEMANTIC_HTML_TAGS = (*COMMONMARK_RAW_TEXT_TAGS, *ADDITIONAL_CODE_TAGS)
RAW_SEMANTIC_HTML_OPEN_RE = re.compile(
    rf"<(?P<tag>{'|'.join(RAW_SEMANTIC_HTML_TAGS)})(?=[ \t\n\f\r/>])",
    re.IGNORECASE,
)
LIST_MARKER_RE = re.compile(r"(?:[-+*]|[0-9]{1,9}[.)])(?P<space>[ \t]+|$)")
FENCE_OPEN_RE = re.compile(r"(?P<fence>`{3,}|~{3,})(?P<info>.*)")
COMMONMARK_HTML_BLOCK_TAGS = (
    "address",
    "article",
    "aside",
    "base",
    "basefont",
    "blockquote",
    "body",
    "caption",
    "center",
    "col",
    "colgroup",
    "dd",
    "details",
    "dialog",
    "dir",
    "div",
    "dl",
    "dt",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "form",
    "frame",
    "frameset",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "head",
    "header",
    "hr",
    "html",
    "iframe",
    "legend",
    "li",
    "link",
    "main",
    "menu",
    "menuitem",
    "nav",
    "noframes",
    "ol",
    "optgroup",
    "option",
    "p",
    "param",
    "search",
    "section",
    "summary",
    "table",
    "tbody",
    "td",
    "tfoot",
    "th",
    "thead",
    "title",
    "tr",
    "track",
    "ul",
    "xmp",
)
HTML_TYPE1_START_RE = re.compile(
    r"^<(?:pre|script|style|textarea)(?=[ \t>]|$)", re.IGNORECASE
)
HTML_TYPE1_END_RE = re.compile(r"</(?:pre|script|style|textarea)>", re.IGNORECASE)
HTML_TYPE6_START_RE = re.compile(
    rf"^</?(?:{'|'.join(COMMONMARK_HTML_BLOCK_TAGS)})(?=[ \t]|/?>|$)",
    re.IGNORECASE,
)
HTML_TAG_NAME_PATTERN = r"[A-Za-z][A-Za-z0-9-]*"
HTML_ATTRIBUTE_NAME_PATTERN = r"[A-Za-z_:][A-Za-z0-9_.:-]*"
HTML_ATTRIBUTE_VALUE_PATTERN = r"""(?:[^ \t\n"'=<>`]+|'[^']*'|"[^"]*")"""
HTML_ATTRIBUTE_PATTERN = (
    rf"[ \t]+{HTML_ATTRIBUTE_NAME_PATTERN}"
    rf"(?:[ \t]*=[ \t]*{HTML_ATTRIBUTE_VALUE_PATTERN})?"
)
HTML_TYPE7_OPEN_RE = re.compile(
    rf"<(?P<tag>{HTML_TAG_NAME_PATTERN})(?:{HTML_ATTRIBUTE_PATTERN})*[ \t]*/?>[ \t]*$"
)
HTML_TYPE7_CLOSE_RE = re.compile(rf"</{HTML_TAG_NAME_PATTERN}[ \t]*>[ \t]*$")
HTML_BLOCK_END_MARKERS: dict[int, str | re.Pattern[str] | None] = {
    1: HTML_TYPE1_END_RE,
    2: "-->",
    3: "?>",
    4: ">",
    5: "]]>",
    6: None,
    7: None,
}

# ECMAScript String.prototype.trim and RegExp ``\s`` use this exact set in
# the commonmark.js 0.31.2 reference implementation.  Python ``str.strip``
# is broader (for example, it also removes U+0085 and U+001C..U+001F).
ECMASCRIPT_WHITESPACE = (
    "\u0009\u000b\u000c\u0020\u00a0\u1680"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000\ufeff\u000a\u000d"
)
ECMASCRIPT_WHITESPACE_SET = frozenset(ECMASCRIPT_WHITESPACE)
INLINE_HTML_SPACE_PATTERN = f"[{re.escape(ECMASCRIPT_WHITESPACE)}]"
INLINE_HTML_UNQUOTED_VALUE_PATTERN = r"""[^"'=<>`\x00-\x20]+"""
INLINE_HTML_ATTRIBUTE_VALUE_PATTERN = (
    rf"""(?:{INLINE_HTML_UNQUOTED_VALUE_PATTERN}|'[^']*'|"[^"]*")"""
)
INLINE_HTML_ATTRIBUTE_PATTERN = (
    rf"(?:{INLINE_HTML_SPACE_PATTERN}+{HTML_ATTRIBUTE_NAME_PATTERN}"
    rf"(?:{INLINE_HTML_SPACE_PATTERN}*={INLINE_HTML_SPACE_PATTERN}*"
    rf"{INLINE_HTML_ATTRIBUTE_VALUE_PATTERN})?)"
)
INLINE_HTML_OPEN_TAG_PATTERN = (
    rf"<{HTML_TAG_NAME_PATTERN}(?:{INLINE_HTML_ATTRIBUTE_PATTERN})*"
    rf"{INLINE_HTML_SPACE_PATTERN}*/?>"
)
INLINE_HTML_CLOSE_TAG_PATTERN = (
    rf"</{HTML_TAG_NAME_PATTERN}{INLINE_HTML_SPACE_PATTERN}*>"
)
INLINE_HTML_TAG_RE = re.compile(
    rf"(?:{INLINE_HTML_OPEN_TAG_PATTERN}|{INLINE_HTML_CLOSE_TAG_PATTERN})"
)

# commonmark.js 0.31.2 normalizes reference labels with the host runtime's
# `toLowerCase().toUpperCase()`.  Node v24.16.0 has 55 lowercase mappings that
# Python 3.12.3's Unicode tables do not yet know.  The two ranges plus eight
# singletons are the exhaustive HtmlRenderer-verified delta for that runtime;
# production remains deterministic and does not call Node or an external
# oracle.
COMMONMARK_JS_0_31_2_CASE_COMPAT = {
    0x019B: 0xA7DC,
    0x0264: 0xA7CB,
    0x1C8A: 0x1C89,
    0xA7CD: 0xA7CC,
    0xA7CF: 0xA7CE,
    0xA7D3: 0xA7D2,
    0xA7D5: 0xA7D4,
    0xA7DB: 0xA7DA,
    **{codepoint: codepoint - 0x20 for codepoint in range(0x10D70, 0x10D86)},
    **{codepoint: codepoint - 0x1B for codepoint in range(0x16EBB, 0x16ED4)},
}

HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.MULTILINE)
ATX_HEADING_START_RE = re.compile(r"^#{1,6}(?:[ \t]+|$)")
SETEXT_HEADING_UNDERLINE_RE = re.compile(r"^(?:=+|-+)[ \t]*$")
THEMATIC_BREAK_RE = re.compile(
    r"^(?:(?:\*[ \t]*){3,}|(?:_[ \t]*){3,}|(?:-[ \t]*){3,})$"
)

ContainerKey = tuple[tuple[int, ...], tuple[int, ...]]


@dataclass(frozen=True)
class _ListContainer:
    content_indent: int
    identity: int


@dataclass(frozen=True)
class _ListItemLayout:
    content_indent: int
    content_index: int
    first_content_is_code: bool
    ordered_start: int | None
    empty: bool


@dataclass(frozen=True)
class _ContainerLine:
    content: str
    key: ContainerKey
    blank: bool
    indented_code: bool
    lazy_continuation: bool


@dataclass(frozen=True)
class _FenceState:
    key: ContainerKey
    character: str
    width: int


@dataclass(frozen=True)
class _HtmlBlockState:
    key: ContainerKey
    block_type: int


@dataclass(frozen=True)
class _ReferenceDefinitionState:
    key: ContainerKey
    phase: str
    definition_index: int
    opener: str | None = None
    buffer: tuple[tuple[int, str], ...] = ()
    label: str = ""
    destination: str = ""


@dataclass(frozen=True)
class _BlockProjection:
    text: str
    definitions: tuple[tuple[str, str], ...]
    inline_segments: tuple[_CommonMarkInlineSegment, ...]
    reference_lines: tuple[int, ...] = ()


@dataclass
class _BlockInlineLine:
    text: str
    original: str
    line_number: int
    key: ContainerKey
    kind: str
    enabled: bool = True


@dataclass(frozen=True)
class _ReferenceDestination:
    destination_end: int
    semantic_end: int
    title_phase: str
    opener: str | None = None


@dataclass(frozen=True)
class _CommonMarkInlineSegment:
    text: str
    first_line: int
    last_line: int
    source_offsets: tuple[int | None, ...]
    projected_offsets: tuple[int | None, ...]


@dataclass(frozen=True)
class _InlineProtectedSpan:
    start: int
    end: int


@dataclass(frozen=True)
class _InlineContextIndex:
    code_spans: tuple[tuple[int, int, str], ...]
    protected_spans: tuple[_InlineProtectedSpan, ...]
    targets: tuple[str, ...]


@dataclass
class _InlineBracketFrame:
    start: int
    is_image: bool
    target_checkpoint: int
    code_checkpoint: int
    nested_link: bool = False
    nested_bracket: bool = False


@dataclass(frozen=True)
class _InlineTerminatorIndex:
    greater_than: tuple[int, ...]
    processing_instruction: tuple[int, ...]
    comment: tuple[int, ...]
    cdata: tuple[int, ...]


REFERENCE_PENDING_LABEL = "pending-label"
REFERENCE_DESTINATION = "destination"
REFERENCE_FOLLOWING_TITLE = "following-title"
REFERENCE_MULTILINE_TITLE = "multiline-title"
REFERENCE_AFTER_DEFINITION = "after-definition"
REFERENCE_NONSEMANTIC_LINE = ")"


def _build_commonmark_inline_segments(
    source: str,
    projected: list[str],
    inline_lines: list[_BlockInlineLine | None],
) -> tuple[_CommonMarkInlineSegment, ...]:
    """Build inline segments from the authoritative block-pass decisions."""

    source_line_offsets = [0] if inline_lines else []
    for line_ending in re.finditer(r"\r\n|\r|\n", source):
        if line_ending.end() < len(source):
            source_line_offsets.append(line_ending.end())

    projected_line_offsets: list[int] = []
    projected_offset = 0
    for line in projected:
        projected_line_offsets.append(projected_offset)
        projected_offset += len(line) + 1

    def suffix_offsets(
        physical: str,
        inline: str,
        base: int,
    ) -> tuple[int | None, ...]:
        shared_suffix = 0
        limit = min(len(physical), len(inline))
        while (
            shared_suffix < limit
            and physical[-shared_suffix - 1] == inline[-shared_suffix - 1]
        ):
            shared_suffix += 1
        generated_prefix = len(inline) - shared_suffix
        physical_start = base + len(physical) - shared_suffix
        return (None,) * generated_prefix + tuple(
            range(physical_start, physical_start + shared_suffix)
        )

    segments: list[_CommonMarkInlineSegment] = []
    current_text: list[str] = []
    current_source_offsets: list[int | None] = []
    current_projected_offsets: list[int | None] = []
    current_first_line: int | None = None
    current_last_line: int | None = None
    current_key: ContainerKey | None = None

    def flush() -> None:
        nonlocal current_first_line, current_last_line, current_key
        if current_text:
            assert current_first_line is not None
            assert current_last_line is not None
            segments.append(
                _CommonMarkInlineSegment(
                    "\n".join(current_text),
                    current_first_line,
                    current_last_line,
                    tuple(current_source_offsets),
                    tuple(current_projected_offsets),
                )
            )
        current_text.clear()
        current_source_offsets.clear()
        current_projected_offsets.clear()
        current_first_line = None
        current_last_line = None
        current_key = None

    def append_line(record: _BlockInlineLine) -> None:
        nonlocal current_first_line, current_last_line, current_key
        if current_text:
            current_source_offsets.append(None)
            current_projected_offsets.append(None)
        else:
            current_first_line = record.line_number
            current_key = record.key
        current_last_line = record.line_number
        current_text.append(record.text)
        current_source_offsets.extend(
            suffix_offsets(
                record.original,
                record.text,
                source_line_offsets[record.line_number],
            )
        )
        projected_line = projected[record.line_number]
        current_projected_offsets.extend(
            suffix_offsets(
                projected_line,
                record.text,
                projected_line_offsets[record.line_number],
            )
        )

    for record in inline_lines:
        if record is None or not record.enabled:
            flush()
            continue
        if record.kind == "heading":
            flush()
            append_line(record)
            flush()
            continue
        if current_text and current_key != record.key:
            flush()
        append_line(record)
    flush()
    return tuple(segments)
