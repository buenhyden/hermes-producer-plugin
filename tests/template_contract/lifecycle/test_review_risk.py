"""Quality Standards 4: the completion check requires the review a Task's risk needs."""

from __future__ import annotations

import unittest

from scripts.lib.task_effective import package_review_issue, review_risk


def task(risk: str | None, *rows: tuple[str, ...], risk_elsewhere: bool = False) -> str:
    """A generation-9 Task body with an optional Review risk row and Results.

    A row is (evidence, tool, result) for a required review row, or
    (evidence, tool, result, method, command, required).
    """
    ownership = "| Change kind | behavior | [Quality Standards](q.md) |\n"
    elsewhere = ""
    if risk is not None and not risk_elsewhere:
        ownership += f"| Review risk | {risk} | [Quality Standards](q.md) |\n"
    elif risk is not None:
        elsewhere = f"\n| Note | Value |\n| --- | --- |\n| Review risk | {risk} |\n"
    results = ""
    for row in rows:
        evidence, tool, result, *rest = row
        method, command, required = rest or ("review", "review", "true")
        exit_code = "n/a" if method == "review" else "0"
        results += (
            f"| {evidence} | AC-1 | WU1 | {method} | {'a' * 40} | {tool} | {command} "
            f"| {exit_code} | {result} | [Run](#run) | {required} | none |\n"
        )
    return (
        "## Scope\n\n### Inputs and Authority\n\n#### Ownership\n\n"
        "| Input | Required state | Source |\n| --- | --- | --- |\n"
        + ownership
        + "\n## Execution Log\n\n### Work Performed\n\nSynthetic.\n"
        + elsewhere
        + "\n## Verification Evidence\n\n### Results\n\n"
        "| Evidence | Criteria | Work Unit | Method | Candidate | Tool and Config "
        "| Command | Exit | Result | Location | Required | Resolves |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
        + results
        + "\n## Acceptance Decision\n\n### Criterion Decisions\n\nNone.\n"
        "\n## Handoff\n\n### Next Owner\n\nNone.\n"
    )


AUTHOR = ("EVD-0001", "Author review of the diff against its criteria", "PASS")
INDEPENDENT = ("EVD-0002", "Independent read-only review by code-reviewer", "PASS")
SEPARATE = ("EVD-0004", "Non-author review by a focused reviewer", "PASS")


class ReviewRiskTests(unittest.TestCase):
    def test_solo_owner_review_is_a_distinct_route_for_medium_and_high(self) -> None:
        solo = ("EVD-0020", "solo_owner_review=performed", "PASS")
        for risk in ("medium", "high"):
            with self.subTest(risk=risk):
                self.assertIsNone(package_review_issue([task(risk, solo)]))
                self.assertIsNotNone(
                    package_review_issue(
                        [
                            task(
                                risk,
                                ("EVD-0021", "solo_owner_review=not_performed", "PASS"),
                            )
                        ]
                    )
                )
                self.assertIsNotNone(
                    package_review_issue(
                        [
                            task(
                                risk,
                                ("EVD-0022", "solo_owner_review=performed", "FAIL"),
                            )
                        ]
                    )
                )
                self.assertIsNotNone(
                    package_review_issue(
                        [
                            task(
                                risk,
                                (
                                    "EVD-0023",
                                    "solo_owner_review=performed; solo_owner_review=not_performed",
                                    "PASS",
                                ),
                            )
                        ]
                    )
                )

    def test_declared_classes_are_read_and_a_missing_row_is_high(self) -> None:
        self.assertEqual("low", review_risk([task("low")]))
        self.assertEqual("medium", review_risk([task("`medium`")]))
        self.assertEqual("high", review_risk([task("high")]))
        self.assertEqual("high", review_risk([task(None)]))
        self.assertEqual("high", review_risk([task("trivial")]))
        # A package takes its most sensitive Task.
        self.assertEqual("medium", review_risk([task("low"), task("medium")]))
        self.assertEqual("high", review_risk([task("low"), task(None)]))

    def test_risk_requires_author_separate_or_independent_review(
        self,
    ) -> None:
        self_review = (
            "EVD-0005",
            "Author self-review; not an independent review",
            "PASS",
        )
        cases = {
            "low with author review": ([task("low", AUTHOR)], None),
            "low with explicit self-review": ([task("low", self_review)], None),
            "medium with author review": (
                [task("medium", AUTHOR)],
                "separate package review is unavailable",
            ),
            "medium with self-review denying independence": (
                [task("medium", self_review)],
                "separate package review is unavailable",
            ),
            "medium with independent review explicitly not performed": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0011",
                            "Author self-review; independent review not performed",
                            "PASS",
                        ),
                    )
                ],
                "separate package review is unavailable",
            ),
            "medium with separate reviewer explicitly unavailable": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0012",
                            "Author self-review; separate reviewer unavailable",
                            "PASS",
                        ),
                    )
                ],
                "separate package review is unavailable",
            ),
            "medium with author review denying non-author review": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0006",
                            "Author review, not a non-author review",
                            "PASS",
                        ),
                    )
                ],
                "separate package review is unavailable",
            ),
            "medium with non-author review": ([task("medium", SEPARATE)], None),
            "medium with non-author review and no independent review": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0014",
                            "Non-author review; independent review not performed",
                            "PASS",
                        ),
                    )
                ],
                None,
            ),
            "medium with review by a non-author": (
                [task("medium", ("EVD-0009", "Review by a non-author", "PASS"))],
                None,
            ),
            "medium with independent review": ([task("medium", INDEPENDENT)], None),
            "medium with a comma in the independent review description": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0007",
                            "Independent, read-only review by code-reviewer",
                            "PASS",
                        ),
                    )
                ],
                None,
            ),
            "medium non-author reviewing the author self-review": (
                [
                    task(
                        "medium",
                        (
                            "EVD-0008",
                            "Non-author review of the author self-review",
                            "PASS",
                        ),
                    )
                ],
                None,
            ),
            "high with only non-author review": (
                [task("high", SEPARATE)],
                "independent package review is unavailable",
            ),
            "high with non-author review and no independent review": (
                [
                    task(
                        "high",
                        (
                            "EVD-0015",
                            "Non-author review; independent review not performed",
                            "PASS",
                        ),
                    )
                ],
                "independent package review is unavailable",
            ),
            "low without review": ([task("low")], "package review is unavailable"),
            "high with author review only": (
                [task("high", AUTHOR)],
                "independent package review is unavailable",
            ),
            "high with independent review": ([task("high", INDEPENDENT)], None),
            "high with explicitly non-independent author review": (
                [
                    task(
                        "high",
                        ("EVD-0010", "Non-independent review by author", "PASS"),
                    )
                ],
                "independent package review is unavailable",
            ),
            "high with self-review denying independence": (
                [task("high", self_review)],
                "independent package review is unavailable",
            ),
            "high with independent review explicitly not performed": (
                [
                    task(
                        "high",
                        (
                            "EVD-0013",
                            "Author self-review; independent review not performed",
                            "PASS",
                        ),
                    )
                ],
                "independent package review is unavailable",
            ),
            "high with a valid independent review after a contradictory row": (
                [task("high", self_review, INDEPENDENT)],
                None,
            ),
            "missing risk with author review only": (
                [task(None, AUTHOR)],
                "independent package review is unavailable",
            ),
            "an automated command naming review is not a review": (
                [
                    task(
                        "low",
                        (
                            "EVD-0003",
                            "Python unittest",
                            "PASS",
                            "automated",
                            "`python3 -m unittest tests.test_review_risk`",
                            "true",
                        ),
                    )
                ],
                "package review is unavailable",
            ),
            "an optional independent review does not count": (
                [task("high", (*INDEPENDENT[:3], "review", "review", "false"))],
                "independent package review is unavailable",
            ),
            "Review risk outside the Ownership table is not read": (
                [task("low", AUTHOR, risk_elsewhere=True)],
                "independent package review is unavailable",
            ),
            "failed independent review": (
                [task("high", (*INDEPENDENT[:2], "FAIL"))],
                "independent package review is unavailable",
            ),
        }
        for name, (bodies, expected) in cases.items():
            with self.subTest(case=name):
                self.assertEqual(expected, package_review_issue(bodies))

    def test_explicit_native_boundary_must_be_complete_and_enforced(self) -> None:
        valid = {
            "read_only_status": "enforced",
            "source_write": "denied",
            "execution_surface": "codex-cli",
        }

        def row(fields: dict[str, str], extra: str = "") -> tuple[str, ...]:
            details = "; ".join(f"{key}={value}" for key, value in fields.items())
            return (INDEPENDENT[0], f"{INDEPENDENT[1]}; {details}{extra}", "PASS")

        # Historical labels still establish only the existing review-presence
        # contract; explicit native observations must not contradict that claim.
        self.assertIsNone(package_review_issue([task("high", INDEPENDENT)]))
        self.assertIsNone(package_review_issue([task("high", row(valid))]))
        colon_row = tuple(value.replace("=", ": ") for value in row(valid))
        self.assertIsNone(package_review_issue([task("high", colon_row)]))
        invalid = [
            {**valid, "read_only_status": state}
            for state in ("failed", "unobserved", "unsupported")
        ]
        invalid += [
            {**valid, "source_write": state} for state in ("allowed", "unobserved")
        ]
        invalid += [
            {**valid, "execution_surface": surface}
            for surface in ("null", "not-applicable", "unavailable")
        ]
        invalid += [
            {key: value for key, value in valid.items() if key != missing}
            for missing in valid
        ]
        for fields in invalid:
            with self.subTest(fields=fields):
                self.assertEqual(
                    "independent package review is unavailable",
                    package_review_issue([task("high", row(fields))]),
                )
        for field, value in valid.items():
            with self.subTest(duplicate=field):
                self.assertEqual(
                    "independent package review is unavailable",
                    package_review_issue(
                        [task("high", row(valid, f"; {field}={value}"))]
                    ),
                )


if __name__ == "__main__":
    unittest.main()
