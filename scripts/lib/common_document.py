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
    required = contract.get("required_sections")
    if (
        not isinstance(required, list)
        or list(value.values())[1][1] not in required
        or not set(required) <= set(rules)
    ):
        raise ValueError(f"{CONTRACT}: the role payload section must be required")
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
    required = set(_json(root, CONTRACT)["required_sections"])
    actual = [
        (len(match[1]), match[2])
        for line in _visible_lines(text)
        if (match := _HEADING.fullmatch(line)) and len(match[1]) in {2, 3}
    ]
    present = set(actual)
    # An H3 stays only when it is written, and an H2 only above such an H3.
    expected = [
        entry
        for parent, children in layout.items()
        if (kept := [c for c in children if c in required or (3, c) in present])
        for entry in [(2, parent), *((3, child) for child in kept)]
    ]
    if actual != expected:
        return [
            "common outer requires its registered H2/H3 headings in order, "
            "the required sections and no empty H2"
        ]
    return []


_PAYLOAD = "본문과 규칙"
_SELF_LINK = re.compile(r"\[[^\]]*\]\(#[^)]*\)")
_TITLE_PREFIX = re.compile(r"^(?:Document|문서): [^.]+\. ")
_LABEL_WORDS = 3


def pointer_only_sections(text: str) -> list[str]:
    """Name each outer H3 that only links back into its own document."""
    titles = {title for pair in _layout().values() for title in pair} - {_PAYLOAD}
    bodies: dict[str, list[str]] = {}
    current = None
    for line in _visible_lines(text):
        match = _HEADING.fullmatch(line)
        if match and len(match[1]) <= 3:
            current = match[2] if match[2] in titles else None
        elif current is not None and line.strip():
            bodies.setdefault(current, []).append(line)
    found = []
    for title, lines in bodies.items():
        body = " ".join(lines)
        rest = _TITLE_PREFIX.sub("", _SELF_LINK.sub("", body))
        # Without its self links, a pointer leaves a short label at most.
        if (
            _SELF_LINK.search(body)
            and "](" not in rest
            and "[code content]" not in rest
            and len(re.findall(r"\w+", rest)) <= _LABEL_WORDS
        ):
            found.append(title)
    return found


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
    if not findings:
        findings += [
            f"omit `{title}`: it only links back into this document"
            for title in pointer_only_sections(text)
        ]
    try:
        canonical_metadata(
            text, profile_id=profile_id, path=path, root=root, template=template
        )
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as error:
        findings.append(str(error))
    return findings


def _render_outer(prefix: str, payload: str, overview: str | None) -> str:
    if not payload.strip():
        raise ValueError("common wrapper requires a role payload")
    bodies = {"목적과 독자": overview, _PAYLOAD: payload}
    output = prefix
    for parent, children in _layout().items():
        kept = [child for child in children if bodies.get(child)]
        if kept:
            output += f"## {parent}\n\n"
        for child in kept:
            output += f"### {child}\n\n{bodies[child]}\n\n"
    return output.rstrip() + "\n"


def wrap_document(
    text: str,
    *,
    kind: str,
    scope: Mapping[str, str],
    lifecycle: str | None = None,
    overview: str | None = None,
) -> str:
    """Move existing authored meaning into the role payload; never infer approval."""
    if is_enveloped(text):
        if envelope_findings(text):
            raise ValueError("cannot reuse a malformed common outer")
        return text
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
    return _render_outer(prefix, payload, overview)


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
