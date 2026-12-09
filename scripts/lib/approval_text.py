"""Refuse a check result or role string offered as an approving instruction.

W01: an approving instruction in a Task's Lifecycle Authorizations table is the
user's text. This denylist refuses known non-consent shapes (a check result, a
role string, an approval by someone other than the user); it cannot
authenticate consent, which stays with the user under Approval Boundaries.
"""

from __future__ import annotations

from pathlib import Path
import re

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

_CHECK_WORDS = (
    r"(?:(?:all|required|status|hosted|pr|github|the|unit|integration)\s+)*"
    r"(?:ci|checks?|workflows?|pipelines?|builds?|tests?|actions|lint|"
    r"coverage|scans?|runs?|jobs?|validations?|validators?|(?:doc-)?readiness|"
    r"pre-commit|pytest|qa|reviews?|검사|테스트)"
)
_NON_CONSENT = re.compile(
    rf"^(?:status|result)?\s*:?\s*{_CHECK_WORDS}\b.*"
    r"\b(?:pass(?:ed|es|ing)?|green|success(?:ful(?:ly)?)?|succeed(?:ed|s)?|ok|"
    r"completed|clean|통과|성공)(?:\b|$|\s)"
    r"|^(?:pass(?:ed)?|green|success(?:ful)?)\b"
    r"|^(?:the\s+)?(?:task\s+)?(?:owner|role|assignee|approver|reviewer)\b"
    r"|^(?:approved\b|assigned to|lgtm|merged|self-approved|auto-approved|"
    r"agents?\b|담당)",
    re.IGNORECASE,
)
# Text that names the user is the convention ("User on DATE: ..."); the guard
# refuses only non-consent shapes that do not, and cannot authenticate consent.
_USER = re.compile(
    r"^user\s+(?:on\s*\d|decision|message|instruction)"
    r"|\bthe user\b(?![-\w])|\bby user\s+\d|\(user,|[—-]\s*user\s+\d"
    r"|\buser (?:on \d|(?:message|decision|instruction) \d|(?:approved|chose|said|asked)\b)",
    re.IGNORECASE,
)


def non_consent(instruction: str, root: Path) -> bool:
    """Refuse a check result or role string offered as the approving text."""

    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", instruction)
    text = re.sub(r"&\w+;|&#\d+;", " ", text)
    text = re.sub(r"[*_`\"']", "", text)
    text = re.sub(r"^[\W\d\s]+", "", text)
    if _USER.search(text):
        return False
    roles = [
        path.stem.replace("-", " ")
        for path in (root / ".agents/roles").glob("*.md")
        if path.stem != "README"
    ]
    spaced = text.replace("-", " ")
    leading_role = any(re.match(rf"{re.escape(r)}\b", spaced, re.I) for r in roles)
    return leading_role or bool(_NON_CONSENT.search(text))
