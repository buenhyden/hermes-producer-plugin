"""Profile-home binding: the plugin consumes the core's trusted scope override.

The Hermes core is not part of this repository, so the three functions the
plugin reads from ``hermes_constants`` are replaced by a ContextVar stub that is
visible only while a test runs. No subprocess is started and no network is used.
"""

import contextvars
import importlib
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

if os.name != "nt":
    raise unittest.SkipTest("Windows backend")

from ._bundle import SCRATCH  # builds the deployed package

# isort: split

from research_report import home, source_transport, tools

_OVERRIDE = contextvars.ContextVar("hermes_home_override", default=None)


def _core_stub():
    """The three override functions of the core's ``hermes_constants``."""
    module = types.ModuleType("hermes_constants")
    module.get_hermes_home_override = _OVERRIDE.get
    module.set_hermes_home_override = _OVERRIDE.set
    module.reset_hermes_home_override = _OVERRIDE.reset
    return module


@contextmanager
def scope(path):
    token = sys.modules["hermes_constants"].set_hermes_home_override(path)
    try:
        yield
    finally:
        sys.modules["hermes_constants"].reset_hermes_home_override(token)


class Tests(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix="ph-", dir=str(SCRATCH)))
        self.addCleanup(lambda: shutil.rmtree(self.base, ignore_errors=True))
        self.owner = self.base / "profiles" / "research-host"
        self.default = self.base / "default"
        self.owner.mkdir(parents=True)
        self.default.mkdir()
        keep = {"SystemRoot": os.environ["SystemRoot"]}
        keep.update(
            {
                key: str(self.base)
                for key in (
                    "HOME",
                    "USERPROFILE",
                    "TEMP",
                    "TMP",
                    "TMPDIR",
                    "APPDATA",
                    "LOCALAPPDATA",
                )
            }
        )
        keep["HERMES_HOME"] = str(self.default)
        keep["INERT_TEST_CANARY"] = "no-inherit"
        env = patch.dict(os.environ, keep, clear=True)
        env.start()
        self.addCleanup(env.stop)
        core = patch.dict(sys.modules, {"hermes_constants": _core_stub()})
        core.start()
        self.addCleanup(core.stop)
        self.addCleanup(importlib.reload, tools)

    def test_owner_module_paths_and_default_ambient_owner_split(self):
        self.assertEqual(home.hermes_home(), self.default)
        with scope(self.owner):
            override = sys.modules["hermes_constants"].get_hermes_home_override
            self.assertEqual(Path(override()), self.owner)
            importlib.reload(tools)
            self.assertEqual(tools.HERMES_HOME, self.owner)
            self.assertEqual(
                tools.SOURCE_DIR, self.owner / "data/research-source-evidence"
            )
            self.assertEqual(
                tools.REPORT_DIR, self.owner / "data/research-report-store"
            )
            self.assertEqual(
                tools.OUTBOX_DIR, self.owner / "data/research-report-outbox"
            )
            self.assertEqual(
                tools._report_roots(), {str(self.owner / "cache/research-tmp-v2")}
            )
            self.assertEqual(tools.SECRET_FILE.parent, self.owner / "secrets")
            self.assertEqual(os.environ["HERMES_HOME"], str(self.default))
        self.assertEqual(home.hermes_home(), self.default)
        self.assertFalse((self.owner / "data").exists())
        self.assertFalse((self.default / "data").exists())

    def test_child_environment_uses_exact_context_and_drops_unlisted_env(self):
        with scope(self.owner):
            result = source_transport._environment(owner_home=self.owner)
        self.assertEqual(result["HERMES_HOME"], str(self.owner))
        self.assertNotIn("INERT_TEST_CANARY", result)
        self.assertEqual(
            source_transport._environment()["HERMES_HOME"], str(self.default)
        )

    def test_wrong_owner_refuses_before_child_job_or_spawn(self):
        never = Mock(side_effect=AssertionError("no child resources"))
        transport = source_transport.webhook_transport
        with (
            scope(self.owner),
            patch.object(transport, "_winproc", never),
            patch.object(source_transport.subprocess, "Popen", never),
        ):
            with self.assertRaisesRegex(
                source_transport.Failure, "profile_home_mismatch"
            ):
                source_transport._run(
                    "https://fixture.example/report", owner_home=self.default
                )
        with (
            patch.object(transport, "_winproc", never),
            patch.object(source_transport.subprocess, "Popen", never),
        ):
            with self.assertRaisesRegex(
                source_transport.Failure, "profile_home_mismatch"
            ):
                source_transport._run(
                    "https://fixture.example/report", owner_home=self.owner
                )
        never.assert_not_called()

    def test_tool_propagates_loaded_profile_owner_into_transport(self):
        with scope(self.owner):
            importlib.reload(tools)
        fetch = Mock(return_value="inert")
        with scope(self.owner), patch.object(source_transport, "fetch", fetch):
            fetcher = tools._source_fetcher(9999999999)
            self.assertEqual(fetcher("https://fixture.example/report"), "inert")
        self.assertEqual(fetch.call_args.kwargs["owner_home"], self.owner)
        self.assertEqual(fetch.call_count, 1)

    def test_explicit_standalone_environ_keeps_existing_contract(self):
        with scope(self.owner):
            environ = {"HERMES_HOME": str(self.default)}
            self.assertEqual(home.hermes_home(environ, "win32"), self.default)
        self.assertEqual(home.hermes_home(), self.default)

    def test_bad_core_override_does_not_fall_back(self):
        # Test the plugin guard, not the setter: the core builds absolute scopes.
        core = sys.modules["hermes_constants"]
        with patch.object(core, "get_hermes_home_override", return_value="../x"):
            with self.assertRaisesRegex(ValueError, "invalid_profile_home_binding"):
                home.hermes_home()

    def test_core_scope_points_at_its_own_native_storage(self):
        with scope(self.owner):
            importlib.reload(tools)
            _collection, _validator, records = tools._modules()
            owner_store = records.PrivateRecords(tools.SOURCE_DIR)
            try:
                with owner_store.lock("fixture"):
                    owner_store.create("one", b"synthetic evidence")
                    self.assertEqual(owner_store.read("one"), b"synthetic evidence")
            finally:
                owner_store.close()
        self.assertFalse((self.default / "data").exists())

    def test_wrong_or_missing_runtime_scope_blocks_both_handlers_before_effects(self):
        with scope(self.owner):
            importlib.reload(tools)
        enter = Mock(side_effect=AssertionError("no handler effects"))
        with patch.multiple(tools, _submit=enter, _cron=enter, _record_metrics=enter):
            for active in (None, self.default):
                with self.subTest(active=active), scope(active):
                    self.assertEqual(
                        json.loads(tools.handle_submit_report({})),
                        {"ok": False, "error": "submission_unavailable"},
                    )
                    self.assertEqual(
                        json.loads(tools.handle_collect_source({})),
                        {"ok": False, "error": "source_unavailable"},
                    )
        enter.assert_not_called()
        self.assertFalse((self.owner / "data").exists())
        self.assertFalse((self.default / "data").exists())

    def test_same_runtime_scope_reaches_the_original_handler_paths(self):
        with scope(self.owner):
            importlib.reload(tools)
        submit = Mock(return_value={"ok": True})
        metrics = Mock()
        cron = Mock(side_effect=ValueError("not_a_cron_run"))
        with (
            scope(self.owner),
            patch.multiple(tools, _submit=submit, _cron=cron, _record_metrics=metrics),
        ):
            self.assertEqual(json.loads(tools.handle_submit_report({})), {"ok": True})
            self.assertEqual(
                json.loads(tools.handle_collect_source({})),
                {"ok": False, "error": "not_a_cron_run"},
            )
        for callback in (submit, metrics, cron):
            callback.assert_called_once()

    def test_unscoped_module_does_not_adopt_other_profile_at_call(self):
        importlib.reload(tools)
        self.assertTrue(tools._profile_home_agrees())
        with scope(self.owner):
            self.assertFalse(tools._profile_home_agrees())
        with scope(self.default):
            self.assertTrue(tools._profile_home_agrees())


if __name__ == "__main__":
    unittest.main(verbosity=2)
