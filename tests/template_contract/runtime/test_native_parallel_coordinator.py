"""Tests for A05-PARALLEL-ROLES native WBS coordinator, write leases, and generation guard."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import memory_state_guard as guard  # noqa: E402
import native_parallel_coordinator as npc  # noqa: E402


class NativeParallelCoordinatorTests(unittest.TestCase):
    def _coordinator(
        self, state: str = "active", gen: int = 2
    ) -> npc.ParallelCoordinator:
        ident = guard.StoreIdentity("hermes", gen, state, "workspace-memory")
        return npc.ParallelCoordinator(identity=ident)

    def test_disjoint_nodes_overlap_and_release_leases_on_finish(self) -> None:
        coord = self._coordinator()
        coord.add_node(npc.WbsNode("n1", "Developer", write_scope=("a.py",)))
        coord.add_node(npc.WbsNode("n2", "QA Inspector", write_scope=("b.py",)))
        coord.add_node(
            npc.WbsNode(
                "n3", "Code Reviewer", depends_on=("n1", "n2"), write_scope=("c.md",)
            )
        )

        coord.claim(
            "n1",
            mechanism="native_subagent",
            writer_generation=2,
            conversation_id="conv-1",
        )
        coord.claim(
            "n2",
            mechanism="native_subagent",
            writer_generation=2,
            conversation_id="conv-2",
        )
        self.assertEqual({"a.py": "n1", "b.py": "n2"}, coord.active_leases)

        with self.assertRaises(npc.ParallelPolicyError) as dep_err:
            coord.claim("n3", mechanism="native_subagent", writer_generation=2)
        self.assertEqual("UNSATISFIED_DEPENDENCY", dep_err.exception.code)

        coord.finish("n1", "settled", writer_generation=2)
        coord.finish("n2", "settled", writer_generation=2)
        self.assertEqual({}, coord.active_leases)

        coord.claim("n3", mechanism="native_subagent", writer_generation=2)
        coord.finish("n3", "settled", writer_generation=2)
        self.assertEqual("settled", coord.nodes["n3"].state)

    def test_rejects_lease_conflict_and_releases_on_cancel_or_fail(self) -> None:
        coord = self._coordinator()
        coord.add_node(npc.WbsNode("n1", "Developer", write_scope=("shared.py",)))
        coord.add_node(npc.WbsNode("n2", "Developer", write_scope=("shared.py",)))
        coord.claim("n1", mechanism="native_subagent", writer_generation=2)

        with self.assertRaises(npc.ParallelPolicyError) as err:
            coord.claim("n2", mechanism="native_subagent", writer_generation=2)
        self.assertEqual("LEASE_CONFLICT", err.exception.code)

        coord.finish("n1", "cancelled", writer_generation=2)
        self.assertEqual({}, coord.active_leases)
        coord.claim("n2", mechanism="native_subagent", writer_generation=2)
        coord.finish("n2", "failed", writer_generation=2)
        self.assertEqual({}, coord.active_leases)

    def test_rejects_cli_worker_pool_fenced_store_and_verify_token_propagation(
        self,
    ) -> None:
        coord = self._coordinator()
        coord.add_node(npc.WbsNode("n1", "Developer", write_scope=("a.py",)))
        with self.assertRaises(npc.ParallelPolicyError) as pool:
            coord.claim("n1", mechanism="cli_worker_pool", writer_generation=2)
        self.assertEqual("NON_NATIVE_PARALLEL_FORBIDDEN", pool.exception.code)

        with self.assertRaises(npc.ParallelPolicyError) as vtok:
            coord.claim(
                "n1",
                mechanism="native_subagent",
                writer_generation=2,
                propagate_verify_token=True,
            )
        self.assertEqual("VERIFY_TOKEN_PROPAGATION_FORBIDDEN", vtok.exception.code)

        fenced = self._coordinator(state="fenced")
        fenced.add_node(npc.WbsNode("n1", "Developer", write_scope=("a.py",)))
        with self.assertRaises(npc.ParallelPolicyError) as ferr:
            fenced.claim("n1", mechanism="native_subagent", writer_generation=2)
        self.assertEqual("STORE_NOT_ACTIVE", ferr.exception.code)

    def test_builds_explicit_antigravity_handoff_packet(self) -> None:
        coord = self._coordinator()
        coord.add_node(npc.WbsNode("n1", "Developer", write_scope=("scripts/a.py",)))
        pkt = coord.build_antigravity_handoff_packet(
            "n1",
            task_id="SPEC-0052-TSK-0001",
            request_revision=1,
            question_budget_remaining=4,
            authority_ceiling="approved-worktree",
            acceptance_criteria=["AC-0001"],
        )
        self.assertEqual("antigravity", pkt["provider"])
        self.assertEqual("invoke_subagent", pkt["mechanism"])
        self.assertEqual("inherit", pkt["model_default"])
        self.assertEqual(2, pkt["generation"])
        self.assertEqual(["scripts/a.py"], pkt["owned_write_scope"])


if __name__ == "__main__":
    unittest.main()
