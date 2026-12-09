"""Read the adopted common outer without changing physical source positions."""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
from pathlib import Path
import re

try:
    from .commonmark_blocks import _project_commonmark_blocks
except ImportError:  # pragma: no cover - direct script imports
    from commonmark_blocks import _project_commonmark_blocks

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = "docs/99.templates/01.contracts/common-document-contract.json"
BINDINGS = "docs/99.templates/01.contracts/common-document-bindings.json"
NATIVE_START = "<!-- native-payload:start -->"
NATIVE_END = "<!-- native-payload:end -->"
SOURCE_TREES = ()
_MARKERS = frozenset({"문서 개요", "내용 계약", "적용과 확인", "관계와 출처"})
_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")


_OUTER_ROUTES = {
    "목적과 독자": (
        "goal",
        "consumers",
        "intent",
        "purpose",
        "audience",
        "objective and parent",
        "question",
    ),
    "입력과 전제": (
        "inputs and outputs",
        "inputs and authority",
        "inputs and authorization",
        "inputs",
        "prerequisites",
        "scope",
        "context",
    ),
    "적용 방법": (
        "procedures",
        "procedure",
        "steps",
        "workflow",
        "work units",
        "work performed",
        "usage",
        "decision",
        "rules",
        "terms",
    ),
    "확인 기준": (
        "criteria",
        "acceptance criteria",
        "verification strategy",
        "verification evidence",
        "results",
        "validation",
        "checks",
        "expected results",
        "criterion decisions",
        "remaining conditions",
    ),
    "관련 문서": (
        "related documents",
        "normative and evidence",
        "historical and navigation",
        "references",
        "links",
        "dependencies",
    ),
    "외부 근거": (
        "sources",
        "external sources",
        "external evidence",
        "normative and evidence",
        "historical and navigation",
    ),
}


_OUTER_LABELS = {
    "목적과 독자": "Purpose and readers",
    "입력과 전제": "Inputs and assumptions",
    "적용 방법": "Application",
    "확인 기준": "Verification and decisions",
    "관련 문서": "Related documents",
    "외부 근거": "Recorded sources",
}


def _json(root: Path, relative: str) -> dict:
    value = json.loads((root / relative).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{relative}: contract must be an object")
    if relative == CONTRACT:
        try:
            from .registry_role_graphs import CONTRACT_SOURCES
        except ImportError:
            from registry_role_graphs import CONTRACT_SOURCES
        expected = CONTRACT_SOURCES.get(
            (value.get("contract_id"), value.get("version"))
        )
        canonical = json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        actual = "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if expected is None or actual != expected:
            raise ValueError(
                "common document source digest differs from its adopted edition"
            )
    return value


def _layout(root: Path = ROOT) -> dict[str, list[str]]:
    contract = _json(root, CONTRACT)
    value = contract.get("headings")
    if (
        not isinstance(value, dict)
        or set(value) != _MARKERS
        or any(
            not isinstance(children, list)
            or len(children) != 2
            or not all(isinstance(title, str) and title for title in children)
            for children in value.values()
        )
    ):
        raise ValueError(f"{CONTRACT}: common outer headings are invalid")
    # Common section_rules give each H3 its purpose and exclusions (D19).
    rules = contract.get("section_rules")
    if (
        not isinstance(rules, dict)
        or set(rules) != {title for pair in value.values() for title in pair}
        or not all(isinstance(rule, str) and rule.strip() for rule in rules.values())
    ):
        raise ValueError(f"{CONTRACT}: common section rules must cover each H3")
    return value


def _visible_lines(text: str) -> list[str]:
    return _project_commonmark_blocks(text, for_sections=True).splitlines()


def is_enveloped(text: str) -> bool:
    """Recognize a new outer even when it is incomplete or malformed."""
    if not any(marker in text for marker in _MARKERS):
        return False
    return any(
        match and match[1] == "##" and match[2] in _MARKERS
        for line in _visible_lines(text)
        if (match := _HEADING.fullmatch(line))
    )


def envelope_findings(text: str, *, root: Path = ROOT) -> list[str]:
    try:
        layout = _layout(root)
    except (OSError, UnicodeError, ValueError) as error:
        return [str(error)]
    expected = [(2, parent) for parent in layout]
    expected = [
        entry
        for parent, children in layout.items()
        for entry in [(2, parent), *((3, child) for child in children)]
    ]
    actual = [
        (len(match[1]), match[2])
        for line in _visible_lines(text)
        if (match := _HEADING.fullmatch(line)) and len(match[1]) in {2, 3}
    ]
    if actual != expected:
        return [
            "common outer requires the registered four H2/eight H3 headings in order"
        ]
    return []


def role_view(text: str) -> str:
    """Keep original line positions while exposing only the authored role payload."""
    if not is_enveloped(text) or envelope_findings(text):
        return text
    layout = _layout()
    payload_parent = list(layout)[1]
    payload_heading = layout[payload_parent][1]
    visible = _visible_lines(text)
    raw = text.splitlines(keepends=True)
    header_end = (
        next((i for i, line in enumerate(raw[1:], 1) if line.strip() == "---"), -1)
        if raw and raw[0].strip() == "---"
        else -1
    )
    parent = child = None
    output: list[str] = []
    for index, line in enumerate(raw):
        match = _HEADING.fullmatch(visible[index]) if index < len(visible) else None
        if match and len(match[1]) == 2:
            parent, child = match[2], None
        elif match and len(match[1]) == 3:
            child = match[2]
        if index <= header_end or parent is None or (match and len(match[1]) == 1):
            output.append(line)
        elif parent == payload_parent and child == payload_heading:
            if match and len(match[1]) >= 4:
                line = re.sub(r"^( {0,3})##", r"\1", line, count=1)
            output.append(line if not (match and len(match[1]) == 3) else "\n")
        else:
            output.append("\n" if line.endswith("\n") else "")
    return "".join(output)


def profile_binding(root: Path, profile_id: str, path: str | None = None) -> dict:
    contract = _json(root, CONTRACT)
    source = _json(root, BINDINGS)
    if any(source.get(key) != contract.get(key) for key in ("contract_id", "version")):
        raise ValueError("common document binding names another contract edition")
    profiles = source.get("profiles")
    if not isinstance(profiles, dict) or not isinstance(profiles.get(profile_id), dict):
        raise ValueError(f"common document profile binding is missing: {profile_id}")
    binding = dict(profiles[profile_id])
    overrides = binding.pop("target_overrides", {})
    if not isinstance(overrides, dict):
        raise ValueError(f"{profile_id}: target overrides must be an object")
    if path is not None:
        try:
            from .document_path_binding import _posix_glob_match
        except ImportError:
            from document_path_binding import _posix_glob_match
        selected = [
            value
            for pattern, value in overrides.items()
            if _posix_glob_match(pattern, path)
        ]
        if len(selected) > 1:
            raise ValueError(f"{path}: common document target binding is ambiguous")
        if selected:
            if not isinstance(selected[0], dict):
                raise ValueError(f"{path}: common document override is not an object")
            binding.update(selected[0])
    if (
        binding.get("kind") not in contract.get("payload_profiles", {})
        or not isinstance(binding.get("native_payload"), bool)
        or binding.get("scope_layer")
        not in contract["metadata"]["scope"]["properties"]["layer"]["enum"]
        or not isinstance(binding.get("status_mapping"), dict)
        or any(
            value not in contract["metadata"]["lifecycle"]["enum"]
            for value in binding["status_mapping"].values()
        )
    ):
        raise ValueError(f"{profile_id}: common document binding has invalid meanings")
    return binding


def parse_scope(raw: str, *, template: bool = False, root: Path = ROOT) -> dict:
    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("scope has duplicate fields")
        return dict(pairs)

    value = json.loads(raw, object_pairs_hook=unique)
    if (
        not isinstance(value, dict)
        or set(value) != {"subject", "layer"}
        or not all(isinstance(item, str) and item.strip() for item in value.values())
    ):
        raise ValueError("common scope needs only a nonempty subject and layer")
    layers = _json(root, CONTRACT)["metadata"]["scope"]["properties"]["layer"]["enum"]
    if value["layer"] not in layers and not (
        template and re.fullmatch(r"\{\{[A-Z][A-Z0-9_]*\}\}", value["layer"])
    ):
        raise ValueError("common scope layer is unsupported")
    return value


def canonical_metadata(
    text: str, *, profile_id: str, path: str, root: Path = ROOT, template: bool = False
) -> dict:
    try:
        from .frontmatter_parsing import parse_frontmatter
        from .semver_rules import valid_document_version
    except ImportError:
        from frontmatter_parsing import parse_frontmatter
        from semver_rules import valid_document_version
    parsed, errors = parse_frontmatter(text, path=path)
    if parsed is None or errors:
        raise ValueError("common document metadata cannot be parsed")
    fields = {key: value.value for key, value in parsed.fields.items()}
    binding = profile_binding(root, profile_id, path)
    descriptor = "kind" in fields and "type" not in fields and binding["native_payload"]
    if not descriptor and not fields.get("type", "").strip():
        raise ValueError("common kind requires its single stored type source")
    if "kind" in fields and not descriptor:
        raise ValueError("type is the single stored source of common kind")
    kind = fields.get("kind") if descriptor else binding["kind"]
    contract = _json(root, CONTRACT)
    if kind not in contract["payload_profiles"]:
        raise ValueError("common document kind is unknown")
    if descriptor and kind != binding["kind"]:
        raise ValueError(
            "native definition kind differs from its explicit profile binding"
        )
    if not all(
        isinstance(fields.get(key), str) and fields[key].strip()
        for key in ("title", "version", "owner")
    ):
        raise ValueError("common title, version and owner must be nonempty")
    if not valid_document_version(fields["version"]):
        raise ValueError("common document version must be an exact numeric X.Y.Z")
    scope = parse_scope(fields.get("scope", ""), template=template, root=root)
    if not descriptor and scope["layer"] != binding["scope_layer"] and not template:
        raise ValueError(
            "common document scope layer does not match its subject binding"
        )
    statuses = binding["status_mapping"]
    if descriptor or not statuses:
        lifecycle = fields.get("lifecycle")
    else:
        if "lifecycle" in fields:
            raise ValueError("status mapping is the single source of common lifecycle")
        lifecycle = statuses.get(fields.get("status"))
    if lifecycle not in contract["metadata"]["lifecycle"]["enum"]:
        raise ValueError("common lifecycle has no explicit supported meaning")
    return {
        "title": fields["title"],
        "version": fields["version"],
        "kind": kind,
        "owner": fields["owner"],
        "lifecycle": lifecycle,
        "scope": scope,
    }


def _legacy_document(text: str, root: Path, profile_id: str, path: str) -> bool:
    policy = _json(root, BINDINGS).get("legacy_policy", {})
    package = re.match(r"docs/03\.specs/([0-9]{4})-", path)
    through = policy.get("spec_through")
    if package and isinstance(through, int) and int(package[1]) <= through:
        return True
    record = policy.get("frozen_documents", {}).get(path)
    if not isinstance(record, dict) or record.get("profile_id") != profile_id:
        return False
    status = re.search(r'(?m)^status:\s*"([^"]+)"\s*$', text)
    return bool(
        status
        and status[1] == record.get("status")
        and "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()
        == record.get("content_digest")
    )


def common_document_findings(
    text: str,
    *,
    profile_id: str,
    path: str,
    root: Path = ROOT,
    template: bool = False,
    require_outer: bool = False,
) -> list[str]:
    if not is_enveloped(text):
        try:
            from .frontmatter_parsing import parse_frontmatter
        except ImportError:
            from frontmatter_parsing import parse_frontmatter
        parsed, _ = parse_frontmatter(text, path=path)
        if parsed is not None and {"scope", "lifecycle"}.intersection(parsed.fields):
            return ["common metadata requires its registered document outer"]
        if not require_outer:
            return []
        try:
            binding = profile_binding(root, profile_id, path)
            if binding["native_payload"] or _legacy_document(
                text, root, profile_id, path
            ):
                return []
        except (OSError, UnicodeError, ValueError, TypeError, KeyError) as error:
            return [str(error)]
        return ["current document requires the adopted common outer"]
    findings = envelope_findings(text, root=root)
    try:
        canonical_metadata(
            text, profile_id=profile_id, path=path, root=root, template=template
        )
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as error:
        findings.append(str(error))
    return findings


def _render_outer(prefix: str, payload: str, descriptions: Mapping[str, str]) -> str:
    output = prefix
    for parent, children in _layout().items():
        output += f"## {parent}\n\n"
        for child in children:
            content = payload if child == "본문과 규칙" else descriptions.get(child, "")
            output += f"### {child}\n\n{content}\n\n"
    return output.rstrip() + "\n"


def _outer_navigation(text: str) -> tuple[dict[str, str], str]:
    try:
        from .markdown_links import heading_anchors
    except ImportError:
        from markdown_links import heading_anchors
    logical = _visible_lines(role_view(text))
    role_lines = {
        i
        for i, line in enumerate(logical)
        if (match := _HEADING.fullmatch(line)) and len(match[1]) >= 2
    }
    anchors = heading_anchors(text)
    role = [
        (heading, anchor) for line, heading, anchor in anchors if line in role_lines
    ]
    fallback = next(
        (
            f"[{heading}](#{anchor})"
            for line, heading, anchor in anchors
            if heading == "본문과 규칙" and line not in role_lines
        ),
        None,
    )
    if fallback is None:
        raise ValueError("outer descriptions have no actual role payload anchor")

    references = {
        key: ", ".join(
            f"[{heading}](#{anchor})"
            for heading, anchor in role
            if re.sub(r"^[0-9]+[.)]?\s*", "", heading).casefold() in names
        )
        for key, names in _OUTER_ROUTES.items()
    }
    return references, fallback


def outer_descriptions(
    text: str, *, scope: Mapping[str, str], prose_language: str = "en-first"
) -> dict[str, str]:
    """Describe actual header facts and navigate the existing owned role sections."""
    try:
        from .frontmatter_parsing import parse_frontmatter
    except ImportError:
        from frontmatter_parsing import parse_frontmatter
    if not is_enveloped(text) or envelope_findings(text):
        raise ValueError("outer descriptions require the complete physical document")
    parsed, errors = parse_frontmatter(text, path="common document")
    if parsed is None or errors:
        raise ValueError("outer descriptions require readable document metadata")
    values = {key: value.value for key, value in parsed.fields.items()}
    if not values.get("title") or not values.get("owner"):
        raise ValueError("outer descriptions require the actual title and owner")
    references, fallback = _outer_navigation(text)
    labels = _OUTER_LABELS
    title, owner = values["title"], values["owner"]
    responsibility = f"Owner: {owner}. Subject: {scope['subject']}. Responsibility layer: `{scope['layer']}`."
    if prose_language == "ko-first":
        labels = {key: key for key in _OUTER_ROUTES}
        responsibility = (
            f"소유자: {owner}. 대상: {scope['subject']}. 책임 계층: `{scope['layer']}`."
        )
    descriptions = {}
    for key, reference in references.items():
        label = (
            labels[key]
            if reference
            else ("내용" if prose_language == "ko-first" else "Content")
        )
        descriptions[key] = f"{label}: {reference or fallback}."
    prefix = (
        f"문서: {title}. " if prose_language == "ko-first" else f"Document: {title}. "
    )
    return {
        **descriptions,
        "목적과 독자": prefix + descriptions["목적과 독자"],
        "책임과 적용 범위": responsibility,
    }


def wrap_document(
    text: str,
    *,
    kind: str,
    scope: Mapping[str, str],
    lifecycle: str | None = None,
    overview: str | None = None,
    prose_language: str = "en-first",
) -> str:
    """Move existing authored meaning into the role payload; never infer approval."""
    if is_enveloped(text):
        if envelope_findings(text):
            raise ValueError("cannot reuse a malformed common outer")
        return text
    if prose_language not in {"en-first", "ko-first", "native", "owner-defined"}:
        raise ValueError("common wrapper prose language is unregistered")
    contract = _json(ROOT, CONTRACT)
    if kind not in contract["payload_profiles"]:
        raise ValueError(f"unknown common document kind: {kind}")
    parse_scope(json.dumps(dict(scope)), template=True)
    if (
        lifecycle is not None
        and lifecycle not in contract["metadata"]["lifecycle"]["enum"]
    ):
        raise ValueError("explicit common lifecycle is unsupported")
    lines = text.splitlines(keepends=True)
    end = next(
        (i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None
    )
    if not lines or lines[0].strip() != "---" or end is None:
        raise ValueError("ordinary common document needs its original frontmatter")
    header = lines[:end]
    if any(re.match(r"scope\s*:", line) for line in header):
        raise ValueError("unwrapped document already has an independent scope")
    header += ["scope: " + json.dumps(dict(scope), ensure_ascii=False) + "\n"]
    if lifecycle is not None:
        if any(re.match(r"lifecycle\s*:", line) for line in header):
            raise ValueError("unwrapped document already has an independent lifecycle")
        header += ["lifecycle: " + json.dumps(lifecycle) + "\n"]
    body = "".join(lines[end + 1 :]).lstrip("\n")
    title = re.match(r"# [^\n]+\n", body)
    if title is None:
        raise ValueError("ordinary common document needs its original H1")
    payload = body[title.end() :].lstrip("\n")
    visible = _visible_lines(payload)
    shifted = []
    for index, line in enumerate(payload.splitlines(keepends=True)):
        match = _HEADING.fullmatch(visible[index]) if index < len(visible) else None
        if match and 2 <= len(match[1]) <= 4:
            line = re.sub(r"^( {0,3})", r"\1##", line, count=1)
        elif match and len(match[1]) > 4:
            raise ValueError("role payload exceeds the supported H4 source depth")
        shifted.append(line)
    prefix = "".join(header) + "---\n" + title.group() + "\n"
    payload = "".join(shifted).rstrip()
    skeleton = _render_outer(prefix, payload, {})
    descriptions = outer_descriptions(
        skeleton, scope=scope, prose_language=prose_language
    )
    if overview is not None:
        descriptions = {**descriptions, "목적과 독자": overview}
    return _render_outer(prefix, payload, descriptions)


def native_payload(
    text: str,
    *,
    require_outer: bool = False,
    root: Path = ROOT,
    profile_id: str | None = None,
    path: str = "",
) -> str:
    """Extract the single fenced native output without injecting document metadata."""
    if NATIVE_START not in text and NATIVE_END not in text:
        if require_outer:
            raise ValueError(
                "current native Markdown definition requires its common outer"
            )
        if is_enveloped(text):
            raise ValueError("native definition has no explicit output payload")
        return text
    if text.count(NATIVE_START) != 1 or text.count(NATIVE_END) != 1:
        raise ValueError("native definition needs one payload marker pair")
    if envelope_findings(text, root=root):
        raise ValueError("native definition has an invalid common outer")
    if profile_id is not None:
        canonical_metadata(
            text, profile_id=profile_id, path=path, root=root, template=True
        )
    before, remainder = text.split(NATIVE_START, 1)
    payload, after = remainder.split(NATIVE_END, 1)
    if not is_enveloped(before + after):
        raise ValueError("native payload markers require the common definition outer")
    parent = child = None
    selected = False
    for line in _visible_lines(before):
        match = _HEADING.fullmatch(line)
        if match and len(match[1]) == 2:
            parent, child = match[2], None
        elif match and len(match[1]) == 3:
            child = match[2]
    layout = _layout(root)
    payload_parent = list(layout)[1]
    selected = parent == payload_parent and child == layout[payload_parent][1]
    if not selected or not before.endswith("\n"):
        raise ValueError(
            "native output must be inside the registered role payload section"
        )
    if any(
        (match := _HEADING.fullmatch(line)) and len(match[1]) <= 3
        for line in _visible_lines(payload)
    ):
        raise ValueError("native payload markers cross a document section boundary")
    lines = payload.strip("\n").splitlines(keepends=True)
    opening = re.fullmatch(r"(`{3,}|~{3,})[^\n]*\n", lines[0]) if lines else None
    if opening is None or len(lines) < 2 or lines[-1].strip() != opening[1]:
        raise ValueError("native payload must be one complete fenced block")
    if any(line.strip() == opening[1] for line in lines[1:-1]):
        raise ValueError("native output contains an ambiguous fence")
    return "".join(lines[1:-1])


def common_contract_adopted(registry) -> bool:
    return any(
        record.get("contract_id") == "WORKSPACE-DOCUMENT-CORE"
        and record.get("state") == "adopted"
        for record in registry.contract_adoptions
    )


def validate_common_document(registry, profile, *, text, path, root, add) -> None:
    """Adapt the common admission contract to the document diagnostic sink."""
    adopted = common_contract_adopted(registry)
    if is_enveloped(text) and not adopted:
        add(
            "DOC_COMMON_DOCUMENT",
            actual="common contract is not locally adopted",
            expected="an adopted local common-document contract",
            fixable=False,
            message="Proposed or approved contract metadata does not establish local adoption.",
        )
    for issue in common_document_findings(
        text,
        profile_id=profile.id,
        path=path,
        root=root or ROOT,
        require_outer=adopted,
    ):
        add(
            "DOC_COMMON_DOCUMENT",
            actual=issue,
            expected="the adopted common outer and one metadata meaning source",
            fixable=False,
            message=issue,
        )
