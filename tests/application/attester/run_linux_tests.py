"""Run the Linux suite; a skip outside the two known ones is a failure."""

import sys
import unittest
from pathlib import Path

# One needs a blog-data checkout, the other a cached promtool image.
EXPECTED_SKIPS = (
    "BlogDataGatewayTest",
    "test_metric_text_passes_promtool",
)


def main():
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
    result = unittest.TextTestRunner().run(suite)
    unexpected = [
        f"{test.id()}: {reason}"
        for test, reason in result.skipped
        if not any(name in test.id() for name in EXPECTED_SKIPS)
    ]
    for line in unexpected:
        print(f"unexpected skip: {line}", file=sys.stderr)
    return 0 if result.wasSuccessful() and result.testsRun and not unexpected else 1


if __name__ == "__main__":
    raise SystemExit(main())
