"""A05-PARALLEL-ROLES native subagent WBS, disjoint write-scope leases, and generation guard.

Enforces that PARALLEL execution uses the parent session's native subagent
mechanism (never external CLI worker pools or API SDK loops), checks DAG
dependencies and disjoint write-scope leases, verifies A04/A04A store state and
generation before claim and integration, and builds explicit fresh-context
handoff packets for Antigravity subagents.
"""

from __future__ import annotations

from dataclasses import dataclass, field

try:
    from .memory_state_guard import StoreIdentity, admit_write
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from memory_state_guard import StoreIdentity, admit_write

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ALLOWED_MECHANISMS = frozenset({"native_subagent"})
NODE_STATES = frozenset({"pending", "running", "settled", "failed", "cancelled"})


class ParallelPolicyError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass
class WbsNode:
    node_id: str
    role: str
    depends_on: tuple[str, ...] = ()
    write_scope: tuple[str, ...] = ()
    state: str = "pending"
    conversation_id: str | None = None


@dataclass
class ParallelCoordinator:
    identity: StoreIdentity
    nodes: dict[str, WbsNode] = field(default_factory=dict)
    active_leases: dict[str, str] = field(default_factory=dict)  # path -> node_id

    def add_node(self, node: WbsNode) -> None:
        if node.node_id in self.nodes:
            raise ParallelPolicyError(
                "DUPLICATE_NODE", f"node {node.node_id!r} already exists"
            )
        self.nodes[node.node_id] = node

    def _check_store_active(
        self, writer_generation: int, *, propagate_verify_token: bool
    ) -> None:
        if propagate_verify_token:
            raise ParallelPolicyError(
                "VERIFY_TOKEN_PROPAGATION_FORBIDDEN",
                "verify_only tokens must never be propagated to ordinary subagents",
            )
        if self.identity.state != "active":
            raise ParallelPolicyError(
                "STORE_NOT_ACTIVE",
                f"ordinary parallel delegation blocked in store state {self.identity.state!r}",
            )
        admit_write(
            self.identity,
            writer_workspace_id=self.identity.workspace_id,
            writer_generation=writer_generation,
            operation="parallel_claim",
        )

    def claim(
        self,
        node_id: str,
        *,
        mechanism: str,
        writer_generation: int,
        conversation_id: str | None = None,
        propagate_verify_token: bool = False,
    ) -> WbsNode:
        if mechanism not in ALLOWED_MECHANISMS:
            raise ParallelPolicyError(
                "NON_NATIVE_PARALLEL_FORBIDDEN",
                f"mechanism {mechanism!r} is not native subagent delegation",
            )
        self._check_store_active(
            writer_generation, propagate_verify_token=propagate_verify_token
        )
        if node_id not in self.nodes:
            raise ParallelPolicyError("UNKNOWN_NODE", f"unknown node {node_id!r}")
        node = self.nodes[node_id]
        if node.state != "pending":
            raise ParallelPolicyError(
                "INVALID_NODE_STATE", f"node {node_id!r} is {node.state!r}, not pending"
            )
        for dep in node.depends_on:
            if dep not in self.nodes or self.nodes[dep].state != "settled":
                raise ParallelPolicyError(
                    "UNSATISFIED_DEPENDENCY",
                    f"node {node_id!r} requires settled dependency {dep!r}",
                )
        for path in node.write_scope:
            owner = self.active_leases.get(path)
            if owner is not None and owner != node_id:
                raise ParallelPolicyError(
                    "LEASE_CONFLICT",
                    f"write path {path!r} already leased by {owner!r}",
                )
        for path in node.write_scope:
            self.active_leases[path] = node_id
        node.state = "running"
        node.conversation_id = conversation_id
        return node

    def finish(self, node_id: str, outcome: str, *, writer_generation: int) -> WbsNode:
        if outcome not in {"settled", "failed", "cancelled"}:
            raise ParallelPolicyError("INVALID_OUTCOME", f"invalid outcome {outcome!r}")
        if node_id not in self.nodes:
            raise ParallelPolicyError("UNKNOWN_NODE", f"unknown node {node_id!r}")
        node = self.nodes[node_id]
        if node.state != "running":
            raise ParallelPolicyError(
                "INVALID_NODE_STATE", f"node {node_id!r} is {node.state!r}, not running"
            )
        if outcome == "settled":
            self._check_store_active(writer_generation, propagate_verify_token=False)
        for path in node.write_scope:
            if self.active_leases.get(path) == node_id:
                del self.active_leases[path]
        node.state = outcome
        return node

    def build_antigravity_handoff_packet(
        self,
        node_id: str,
        *,
        task_id: str,
        request_revision: int,
        question_budget_remaining: int,
        authority_ceiling: str,
        acceptance_criteria: list[str],
    ) -> dict[str, object]:
        """Build an explicit fresh-context handoff packet for an Antigravity child."""
        if node_id not in self.nodes:
            raise ParallelPolicyError("UNKNOWN_NODE", f"unknown node {node_id!r}")
        node = self.nodes[node_id]
        return {
            "provider": "antigravity",
            "mechanism": "invoke_subagent",
            "model_default": "inherit",
            "node_id": node.node_id,
            "role": node.role,
            "task_id": task_id,
            "request_revision": request_revision,
            "workspace_id": self.identity.workspace_id,
            "generation": self.identity.generation,
            "question_budget_remaining": question_budget_remaining,
            "owned_write_scope": list(node.write_scope),
            "authority_ceiling": authority_ceiling,
            "acceptance_criteria": list(acceptance_criteria),
        }
