#!/usr/bin/env python3
"""Deterministic structural contract checks for the tina-cms runtime payload.

Encodes the shared inspect-first routing contract as structural checks only
(not behavioral proof):
- skills/tina-cms/SKILL.md owns canonical `## Shared inspect-first method`.
- Routed domain refs carry exact shared-method link near top + explicit
  `topic-specific delta` marker, and must not redefine canonical heading.
- source-registry.md and version-registry.md are registries excluded from routed
  delta requirement.
- SKILL includes selected stable boundary markers.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

ANCHOR = "#shared-inspect-first-method"
SHARED_METHOD_LINK = f"[shared inspect-first method](../SKILL.md{ANCHOR})"
SHARED_METHOD_HEADING = "## Shared inspect-first method"
DELTA_MARKER = "topic-specific delta"
LINK_PLACEMENT_LIMIT = 8
EXCLUDED_REFERENCES = {"source-registry.md", "version-registry.md"}
BOUNDARY_MARKERS = (
    "references/source-registry.md",
    "references/version-registry.md",
    "never hand-edit generated output",
    "never recommend `@latest` as a repair default",
    "diff or backup plan for any generated or content-mutating action",
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def runtime_root(root: Path) -> Path:
    return root / "skills" / "tina-cms"


def routed_references(root: Path) -> list[Path]:
    refs = runtime_root(root) / "references"
    return sorted(
        p
        for p in refs.glob("*.md")
        if p.is_file() and p.name not in EXCLUDED_REFERENCES
    )


def check_contract(root: Path) -> list[str]:
    errors: list[str] = []
    skill = runtime_root(root) / "SKILL.md"
    if not skill.exists():
        return [f"missing {skill.relative_to(root)}"]
    skill_text = skill.read_text(encoding="utf-8")
    if SHARED_METHOD_HEADING not in skill_text:
        errors.append(f"{skill.relative_to(root)} must define {SHARED_METHOD_HEADING!r}")
    for marker in BOUNDARY_MARKERS:
        if marker.lower() not in skill_text.lower():
            errors.append(f"{skill.relative_to(root)} missing boundary marker {marker!r}")

    routed = routed_references(root)
    if not routed:
        errors.append("no routed references discovered")
        return errors

    for path in routed:
        rel = path.relative_to(root)
        text = path.read_text(encoding="utf-8")
        if SHARED_METHOD_LINK not in text:
            errors.append(f"{rel} must link to {SHARED_METHOD_LINK}")
            continue
        lines = text.splitlines()
        link_lines = [i for i, line in enumerate(lines, start=1) if SHARED_METHOD_LINK in line]
        if not link_lines or link_lines[0] > LINK_PLACEMENT_LIMIT:
            errors.append(
                f"{rel} must place {SHARED_METHOD_LINK} within first {LINK_PLACEMENT_LIMIT} lines"
            )
        if DELTA_MARKER not in text.lower():
            errors.append(f"{rel} must include explicit delta marker containing {DELTA_MARKER!r}")
        if SHARED_METHOD_HEADING in text:
            errors.append(
                f"{rel} must not redefine canonical heading {SHARED_METHOD_HEADING!r}; keep it as routed delta"
            )

    for name in EXCLUDED_REFERENCES:
        p = runtime_root(root) / "references" / name
        if p.exists() and SHARED_METHOD_LINK in p.read_text(encoding="utf-8"):
            errors.append(f"{p.relative_to(root)} is a registry and must not include routed delta link")
    return errors


def write_fixture(root: Path, *, include_link=True, link_at_top=True, include_delta=True, include_duplicate_heading=False, include_boundary=True) -> None:
    rt = runtime_root(root)
    refs = rt / "references"
    refs.mkdir(parents=True)
    boundary = "\n".join(BOUNDARY_MARKERS) if include_boundary else "boundary missing"
    (rt / "SKILL.md").write_text(
        f"---\nname: tina-cms\ndescription: test\n---\n\n# TinaCMS\n\n{SHARED_METHOD_HEADING}\n\n{boundary}\n",
        encoding="utf-8",
    )
    marker_text = "this file is the topic-specific delta" if include_delta else "this file adds domain detail"
    link_line = f"Apply the {SHARED_METHOD_LINK} before using this file; {marker_text}.\n\n"
    top = link_line if include_link and link_at_top else ""
    bottom = "" if (not include_link or link_at_top) else link_line
    dup = f"{SHARED_METHOD_HEADING}\n\n" if include_duplicate_heading else ""
    (refs / "project-inspection.md").write_text(
        top
        + "# Project inspection\n\n"
        + dup
        + ("intro\n\n" * 8 if not link_at_top else "")
        + bottom
        + "Body.\n",
        encoding="utf-8",
    )
    (refs / "source-registry.md").write_text("# Source registry\n", encoding="utf-8")
    (refs / "version-registry.md").write_text("# Version registry\n", encoding="utf-8")


def run_self_test() -> list[str]:
    errors: list[str] = []
    cases = [
        (dict(include_link=False), "must link to"),
        (dict(include_boundary=False), "missing boundary marker"),
        (dict(link_at_top=False), "within first"),
        (dict(include_delta=False), "delta marker"),
        (dict(include_duplicate_heading=True), "must not redefine canonical heading"),
    ]
    for kwargs, needle in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root, **kwargs)
            got = check_contract(root)
            if not any(needle in e for e in got):
                errors.append(f"self-test expected failure containing {needle!r}, got {got!r}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        got = check_contract(root)
        if got:
            errors.append(f"self-test expected valid fixture to pass, got {got!r}")
        (runtime_root(root) / "references" / "source-registry.md").write_text(
            f"# Source registry\n\n{SHARED_METHOD_LINK}\n", encoding="utf-8"
        )
        got = check_contract(root)
        if not any("registry and must not include routed delta link" in e for e in got):
            errors.append("self-test expected registry exclusion failure")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        errs = run_self_test()
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        print("runtime contract self-test passed")
        return 0
    root = args.root.resolve() if args.root else repo_root()
    errs = check_contract(root)
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("runtime contract check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
