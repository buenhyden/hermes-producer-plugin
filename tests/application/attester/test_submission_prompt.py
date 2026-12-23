"""The research prompt asks for exactly what the plugin accepts."""

import re
import sys
import unittest
from pathlib import Path

WORKLOAD = Path(__file__).resolve().parents[3] / "producer"
PROMPT = WORKLOAD.parent / "prompt/research-submission-prompt.txt"


class SubmissionPromptTests(unittest.TestCase):
    """The tracked prompt asks for exactly what the plugin accepts."""

    def setUp(self):
        sys.path.insert(0, str(WORKLOAD / "hermes-plugin"))
        import tools  # type: ignore

        self.tools = tools
        self.prompt = PROMPT.read_text(encoding="utf-8")

    def test_prompt_names_the_fields_the_tool_sets_and_accepts(self):
        parameters = self.tools.SUBMIT_RESEARCH_REPORT_SCHEMA["parameters"]
        self.assertIn(
            "with payload and report_path; source_receipts is optional", self.prompt
        )
        self.assertIn("pairs each item with its collected page by item_id", self.prompt)
        self.assertEqual(
            set(parameters["properties"]),
            {"payload", "source_receipts", "report_path"},
        )
        self.assertNotIn("report_markdown", self.prompt)
        # 2026-11-29 DevOps: the retry passed the stored report.report_path from
        # the result and was refused; the retry must reuse the first call's path.
        self.assertIn(
            "with the report_path you passed in the first call, never "
            "report.report_path from the result",
            self.prompt,
        )
        self.assertIn('payload has schema_version "1.0" and items', self.prompt)
        self.assertIn("exactly item_id and source_url", self.prompt)
        for trusted in (
            "identity",
            "timestamps",
            "source text",
            "source digest",
            "idempotency key",
        ):
            self.assertIn(trusted, self.prompt)
        item = re.search(r"Each item has exactly (.*?)\.", self.prompt)[1]
        self.assertEqual(
            self.tools._ITEM_FIELDS, set(re.findall(r"[a-z_]+", item)) - {"and"}
        )

    def sentences(self):
        return [x.strip() for x in re.split(r"(?<=[.;:])\s+", self.prompt)]

    def test_prompt_finalizes_the_report_before_one_submission_and_sending(self):
        self.assertTrue(self.prompt.startswith("DIRECT RESEARCH SUBMISSION"))
        self.assertEqual(self.prompt.count("DIRECT RESEARCH SUBMISSION"), 1)
        order = [
            self.prompt.index(step)
            for step in ("Step 1. Write the complete report", "Step 2.", "Step 3.")
        ]
        order.append(self.prompt.index("Step 4."))
        self.assertEqual(order, sorted(order))
        self.assertIn("call submit_research_report once", self.prompt)
        self.assertIn("Do not send the email or Telegram before step 3", self.prompt)
        for path in ("email_path", "telegram_path", "report_sha256"):
            self.assertIn(path, self.prompt)
        self.assertIn("never resend an email", self.prompt)
        self.assertIn(
            "record the email, Telegram and Gateway results separately", self.prompt
        )
        self.assertIn("mktemp -d", self.prompt)
        self.assertIn("report BLOCKED instead of shortening it", self.prompt)
        (fallback,) = [x for x in self.sentences() if "not preserved" in x]
        self.assertIn("If that is still BLOCKED", fallback)
        self.assertIn("call it with items []:", self.prompt)
        self.assertNotIn("source_receipts []", self.prompt)
        self.assertIn("only the Gateway submission is skipped", self.prompt)
        self.assertIn(
            "Then update the report file so it names each kept item's final "
            "source_url exactly as returned",
            self.prompt,
        )
        self.assertIn(
            "The tool leaves out each item its page does not back and names it in "
            "dropped_items: never call again for those items. One exception: error "
            "source_quality means no item is backed, and its failed_items say why; "
            "call submit_research_report once more, items [], with the report_path "
            "you passed in the first call, never report.report_path from the result, "
            "leaving the file unchanged. Send the email and Telegram "
            "only after that call, and "
            "never call submit_research_report again after it.",
            self.prompt,
        )
        self.assertIn("exactly the text of telegram_path", self.prompt)
        self.assertIn("call submit_research_report once more", self.prompt)
        self.assertNotIn("do not call submit", self.prompt)
        self.assertNotIn("does not keep the full report", self.prompt)

    def test_prompt_writes_the_report_to_a_private_file(self):
        self.assertTrue(
            self.prompt.startswith(
                "DIRECT RESEARCH SUBMISSION (additional, contract v3):"
            )
        )
        self.assertIn(
            "into a new file such as report.md inside a directory you create with "
            "mktemp -d for this run",
            self.prompt,
        )
        self.assertIn("never a draft, outline, summary, pointer", self.prompt)
        self.assertIn("names each item's source URL", self.prompt)
        self.assertIn("at least 800 characters", self.prompt)
        self.assertIn(
            "report_path is the absolute path of the report file from step 1",
            self.prompt,
        )
        (blocked,) = [x for x in self.sentences() if x.startswith("A BLOCKED result")]
        for reason in ("too short", "missing an item's source URL", "mktemp -d"):
            self.assertIn(reason, blocked)
        self.assertIn(
            "fix the report file and call submit_research_report once more", self.prompt
        )

    def test_prompt_sends_the_stored_report_on_a_conflict(self):
        self.assertIn(
            "Otherwise, whenever a result carries report paths, including ok false with "
            "report_conflict, send those stored files unchanged and never submit "
            "again for this run.",
            self.prompt,
        )

    def test_prompt_never_uses_the_shared_scratch_file_or_disables_the_verifier(self):
        for sentence in self.sentences():
            if "email_body.html" in sentence:
                self.assertTrue(sentence.startswith("Never write"), sentence)
            if re.search(r"\bdisabl", sentence, re.IGNORECASE):
                self.assertTrue(sentence.startswith("Never ask to disable"), sentence)
        self.assertNotIn(
            "/scratch/",
            self.prompt.replace("~/.hermes/cache/scratch/email_body.html", ""),
        )

    def test_prompt_carries_the_owner_item_rules(self):
        # H, D-03, G-02 and G-03 as producer prompt text.
        for rule in (
            "never item-1, D6 or G7",  # H: semantic stable ids
            "One item per article, event or change",
            "product and version, CVE or GHSA, or final URL",  # H/G-01: dedupe
            "an earlier day's report",
            "a real new version, event or official correction is an update",
            "Never delete or rewrite earlier reports, acknowledgements or item ids",
            "A name you coined",  # H: titles
            "never merge several release-note changes into one item",
            "stitch separate sentences",  # H: quotes
            "a relative time is never the source time",
            "Keep the page's publish date apart from the fetch date",  # H, D-04
            "list, portal, changelog index, release list",  # D-03, G-02
            "unless the specific version or paragraph is identified",
            "Do not add scope, field, country, industry or stack fields",  # G-03
            "claim no automatic classification",
        ):
            self.assertIn(rule, self.prompt)


if __name__ == "__main__":
    unittest.main()
