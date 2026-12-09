#!/usr/bin/env python3
"""Verify ADR supersession stays reciprocal and acyclic."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import unittest

from tests.template_contract.support.lifecycle_support import *  # noqa: F401,F403


class LifecycleDispositionTests(LifecycleContractTestsBase):
    def test_adr_supersession_remains_reciprocal_and_acyclic(self) -> None:
        # A superseded ADR leaves Stage 02; its record sits in Stage 98.
        old = lifecycle_document(
            "docs/98.archive/01.superseded/0001-old.md",
            "sdlc:architecture-decision",
            "superseded",
            stable_identity="ADR-0001",
            relationship_values=(("superseded_by", "ADR-0002"),),
        )
        new = lifecycle_document(
            "docs/02.architecture/02.decisions/0002-new.md",
            "sdlc:architecture-decision",
            "accepted",
            stable_identity="ADR-0002",
            relationship_values=(("supersedes", "ADR-0001"),),
        )

        self.assertEqual([], self.codes((old, new)))
        stale = lifecycle_document(
            "docs/02.architecture/02.decisions/0001-old.md",
            old.profile_id,
            old.status,
            stable_identity=old.stable_identity,
            relationship_values=old.relationship_values,
        )
        self.assertIn("LIFECYCLE_NONCURRENT_STATUS", self.codes((stale, new)))
        one_sided = lifecycle_document(
            new.path,
            new.profile_id,
            new.status,
            stable_identity=new.stable_identity,
        )
        self.assertIn(
            "LIFECYCLE_SUPERSESSION_ONE_SIDED",
            self.codes((old, one_sided)),
        )

    def test_present_predecessor_must_reciprocate_a_supersedes_claim(self) -> None:
        # A predecessor in an active stage must reciprocate (ADR-0023).
        claim = lifecycle_document(
            "docs/02.architecture/02.decisions/0002-new.md",
            "sdlc:architecture-decision",
            "accepted",
            stable_identity="ADR-0002",
            relationship_values=(("supersedes", "ADR-0001"),),
        )
        current = lifecycle_document(
            "docs/02.architecture/02.decisions/0001-old.md",
            "sdlc:architecture-decision",
            "accepted",
            stable_identity="ADR-0001",
        )

        self.assertIn("LIFECYCLE_SUPERSESSION_ONE_SIDED", self.codes((current, claim)))
        self.assertEqual([], self.codes((claim,)))

    def test_archived_predecessor_and_plural_claims_follow_their_rules(self) -> None:
        archived = lifecycle_document(
            "docs/98.archive/01.superseded/0001-old.md",
            "sdlc:architecture-decision",
            "accepted",
            stable_identity="ADR-0001",
        )
        claim = lifecycle_document(
            "docs/02.architecture/02.decisions/0002-new.md",
            "sdlc:architecture-decision",
            "accepted",
            stable_identity="ADR-0002",
            relationship_values=(("supersedes", "ADR-0001"),),
        )
        # A Stage 98 body is never edited, so its successor is not checked against it.
        self.assertEqual([], self.codes((archived, claim)))

        plural = lifecycle_document(
            claim.path,
            claim.profile_id,
            claim.status,
            stable_identity="ADR-0002",
            relationship_values=(("supersedes", '["ADR-0001", "ADR-0003"]'),),
        )
        self.assertIn("LIFECYCLE_SUPERSESSION_TARGET_MISSING", self.codes((plural,)))


if __name__ == "__main__":
    unittest.main()
