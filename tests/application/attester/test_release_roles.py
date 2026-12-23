"""Each installer role ships a module set that actually imports and runs."""

import importlib.util
import io
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

WORKLOAD = Path(__file__).resolve().parents[3] / "producer"
spec = importlib.util.spec_from_file_location(
    "install", WORKLOAD / "attester/install.py"
)
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)

ATTESTER_ONLY = {
    "attestation",
    "attester",
    "dns_resolver",
    "source_check",
    "source_fetch",
}


def release(role):
    """A directory holding exactly the files the installer ships for a role."""
    root = Path(tempfile.mkdtemp())
    for name in install.role_files(role):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        source = install.SOURCES[name.partition("/")[0]] + name.partition("/")[2]
        shutil.copyfile(WORKLOAD.parent / source, target)
    return root


def run(root, code):
    return subprocess.run(
        [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {str(root)!r}); {code}"],
        capture_output=True,
        check=False,
        text=True,
    )  # fmt: skip


COMMIT = "0" * 39 + "1"


@unittest.skipUnless(sys.platform == "linux", "Linux installer only")
class ArchiveTests(unittest.TestCase):
    """The installer takes only the exact regular files of one commit."""

    def read(self, members, commit=COMMIT):
        archive = Path(self.enterContext(tempfile.TemporaryDirectory())) / "a.tar"
        headers = {"comment": commit} if commit else {}
        with tarfile.open(archive, "w", pax_headers=headers) as tar:
            for name, kind in members:
                info = tarfile.TarInfo(name)
                info.type = kind
                info.linkname = "elsewhere" if kind != tarfile.REGTYPE else ""
                info.size = 1 if kind == tarfile.REGTYPE else 0
                tar.addfile(info, io.BytesIO(b"x"))
        # Ownership is covered by install-check.sh, which runs as root.
        with mock.patch.object(install, "_root_only"):
            return install._members(archive, install.role_files("attester"))

    def members(self):
        names = install.role_files("attester") - {"requirements.lock"}
        lock = install.SOURCES["requirements.lock"]
        return [
            (name, tarfile.REGTYPE)
            for name in [*(f"producer/{n}" for n in sorted(names)), lock]
        ]

    def test_complete_archive_is_read(self):
        extra = ("producer/hermes-plugin/tools.py", tarfile.REGTYPE)
        commit, files = self.read([*self.members(), extra])
        self.assertEqual(COMMIT, commit)
        self.assertEqual(install.role_files("attester"), set(files))

    def test_ambiguous_or_incomplete_archive_is_refused(self):
        good = self.members()
        module = ("producer/publisher/attester.py", tarfile.REGTYPE)
        lock = (install.SOURCES["requirements.lock"], tarfile.REGTYPE)
        rest = [item for item in good if item != module]
        no_lock = [item for item in good if item != lock]
        for name, members in {
            "duplicate module": [*good, module],
            "duplicate lock": [*good, lock],
            "symlink": [*rest, (module[0], tarfile.SYMTYPE)],
            "hard link": [*rest, (module[0], tarfile.LNKTYPE)],
            "missing module": rest,
            "dot prefix": [*rest, ("./" + module[0], tarfile.REGTYPE)],
            "nested prefix": [*rest, ("x/" + module[0], tarfile.REGTYPE)],
            "lock from the module folder": [
                *no_lock,
                ("producer/publisher/requirements.lock", tarfile.REGTYPE),
            ],
            "former layout": [
                (n.replace("producer/", "infra/07-workflow/", 1), k) for n, k in good
            ],
        }.items():
            with self.subTest(name), self.assertRaises(SystemExit):
                self.read(members)

    def test_archive_without_a_commit_id_is_refused(self):
        for commit in (None, "main", "0" * 39):
            with self.subTest(commit=commit), self.assertRaises(SystemExit):
                self.read(self.members(), commit)


class ReleaseRoleTests(unittest.TestCase):
    def test_publisher_role_keeps_signing_and_fetching_out(self):
        shipped = {Path(n).stem for n in install.role_files("publisher")}
        self.assertFalse(shipped & ATTESTER_ONLY)

    def test_attester_role_adds_only_the_attester_modules(self):
        publisher = install.role_files("publisher")
        attester = install.role_files("attester")
        self.assertEqual(
            {f"publisher/{m}.py" for m in ATTESTER_ONLY}, attester - publisher
        )

    def test_default_prefix_per_role(self):
        self.assertEqual(Path("/opt/hermes-publisher"), install.PREFIX["publisher"])
        self.assertEqual(Path("/opt/hermes-attester"), install.PREFIX["attester"])

    def test_publisher_release_imports_its_cli(self):
        root = release("publisher")
        self.addCleanup(shutil.rmtree, root)
        result = run(root, "import publisher.cli")
        self.assertEqual(0, result.returncode, result.stderr)

    def test_publisher_release_refuses_attest_queue_without_traceback(self):
        root = release("publisher")
        self.addCleanup(shutil.rmtree, root)
        result = run(
            root,
            "import publisher.cli as c; raise SystemExit(c.main(["
            "'attest-queue', '--gateway', 'https://g.example', '--auth-header-file', 'a',"
            " '--signing-key', 'k', '--key-id', 'x', '--state-dir', 's',"
            " '--evidence-dir', 'e']))",
        )
        self.assertNotEqual(0, result.returncode)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("operation_rejected", result.stdout)

    def test_attester_release_offers_attest_queue(self):
        root = release("attester")
        self.addCleanup(shutil.rmtree, root)
        result = run(
            root, "import publisher.cli as c; c.main(['attest-queue', '--help'])"
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("--signing-key", result.stdout)

    @unittest.skipUnless(sys.platform == "linux", "Linux attester only")
    def test_attester_release_runs_dns_helper(self):
        root = release("attester")
        self.addCleanup(shutil.rmtree, root)
        result = run(
            root,
            "import socket; from publisher import dns_resolver as d; "
            "assert d.resolve('localhost', 443, type=socket.SOCK_STREAM)",
        )
        self.assertEqual(0, result.returncode, result.stderr)


if __name__ == "__main__":
    unittest.main()
