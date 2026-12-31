"""Check the planning files and the relative links of this repository.

The script uses the standard library only, so it runs in a fresh clone. It exits
with status 1 and lists every problem when the planning is inconsistent.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FEATURE_STATUS = {
    "idea",
    "planned",
    "ready",
    "in_progress",
    "blocked",
    "review",
    "done",
    "cancelled",
}
PRIORITIES = {"p0", "p1", "p2", "p3"}
PREFIXES = {"RK", "LX", "CL", "DT", "MF", "SY"}
FIELDS = ("id", "title", "status", "priority", "depends_on", "created_at", "updated_at")
ID_PATTERN = re.compile(r"([A-Z]{2})-\d{2}(-\d{2})?")
LINK_PATTERN = re.compile(r"\]\(([^)\s]+)\)")
SKIPPED = {".git", ".tmp", ".venv"}


def parse_frontmatter(path: Path) -> dict[str, object]:
    """Read the flat `key: value` block at the top of a planning file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("missing frontmatter")
    meta: dict[str, object] = {}
    for line in lines[1 : lines.index("---", 1)]:
        key, separator, raw = line.partition(":")
        if not separator:
            raise ValueError(f"unreadable frontmatter line {line!r}")
        raw = raw.strip()
        if raw.startswith("["):
            meta[key] = [item.strip() for item in raw.strip("[]").split(",") if item.strip()]
        else:
            meta[key] = json.loads(raw) if raw.startswith('"') else raw
    return meta


def dependencies(meta: dict[str, object]) -> list[str]:
    """Return the dependencies of an item, also when the brackets are missing."""
    value = meta["depends_on"]
    return [str(item) for item in value] if isinstance(value, list) else [str(value)]


def load(folder: Path, errors: list[str]) -> dict[str, dict[str, object]]:
    """Load all planning files of a folder and check their own fields."""
    items: dict[str, dict[str, object]] = {}
    for path in sorted(folder.glob("*.md")):
        try:
            meta = parse_frontmatter(path)
        except ValueError as error:
            errors.append(f"{path.name}: {error}")
            continue
        missing = [field for field in FIELDS if field not in meta]
        if missing:
            errors.append(f"{path.name}: missing fields {', '.join(missing)}")
            continue
        identifier = str(meta["id"])
        if not ID_PATTERN.fullmatch(identifier) or not path.name.startswith(f"{identifier}-"):
            errors.append(f"{path.name}: id {identifier} does not match the file name")
        if identifier in items:
            errors.append(f"{path.name}: duplicate id {identifier}")
        if meta["status"] not in FEATURE_STATUS:
            errors.append(f"{identifier}: unknown status {meta['status']}")
        if meta["priority"] not in PRIORITIES:
            errors.append(f"{identifier}: unknown priority {meta['priority']}")
        items[identifier] = meta
    return items


def find_cycles(items: dict[str, dict[str, object]]) -> list[str]:
    """Return one message per dependency cycle among local items."""
    state: dict[str, int] = {}
    messages: list[str] = []

    def visit(node: str) -> None:
        state[node] = 1
        for target in dependencies(items[node]):
            if target not in items:
                continue
            if state.get(target) == 1:
                messages.append(f"dependency cycle through {node} and {target}")
            elif target not in state:
                visit(target)
        state[node] = 2

    for identifier in items:
        if identifier not in state:
            visit(identifier)
    return messages


def check_planning(root: Path) -> list[str]:
    """Check epics, features and the backlog against each other."""
    errors: list[str] = []
    planning = root / "docs" / "planning"
    epics = load(planning / "epics", errors)
    features = load(planning / "features", errors)
    known = epics.keys() | features.keys()
    if not epics or not features:
        errors.append("no epics or no features found")
    own_prefixes = {identifier[:2] for identifier in known}
    if len(own_prefixes) > 1:
        errors.append(f"several prefixes in one repository: {sorted(own_prefixes)}")

    for identifier, meta in {**epics, **features}.items():
        for target in dependencies(meta):
            match = ID_PATTERN.fullmatch(target)
            if not match or match[1] not in PREFIXES:
                errors.append(f"{identifier}: unknown dependency {target}")
            elif match[1] in own_prefixes and target not in known:
                errors.append(f"{identifier}: dependency {target} does not exist")

    for identifier, meta in features.items():
        if meta.get("epic") not in epics or not identifier.startswith(f"{meta.get('epic')}-"):
            errors.append(f"{identifier}: epic {meta.get('epic')} does not fit")
        if meta["status"] in {"ready", "in_progress", "review", "done"}:
            for target in dependencies(meta):
                if target in features and features[target]["status"] != "done":
                    errors.append(f"{identifier}: {meta['status']} although {target} is not done")
    errors += find_cycles(epics) + find_cycles(features)
    return errors + check_backlog(planning / "backlog.md", features)


def check_backlog(path: Path, features: dict[str, dict[str, object]]) -> list[str]:
    """Check that the backlog lists every feature once with its current fields."""
    errors: list[str] = []
    backlog = path.read_text(encoding="utf-8")
    rows = re.findall(
        r"^\| \[([A-Z]{2}-\d{2}-\d{2})\]\(([^)]+)\) \| (.+?) \| (\w+) \| (\w+) \| (.+?) \|$",
        backlog,
        re.M,
    )
    listed = [row[0] for row in rows]
    for identifier in sorted(set(listed) ^ features.keys()):
        errors.append(f"{identifier}: backlog and feature files differ")
    if len(listed) != len(set(listed)):
        errors.append("backlog lists a feature twice")
    for identifier, _, title, status, priority, depends in rows:
        if identifier not in features:
            continue
        meta = features[identifier]
        expected = (
            meta["title"],
            meta["status"],
            meta["priority"],
            ", ".join(dependencies(meta)) or "none",
        )
        if (title, status, priority, depends) != expected:
            errors.append(f"{identifier}: backlog row differs from the feature file")
    return errors


def check_links(root: Path) -> list[str]:
    """Check that relative Markdown links point to existing files."""
    errors: list[str] = []
    for path in sorted(root.rglob("*.md")):
        if SKIPPED & set(path.relative_to(root).parts):
            continue
        for target in LINK_PATTERN.findall(path.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:|#", target):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{path.relative_to(root).as_posix()}: broken link {target}")
    return errors


def main() -> int:
    """Run all checks for the repository that contains this script."""
    root = Path(__file__).resolve().parent.parent
    errors = check_planning(root) + check_links(root)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(errors)} problems found")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
