"""Select the contract test modules a Python-only change can affect.

The closure follows static imports, script paths and `-m` module names
between `scripts/`, `tests/` and the script entry points outside them,
including Python imported inside shell heredocs. It over-approximates: an
ambiguous bare name links to every same-named module. A test or support
module that enumerates a directory reads files no import names: it runs for
every bounded change unless it declares the repository trees it reads in a
module-level `SOURCE_TREES` tuple (a `# SOURCE_TREES:` line in a shell
script) naming the trees whose file contents its scans read, and then runs for
a change under one of them. An empty declaration reads the contents of no
`scripts/` or `tests/` file; listing their names alone is not a read, since
only modifications of existing files are bounded.
A change the closure cannot bound returns None, and the caller keeps the full
regression.
"""

from __future__ import annotations

import ast
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

TEST_ROOT = "tests/template_contract"
CHANGE_ROOTS = ("scripts", "tests")
# Entry points outside the change roots that run repository scripts. They
# are traversal nodes only: changing one keeps the full regression.
ENTRY_ROOTS = (".github/checks", ".claude/hooks", ".agents/skills")
# Changing the selector, its runner, the Git reads of the diff it bounds or
# the shared test entry can change which tests run or how, so these and every
# module `scripts/lib/test_impact.py` imports keep the full regression.
SELECTOR_ENTRIES = (
    "scripts/lib/test_impact.py",
    "scripts/validation/affected_tests.py",
    "scripts/validation/validation_impact.py",
    "scripts/validation/profiles.py",
    "scripts/validation/cli.py",
)
FULL_REGRESSION_PATHS = frozenset(
    {*SELECTOR_ENTRIES, "scripts/validation/index_snapshot.py", "scripts/ws.sh"}
)
_FILE_REFERENCE = re.compile(r"[\w./-]+\.(?:py|sh)\b")
_DOTTED_MODULE = re.compile(r"\b(?:scripts|tests)(?:\.\w+)+")
_SHELL_DECLARATION = re.compile(r"^# SOURCE_TREES:([^\n]*)$", re.MULTILINE)
_SHELL_IMPORT = re.compile(r"^\s*(?:from|import)\s+([\w.]+)", re.MULTILINE)
# A module that enumerates or copies a directory reads files no import names.
_DIRECTORY_SCAN = re.compile(
    r"\.(?:r?glob|iterdir)\(|(?<!\bast)\.walk\(|\bos\.(?:listdir|scandir)\("
    r"|\bcopytree\(|['\"](?:ls-files|clone)['\"]"
)


def _sources(root: Path) -> list[Path]:
    files: list[Path] = []
    for name in (*CHANGE_ROOTS, *ENTRY_ROOTS):
        base = root / name
        if base.is_dir():
            files.extend(
                path
                for path in base.rglob("*")
                if "__pycache__" not in path.parts
                and path.is_file()
                and (path.suffix in {".py", ".sh"} or _is_script(path))
            )
    return files


def _is_script(path: Path) -> bool:
    """An extension-less executable, such as a Git hook, is a shell node."""
    if path.suffix:
        return False
    try:
        with path.open("rb") as handle:
            return handle.read(2) == b"#!"
    except OSError:
        return False


def _module_candidates(name: str) -> tuple[str, ...]:
    """Return file paths for a dotted name and each of its prefixes."""
    parts = name.split(".")
    return tuple(
        candidate
        for end in range(len(parts), 0, -1)
        for candidate in (
            "/".join(parts[:end]) + ".py",
            "/".join(parts[:end]) + "/__init__.py",
        )
    )


def source_trees(tree: ast.Module) -> tuple[str, ...] | None:
    """Return a module's declared `SOURCE_TREES`, or None when undeclared."""
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and [getattr(target, "id", None) for target in node.targets]
            == ["SOURCE_TREES"]
            and isinstance(node.value, ast.Tuple)
            and all(
                isinstance(item, ast.Constant)
                and isinstance(item.value, str)
                and item.value
                and not item.value.startswith(("/", "."))
                for item in node.value.elts
            )
        ):
            return tuple(item.value.rstrip("/") for item in node.value.elts)
    return None


def _shell_source_trees(text: str) -> tuple[str, ...] | None:
    """Return a shell script's `# SOURCE_TREES:` declaration, or None."""
    match = _SHELL_DECLARATION.search(text)
    if match is None:
        return None
    trees = tuple(value.rstrip("/") for value in match.group(1).split())
    if any(not tree or tree.startswith(("/", ".")) for tree in trees):
        return None
    return trees


def _python_references(
    path: Path, tree: ast.Module
) -> tuple[set[str], set[str], set[str]]:
    """Return imported modules, string-named modules and string-named files."""
    imports: set[str] = set()
    named: set[str] = set()
    files: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imports.add(node.module)
            imports.update(f"{node.module}.{alias.name}" for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level:
            package = path.parent
            for _ in range(node.level - 1):
                package = package.parent
            prefix = (node.module + ".") if node.module else ""
            for alias in node.names:
                imports.add(f"@{package}/{prefix}{alias.name}")
            if node.module:
                imports.add(f"@{package}/{node.module}")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            # Paths, `-m` names and `-c` or heredoc programs inside strings.
            files.update(_FILE_REFERENCE.findall(node.value))
            named.update(_DOTTED_MODULE.findall(node.value))
            if "\n" in node.value or "import " in node.value:
                named.update(_SHELL_IMPORT.findall(node.value))
    return imports, named, files


@dataclass(frozen=True)
class SourceGraph:
    """Import edges, all reference edges and directory scanners by path."""

    imports: dict[str, set[str]]
    references: dict[str, set[str]]
    # A scanner maps to its declared trees, or None when it declares none.
    scanners: dict[str, tuple[str, ...] | None]


def dependency_graph(root: Path) -> SourceGraph:
    """Map each source to the files it imports or invokes; list scanners."""
    files = _sources(root)
    relative = {path: path.relative_to(root).as_posix() for path in files}
    known = set(relative.values())
    by_basename: dict[str, set[str]] = defaultdict(set)
    by_stem: dict[str, set[str]] = defaultdict(set)
    for name in known:
        by_basename[name.rsplit("/", 1)[-1]].add(name)
        if name.endswith(".py"):
            by_stem[name.rsplit("/", 1)[-1][:-3]].add(name)

    def resolve_file(value: str) -> set[str]:
        value = value.lstrip("./")
        if value in known:
            return {value}
        return set(by_basename.get(value.rsplit("/", 1)[-1], ()))

    def resolve_module(module: str) -> set[str]:
        if module.startswith("@"):
            package, dotted = module[1:].rsplit("/", 1)
            targets = (
                (Path(package) / candidate).resolve()
                for candidate in _module_candidates(dotted)
            )
            return {
                target.relative_to(root).as_posix()
                for target in targets
                if target.is_relative_to(root)
            }
        resolved = {c for c in _module_candidates(module) if c in known}
        if resolved:
            return resolved
        # A bare name loaded through a `sys.path` entry.
        resolved = set(by_stem.get(module.split(".")[0], ()))
        if "." in module:
            resolved |= set(by_stem.get(module.rsplit(".", 1)[-1], ()))
        return resolved

    # Extension-less scripts have no suffix to match; a source names one by
    # its repository path.
    bare_scripts = tuple(name for name in known if "." not in name.rsplit("/", 1)[-1])
    imports: dict[str, set[str]] = {}
    references: dict[str, set[str]] = {}
    scanners: dict[str, tuple[str, ...] | None] = {}
    for path, name in relative.items():
        text = path.read_text(encoding="utf-8", errors="replace")
        imported: set[str] = set()
        edges: set[str] = set()
        tree = None
        if not name.endswith(".py"):
            for match in _FILE_REFERENCE.findall(text):
                edges |= resolve_file(match)
            for match in (*_DOTTED_MODULE.findall(text), *_SHELL_IMPORT.findall(text)):
                edges |= resolve_module(match)
        else:
            try:
                tree = ast.parse(text, filename=str(path))
            except SyntaxError:
                tree = None
            if tree is not None:
                modules, named, referenced = _python_references(path, tree)
                for module in modules:
                    imported |= resolve_module(module)
                for module in named:
                    edges |= resolve_module(module)
                for reference in referenced:
                    edges |= resolve_file(reference)
        # Shell globbing and `find` cannot be told apart reliably, so every
        # shell script is a scanner unless it declares its trees. A module
        # that reads files named by data, such as the Registry, has no scan
        # to detect and opts in by declaring its trees.
        declared = (
            source_trees(tree)
            if tree is not None
            else _shell_source_trees(text)
            if not name.endswith(".py")
            else None
        )
        if (
            not name.endswith(".py")
            or declared is not None
            or _DIRECTORY_SCAN.search(text)
        ):
            scanners[name] = declared
        edges |= {script for script in bare_scripts if script in text}
        imported.discard(name)
        imports[name] = imported & known
        references[name] = (edges | imported) & known - {name}
    return SourceGraph(imports, references, scanners)


def _closure(starts: set[str], edges: dict[str, set[str]]) -> set[str]:
    reached = set(starts)
    frontier = list(starts)
    while frontier:
        for following in edges.get(frontier.pop(), ()):
            if following not in reached:
                reached.add(following)
                frontier.append(following)
    return reached


def _is_test(name: str) -> bool:
    return (
        name.startswith(f"{TEST_ROOT}/")
        and name.rsplit("/", 1)[-1].startswith("test_")
        and name.endswith(".py")
    )


def _covers(trees: tuple[str, ...] | None, path: str) -> bool:
    return trees is None or any(
        path == tree or path.startswith(f"{tree}/") for tree in trees
    )


def affected_test_modules(
    paths: tuple[str, ...] | set[str], file_set_changes: set[str], root: Path
) -> tuple[str, ...] | None:
    """Return dotted test modules for the changed Python paths, or None.

    Only a modification of existing files is bounded: a scanner's declared
    trees name the trees whose contents it reads, and an added or removed path
    (`file_set_changes`) would change any repository listing.

    None means the change cannot be bounded: an empty, added, deleted, non-Python,
    package `__init__.py` or selector path, a path outside `scripts/` and
    `tests/`, a module the selector imports, or a change that reaches no test.
    """
    changed = set(paths)
    if not changed:
        return None
    for path in changed:
        if (
            path in file_set_changes
            or path in FULL_REGRESSION_PATHS
            or not path.endswith((".py", ".sh"))
            or path.endswith("/__init__.py")
            or not path.startswith(tuple(f"{name}/" for name in CHANGE_ROOTS))
        ):
            return None
    root = root.resolve()
    graph = dependency_graph(root)
    if any(path not in graph.references for path in changed):
        return None
    # The narrowing is decided here, so a change this module imports keeps the
    # full regression. The modules that classify documents for the plan keep
    # the classification the full route used, and their own tests import
    # them, so the closure below selects those tests.
    if changed & _closure({"scripts/lib/test_impact.py"}, graph.imports):
        return None
    importers: dict[str, set[str]] = defaultdict(set)
    for source, targets in graph.references.items():
        for target in targets:
            importers[target].add(source)
    direct = _closure(changed, importers)
    if not any(_is_test(name) for name in direct):
        return None
    readers = {
        scanner
        for scanner, trees in graph.scanners.items()
        if any(_covers(trees, path) for path in changed)
    }
    reached = direct | _closure(readers, importers)
    tests = sorted(name for name in reached if _is_test(name))
    return tuple(name[:-3].replace("/", ".") for name in tests)
