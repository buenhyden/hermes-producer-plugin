import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import test_verify_review_bundle as fixtures
from verify_installed_producer import verify_installed


@unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
class InstalledProducerVerification(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ReviewBundleVerification()
        self.fixture.setUp()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.plugin = self.home / "plugins" / "research-report"
        self.plugin.mkdir(parents=True)
        for name, raw in self.fixture.members.items():
            (self.plugin / name.split("/")[-1]).write_bytes(raw)

    def test_matching_locked_files_pass(self):
        verify_installed(self.home, self.fixture.lock)

    def test_modified_or_missing_file_fails(self):
        target = self.plugin / "producer_0.py"
        target.write_bytes(b"altered")
        with self.assertRaises(ValueError):
            verify_installed(self.home, self.fixture.lock)
        target.unlink()
        with self.assertRaises(OSError):
            verify_installed(self.home, self.fixture.lock)

    def test_hard_link_is_refused(self):
        os.link(self.plugin / "producer_0.py", self.home / "other-link")
        with self.assertRaises(OSError):
            verify_installed(self.home, self.fixture.lock)

    def test_plugin_junction_is_refused(self):
        other_home = self.home / "other-home"
        plugins = other_home / "plugins"
        plugins.mkdir(parents=True)
        link = plugins / "research-report"
        subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(link), str(self.plugin)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(os.rmdir, link)
        with self.assertRaises(OSError):
            verify_installed(other_home, self.fixture.lock)
