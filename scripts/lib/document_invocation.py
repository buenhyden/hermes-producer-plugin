"""Share a same-contract document parse within one validation invocation."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

try:
    from .document_contract_types import Diagnostic, DocumentRegistry, ParsedDocument
    from .document_validation import validate_document_result
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_contract_types import Diagnostic, DocumentRegistry, ParsedDocument
    from document_validation import validate_document_result


CurrentParser = Callable[
    [DocumentRegistry, str, str], tuple[ParsedDocument | None, list[Diagnostic]]
]


def validated_document_and_parse(
    registry: DocumentRegistry,
    *,
    path: str,
    text: str,
    root: Path,
    parse_current: CurrentParser,
) -> tuple[tuple[Diagnostic, ...], ParsedDocument | None]:
    """Reuse validation's parse when it belongs to the current Registry."""

    result = validate_document_result(registry, path=path, text=text, root=root)
    if result.validated_registry is None:
        return result.diagnostics, None
    if result.validated_registry is registry and result.parsed_for_history:
        return result.diagnostics, result.parsed
    parsed, _diagnostics = parse_current(registry, path, text)
    return result.diagnostics, parsed
