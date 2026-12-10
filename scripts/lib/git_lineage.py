"""Read Git history across a one-time owner-ID renumbering.

A numbering generation in the Stage 99 Registry maps each renumbered owner
from its former ID and path to its current ID and path. Revisions before the
conversion hold only the former paths, so a history read of a current path
falls back to the former one and returns the text as the conversion would
have written it: identity frontmatter and Markdown link targets use the
current IDs and paths, while body prose and evidence keep their original
words. Without a declared generation every call is a plain ``subprocess.run``.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

REGISTRY_PATH = "docs/99.templates/registry.json"
PACKAGE_ROOT = "docs/03.specs/"
# Package sections that are execution or approval records: never rewritten.
FROZEN_SECTIONS = frozenset(
    {
        "Evidence",
        "Criterion Acceptance",
        "Lifecycle Authorizations",
        "Verification Evidence",
        "Acceptance Evidence",
        # Generation-8 Task records (SPEC-0092); Lifecycle Authorizations is
        # an H4 there, so H4 headings are read too.
        "Acceptance Decision",
        "Handoff",
    }
)


def unborn_head(root: Path) -> bool:
    """Distinguish an absent branch from a corrupt or unreadable Git ref."""
    environment = {
        **{
            key: value
            for key, value in os.environ.items()
            if not key.startswith("GIT_")
        },
        "GIT_NO_REPLACE_OBJECTS": "1",
    }
    try:
        reference = subprocess.run(
            ("git", "symbolic-ref", "--quiet", "HEAD"),
            cwd=root,
            capture_output=True,
            timeout=10,
            check=False,
            env=environment,
        )
        if reference.returncode != 0 or not reference.stdout.startswith(b"refs/heads/"):
            return False
        result = subprocess.run(
            (
                "git",
                "show-ref",
                "--verify",
                "--quiet",
                "--",
                os.fsdecode(reference.stdout.strip()),
            ),
            cwd=root,
            capture_output=True,
            timeout=10,
            check=False,
            env=environment,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 1


@dataclass(frozen=True)
class Migration:
    old_id: str
    new_id: str
    old_path: str
    new_path: str


@dataclass(frozen=True)
class Generation:
    generation: int
    prefixes: tuple[str, ...]
    base_revision: str
    migrations: tuple[Migration, ...]

    def former_path(self, path: str) -> str | None:
        for item in self.migrations:
            if path == item.new_path or path.startswith(item.new_path + "/"):
                return item.old_path + path[len(item.new_path) :]
        return None

    def current_path(self, path: str) -> str:
        for item in self.migrations:
            if path == item.old_path or path.startswith(item.old_path + "/"):
                return item.new_path + path[len(item.old_path) :]
        return path

    def current_id(self, identifier: str) -> str:
        """Map a former owner ID, or an ID composed from one, to its current form."""

        match = re.fullmatch(r"([A-Z]+-[0-9]{4})(.*)", identifier, re.S)
        if match is None:
            return identifier
        for item in self.migrations:
            if item.old_id == match.group(1):
                return item.new_id + match.group(2)
        return identifier

    def _id_pattern(self) -> re.Pattern[str]:
        names = sorted((item.old_id for item in self.migrations), key=len, reverse=True)
        return re.compile(r"\b(" + "|".join(map(re.escape, names)) + r")(?![0-9])")

    def _name_pattern(self) -> tuple[re.Pattern[str], dict[str, str]]:
        names: dict[str, str] = {}
        for item in self.migrations:
            old = item.old_path.rsplit("/", 1)[-1].removesuffix(".md")
            new = item.new_path.rsplit("/", 1)[-1].removesuffix(".md")
            names[old] = new
        pattern = re.compile(
            r"(?<![0-9A-Za-z])("
            + "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
            + r")(?![A-Za-z0-9-])"
        )
        return pattern, names

    def convert_ids(self, text: str) -> str:
        mapping = {item.old_id: item.new_id for item in self.migrations}
        return self._id_pattern().sub(lambda match: mapping[match.group(1)], text)

    def convert_names(self, text: str) -> str:
        pattern, names = self._name_pattern()
        return pattern.sub(lambda match: names[match.group(1)], text)

    def convert_links(self, text: str) -> str:
        return re.sub(
            r"(\]\()([^)\s]+)(\))",
            lambda match: (
                match.group(1) + self.convert_names(match.group(2)) + match.group(3)
            ),
            text,
        )

    def convert_package_text(self, text: str) -> str:
        """Return a package document as the conversion writes it.

        Evidence, acceptance and lifecycle-authorization sections are frozen
        records and keep their bytes; everything else uses current IDs, paths
        and link targets.
        """

        lines = text.splitlines(keepends=True)
        out: list[str] = []
        frozen_level = 0
        in_frontmatter = bool(lines) and lines[0] == "---\n"
        for index, line in enumerate(lines):
            if in_frontmatter:
                if index > 0 and line == "---\n":
                    in_frontmatter = False
                out.append(self.convert_ids(line))
                continue
            heading = re.match(r"(#{2,4}) (.+?)\s*$", line)
            if heading:
                level = len(heading.group(1))
                if frozen_level and level <= frozen_level:
                    frozen_level = 0
                if heading.group(2) in FROZEN_SECTIONS:
                    frozen_level = level
            out.append(
                line if frozen_level else self.convert_current_text("x.md", line)
            )
        return "".join(out)

    def convert_current_text(self, path: str, text: str) -> str:
        """Return a non-package tracked file as the conversion writes it."""

        converted = self.convert_names(self.convert_ids(text))
        return self.convert_links(converted) if path.endswith(".md") else converted


_CACHE: dict[tuple[str, float], tuple[Generation, ...]] = {}
_DISABLED: ContextVar[bool] = ContextVar("git_lineage_disabled", default=False)


@contextmanager
def disabled():
    """Read history as it was written, with former paths and IDs."""

    token = _DISABLED.set(True)
    try:
        yield
    finally:
        _DISABLED.reset(token)


def generations(root: Path) -> tuple[Generation, ...]:
    """Read the declared numbering generations from the working-tree Registry."""

    if _DISABLED.get():
        return ()
    path = Path(root) / REGISTRY_PATH
    try:
        key = (str(path.resolve()), path.stat().st_mtime)
    except OSError:
        return ()
    if key in _CACHE:
        return _CACHE[key]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        raw = data["identity_controls"].get("numbering_generations", [])
        parsed = tuple(
            Generation(
                int(entry["generation"]),
                tuple(entry["prefixes"]),
                str(entry["base_revision"]),
                tuple(Migration(**item) for item in entry["migrations"]),
            )
            for entry in raw
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        parsed = ()
    _CACHE[key] = parsed
    return parsed


def renumbered_prefixes(root: Path) -> set[str]:
    return {
        prefix for generation in generations(root) for prefix in generation.prefixes
    }


def current_id(root: Path, identifier: str, revision: str | None = None) -> str:
    """Map an ID through the generations; with `revision`, only those it precedes."""

    active = (
        _applicable(root, revision)
        if revision is not None
        else sorted(generations(root), key=lambda item: item.generation)
    )
    for generation in active:
        identifier = generation.current_id(identifier)
    return identifier


def written_id(root: Path, identifier: str, paths: tuple[str, ...]) -> str:
    """Map an ID kept in a frozen record from the revision that first wrote it.

    The same former number can name different owners in different
    generations, so the ID is read as of the earliest commit that added it to
    one of `paths` (a record's current and former locations).
    """

    with disabled():
        out = subprocess.run(
            ["git", "log", "--reverse", "--format=%H", "-S", identifier, "--", *paths],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.split()
    # An ID not yet committed was written against the current numbering.
    return current_id(root, identifier, out[0] if out else "HEAD")


def current_path(root: Path, path: str) -> str:
    for generation in generations(root):
        path = generation.current_path(path)
    return path


def _root_of(cmd: list[str], kwargs: dict[str, Any]) -> Path | None:
    if "-C" in cmd[1:-1]:
        return Path(cmd[cmd.index("-C") + 1])
    cwd = kwargs.get("cwd")
    return Path(cwd) if cwd is not None else None


def _quiet(root: Path, *args: str) -> bool:
    return (
        subprocess.run(
            ["git", *args], cwd=root, capture_output=True, check=False
        ).returncode
        == 0
    )


_BEFORE: dict[tuple[str, str, str], bool] = {}


def _before_conversion(root: Path, generation: Generation, revision: str) -> bool:
    """Report whether a revision is the conversion base or one of its ancestors."""

    key = (str(root), generation.base_revision, revision)
    if key not in _BEFORE:
        _BEFORE[key] = _quiet(
            root, "merge-base", "--is-ancestor", revision, generation.base_revision
        )
    return _BEFORE[key]


def _converted(
    result: subprocess.CompletedProcess[Any], convert
) -> subprocess.CompletedProcess[Any]:
    output = result.stdout
    if isinstance(output, bytes):
        try:
            output = convert(output.decode("utf-8")).encode("utf-8")
        except UnicodeError:
            return result
    elif isinstance(output, str):
        output = convert(output)
    else:
        return result
    return subprocess.CompletedProcess(
        result.args, result.returncode, output, result.stderr
    )


def _converted_file(generation: Generation, path: str):
    """Return the conversion's text transform for one file, or None if untouched."""

    if (
        path == REGISTRY_PATH
        or path.startswith("graphify-out/")
        or (path.startswith("docs/98.archive/") and path != "docs/98.archive/README.md")
    ):
        return None
    if path.startswith(PACKAGE_ROOT) and path != PACKAGE_ROOT + "README.md":
        return generation.convert_package_text
    return lambda text: generation.convert_current_text(path, text)


_LISTING = {"ls-tree", "log", "diff", "diff-tree", "ls-files", "whatchanged", "show"}


def revision_spec(root: Path, value: str) -> str:
    """Map one ``<revision>:<path>`` name to the path that revision holds."""

    revision, _, path = value.partition(":")
    former = _former_at(root, revision, path)
    if former != path and not _quiet(root, "cat-file", "-e", value):
        return f"{revision}:{former}"
    return value


def _applicable(root: Path, revision: str) -> tuple[Generation, ...]:
    """The generations a revision precedes, oldest first."""

    return tuple(
        generation
        for generation in sorted(generations(root), key=lambda item: item.generation)
        if _before_conversion(root, generation, revision)
    )


def _former_at(root: Path, revision: str, path: str) -> str:
    """Map a current path back through every later generation, newest first."""

    for generation in reversed(_applicable(root, revision)):
        former = generation.former_path(path)
        if former is not None:
            path = former
    return path


def run(cmd: list[str], *args: Any, **kwargs: Any) -> subprocess.CompletedProcess[Any]:
    """Drop-in ``subprocess.run`` for Git that reads history as renumbered.

    Before the conversion, a renumbered path is read at its former location
    and every converted file is returned as the conversion writes it. Path
    listings name current paths and pathspecs also match former paths.
    """

    if (
        cmd
        and cmd[0] == "git"
        and (kwargs.get("text") or kwargs.get("universal_newlines"))
    ):
        kwargs.setdefault("encoding", "utf-8")
    root = _root_of(list(cmd), kwargs) if cmd and cmd[0] == "git" else None
    if root is not None and not _DISABLED.get():
        cmd = _with_folder_formers(root, list(cmd))
    active = generations(root) if root is not None else ()
    if not active:
        return subprocess.run(cmd, *args, **kwargs)
    cmd = list(cmd)
    transforms = []
    blob_read = False
    for index, value in enumerate(cmd[1:], 1):
        if ":" not in value or value.startswith("-") or "--" in cmd[1:index]:
            continue
        revision, _, path = value.partition(":")
        if not revision or not path or path.startswith("/"):
            continue
        # File content is never a listing; only pre-conversion reads convert.
        blob_read = True
        applicable = _applicable(root, revision)
        if not applicable:
            continue
        former = _former_at(root, revision, path)
        if former != path and not _quiet(root, "cat-file", "-e", value):
            cmd[index] = f"{revision}:{former}"
        # Each later conversion applies in order, as each one wrote the file;
        # a former path named directly still reads as the conversions wrote it.
        current = path
        for generation in applicable:
            current = generation.current_path(current)
        for generation in applicable:
            transform = _converted_file(generation, current)
            if transform is not None:
                transforms.append(transform)
    names_former = False
    if "--" in cmd:
        split = cmd.index("--")
        names_former = any(
            generation.current_path(path) != path
            for path in cmd[split + 1 :]
            for generation in active
        )
        extra = []
        ordered = sorted(active, key=lambda item: item.generation, reverse=True)
        for path in cmd[split + 1 :]:
            # Chain newest-first, so a path renumbered twice names every former.
            for generation in ordered:
                former = generation.former_path(path)
                if former is not None:
                    extra.append(former)
                    path = former
        cmd.extend(item for item in extra if item not in cmd[split + 1 :])
    result = subprocess.run(cmd, *args, **kwargs)
    if transforms:
        for transform in transforms:
            result = _converted(result, transform)
        return result
    subcommand = next((part for part in cmd[1:] if not part.startswith("-")), None)
    if subcommand in _LISTING and not names_former and not blob_read:
        for generation in active:
            result = _converted(
                result,
                lambda text, generation=generation: _rename_paths(generation, text),
            )
    return result


def _with_folder_formers(root: Path, cmd: list[str]) -> list[str]:
    """Read a document that only changed folder at its former path.

    A RUN, AD or DATA owner, a policy or a form that the Q07 cutover moved
    without renumbering (Stage 03 records excepted) has no generation migration: a revision before the
    move holds it at a former path from `policy_paths.former_paths`. A blob
    read falls back there only when the current path is absent at that
    revision, and a pathspec also names the former paths.
    """

    try:
        from .policy_paths import former_paths
    except ImportError:
        from policy_paths import former_paths
    split = cmd.index("--") if "--" in cmd else len(cmd)
    for index, value in enumerate(cmd[1:split], 1):
        if ":" not in value or value.startswith("-"):
            continue
        revision, _, path = value.partition(":")
        if not revision or not path or path.startswith("/"):
            continue
        # Stage 03 records keep their own `tasks/` handling in the Task readers.
        formers = [] if path.startswith(PACKAGE_ROOT) else former_paths(path)
        if not formers or _quiet(root, "cat-file", "-e", value):
            continue
        for former in formers:
            # A revision before an earlier generation holds the former path
            # under that generation's own former name; the generation step of
            # `run` maps it there afterwards.
            if _quiet(root, "cat-file", "-e", f"{revision}:{former}") or _quiet(
                root,
                "cat-file",
                "-e",
                f"{revision}:{_former_at(root, revision, former)}",
            ):
                cmd[index] = f"{revision}:{former}"
                break
    if split < len(cmd):
        named = cmd[split + 1 :]
        cmd.extend(
            former
            for path in list(named)
            if not path.startswith(PACKAGE_ROOT)
            for former in former_paths(path)
            if former not in cmd[split + 1 :]
        )
    return cmd


def _rename_paths(generation: Generation, text: str) -> str:
    for item in generation.migrations:
        text = re.sub(
            r"(?<![0-9A-Za-z./-])" + re.escape(item.old_path) + r"(?=$|[/\s\"\t\0])",
            item.new_path,
            text,
            flags=re.M,
        )
    return text


def proven_at_base(root: Path, relatives: tuple[str, ...]):
    """Return the base revision and former paths when the files are unchanged.

    A fact established before the conversion stays established after it when
    every current file still equals its converted base text; the caller then
    evaluates it at the base revision inside ``disabled()``.
    """

    for generation in generations(root):
        former = [generation.former_path(relative) for relative in relatives]
        if None in former:
            continue
        for relative in relatives:
            try:
                current = (Path(root) / relative).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                return None
            base = run(
                ["git", "show", f"{generation.base_revision}:{relative}"],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            if base.returncode or base.stdout != current:
                return None
        return generation.base_revision, tuple(former)
    return None
