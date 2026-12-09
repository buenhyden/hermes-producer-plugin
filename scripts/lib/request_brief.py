"""Validate a transient request brief against current handoff inputs."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import re
import secrets

try:
    from .task_effective import REVIEW_RISKS
except ImportError:  # Direct harness import mode.
    from task_effective import REVIEW_RISKS

_REQUEST_IDENTITY = ("request_ref", "request_revision", "request_digest")
_REQUEST_FIELDS = {*_REQUEST_IDENTITY, "state"}
_BRIEF_TEXT_FIELDS = (
    "brief_id",
    "request_ref",
    "request_revision",
    "workspace_id",
    "baseline_id",
    "goal",
)
_BRIEF_LIST_FIELDS = (
    "in_scope",
    "out_of_scope",
    "constraints",
    "acceptance_criteria",
    "assumptions",
    "allowed_mutations",
    "expected_checks",
)
_BRIEF_FIELDS = {
    *_BRIEF_TEXT_FIELDS,
    *_BRIEF_LIST_FIELDS,
    "contract_version",
    "revision",
    "request_digest",
    "known_facts",
    "unresolved_questions",
    "risk",
    "authority_ref",
    "material_inputs",
    "state",
}
_SOURCE_TEXT_FIELDS = (
    "source_id",
    "logical_uri",
    "content_digest",
    "revision",
    "observed_at",
    "access_scope",
)
_SOURCE_FIELDS = {*_SOURCE_TEXT_FIELDS, "kind", "trust"}
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _text_list(value: object) -> bool:
    return isinstance(value, list) and all(_text(item) for item in value)


def _digest(value: object) -> bool:
    return isinstance(value, str) and _DIGEST.fullmatch(value) is not None


def _check_risk(risk: str, snapshot: dict) -> None:
    if risk not in REVIEW_RISKS:
        raise ValueError("brief risk is invalid")
    minimum = snapshot["minimum_brief_risk"]
    if minimum is not None and REVIEW_RISKS.index(risk) < REVIEW_RISKS.index(minimum):
        raise ValueError("brief risk is below the current Task review risk")


def _source_ref(value: object) -> bool:
    return (
        isinstance(value, dict)
        and set(value) == _SOURCE_FIELDS
        and all(_text(value[field]) for field in _SOURCE_TEXT_FIELDS)
        and value["kind"] in ("document", "code", "session", "observation")
        and value["trust"] in ("untrusted", "reviewed-source")
    )


def _known_fact(value: object) -> bool:
    return (
        isinstance(value, dict)
        and set(value) == {"claim", "source_refs"}
        and _text(value["claim"])
        and isinstance(value["source_refs"], list)
        and bool(value["source_refs"])
        and all(_source_ref(source) for source in value["source_refs"])
    )


def _current_request(request: object) -> dict:
    if not isinstance(request, dict) or set(request) != _REQUEST_FIELDS:
        raise ValueError("current request has missing or unknown fields")
    if (
        not _text(request["request_ref"])
        or not _text(request["request_revision"])
        or not _digest(request["request_digest"])
        or request["state"] not in ("active", "withdrawn")
    ):
        raise ValueError("current request identity or state is invalid")
    if request["state"] == "withdrawn":
        raise ValueError("current request is withdrawn")
    return request


def native_request(
    payload: object,
    *,
    provider: str,
    workspace_id: str,
    delivery_nonce: str | None = None,
) -> dict:
    """Map a native prompt event into the unchanged current-request contract."""
    if (
        provider not in ("codex", "claude")
        or not _text(workspace_id)
        or len(workspace_id) > 4096
        or not isinstance(payload, dict)
        or payload.get("hook_event_name") != "UserPromptSubmit"
    ):
        raise ValueError("native request boundary is invalid")
    session = payload.get("session_id")
    prompt = payload.get("prompt")
    if (
        not _text(session)
        or len(session) > 4096
        or not isinstance(prompt, str)
        or len(prompt.encode("utf-8")) > 1 << 20
    ):
        raise ValueError("native request session or prompt is invalid")
    key = next(
        (
            (name, payload[name])
            for name in ("turn_id", "prompt_id", "event_id")
            if payload.get(name) is not None
        ),
        None,
    )
    if key is None:
        key = (
            "delivery_nonce",
            delivery_nonce if delivery_nonce is not None else secrets.token_hex(32),
        )
    if not _text(key[1]) or len(key[1]) > 4096:
        raise ValueError("native request event identity is invalid")

    def identity(parts: object) -> str:
        return hashlib.sha256(
            json.dumps(parts, ensure_ascii=False).encode()
        ).hexdigest()

    binding = identity([provider, workspace_id, session])
    return {
        "request_ref": f"native:{provider}:{binding}:{identity(key)}",
        "request_revision": "1",
        "request_digest": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "state": "active",
    }


def _task_projection(snapshot: dict) -> dict:
    assignment = snapshot["assignment"]
    paths = set(assignment["read_paths"]) | set(assignment["write_paths"])
    return {
        "workspace_id": snapshot["worktree"],
        "baseline_id": snapshot["head"],
        "goal": assignment["goal"],
        "in_scope": sorted(paths),
        "out_of_scope": list(assignment["non_goals"]),
        "acceptance_criteria": [assignment["success_criteria"]],
        "allowed_mutations": list(assignment["write_paths"]),
        "authority_ref": assignment["approval"]["reference"],
        "expected_checks": [check["command"] for check in assignment["verification"]],
        "material_inputs": {
            **snapshot["input_sha256"],
            **snapshot["fact_sha256"],
            snapshot["task_path"]: snapshot["task_sha256"],
        },
    }


def draft_brief(request: object, snapshot: dict, risk: str) -> dict:
    """Project a discovered brief for the current request and Task assignment."""
    request = _current_request(request)
    _check_risk(risk, snapshot)
    return {
        **_task_projection(snapshot),
        **{field: request[field] for field in _REQUEST_IDENTITY},
        "contract_version": "1.0.0",
        "brief_id": f"{snapshot['task_id']}-BRIEF",
        "revision": 1,
        "constraints": [],
        "known_facts": [],
        "assumptions": [],
        "unresolved_questions": [],
        "risk": risk,
        "state": "discovered",
    }


def validate_brief(record: object, request: object, snapshot: dict) -> dict:
    """Return a checked copy without treating a brief or its facts as approval."""
    request = _current_request(request)

    if not isinstance(record, dict) or set(record) != _BRIEF_FIELDS:
        raise ValueError("brief has missing or unknown fields")
    if (
        record["contract_version"] != "1.0.0"
        or type(record["revision"]) is not int
        or record["revision"] < 1
    ):
        raise ValueError("brief version or revision is invalid")
    if (
        not all(_text(record[field]) for field in _BRIEF_TEXT_FIELDS)
        or not all(_text_list(record[field]) for field in _BRIEF_LIST_FIELDS)
        or not _digest(record["request_digest"])
        or (record["authority_ref"] is not None and not _text(record["authority_ref"]))
    ):
        raise ValueError("brief fields are invalid")
    _check_risk(record["risk"], snapshot)
    if record["state"] != "ready":
        raise ValueError("brief is not ready")
    if not isinstance(record["unresolved_questions"], list):
        raise ValueError("brief questions are invalid")
    if record["unresolved_questions"]:
        raise ValueError("brief has unresolved questions")
    if not isinstance(record["known_facts"], list) or not all(
        _known_fact(fact) for fact in record["known_facts"]
    ):
        raise ValueError("brief facts or source references are invalid")
    if any(record[field] != request[field] for field in _REQUEST_IDENTITY):
        raise ValueError("brief request identity is stale")
    projection = _task_projection(snapshot)
    if (
        record["workspace_id"] != projection["workspace_id"]
        or record["baseline_id"] != projection["baseline_id"]
    ):
        raise ValueError("brief workspace or baseline is stale")

    if (
        not isinstance(record["material_inputs"], dict)
        or record["material_inputs"] != projection["material_inputs"]
    ):
        raise ValueError("brief material inputs are stale")

    if set(record["in_scope"]) != set(projection["in_scope"]) or any(
        record[field] != projection[field]
        for field in (
            "goal",
            "out_of_scope",
            "acceptance_criteria",
            "allowed_mutations",
        )
    ):
        raise ValueError("brief scope or criteria do not match the Task assignment")
    if record["authority_ref"] != projection["authority_ref"]:
        raise ValueError("brief authority reference does not match the Task assignment")
    if record["expected_checks"] != projection["expected_checks"]:
        raise ValueError("brief expected checks do not match the Task assignment")
    return deepcopy(record)
