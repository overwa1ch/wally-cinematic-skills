#!/usr/bin/env python3
"""Check or refresh the standalone copies of the video prompt method."""

from __future__ import annotations

import argparse
from pathlib import Path
import re


VIDEO = "wally-cinematic-video-prompt"
HELPER = "wally-cinematic-helper"
ALIASES = ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer")
ASSET = "wally-cinematic-asset-designer"
REFERENCES = (
    "acting-method.md", "camera-craft.md", "camera-troubleshooting.md",
    "contract.md", "granularity.md", "interaction-examples.md", "optics-anamorphic.md",
    "performance-fields.md", "prompt-writing-rules.md", "review.md", "spoken-line.md",
)


def split_entry(path: Path) -> tuple[str, str]:
    """Each entry has its own frontmatter and version, and shares the method below it."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n.*?\n---\n\n# [^\n]+\n\nVersion: `[^`\n]+`\n\n", text, re.DOTALL)
    if not match:
        raise ValueError(f"Missing skill header or version in {path}")
    return match.group(), text[match.end():]


def expected_files(root: Path) -> dict[Path, bytes]:
    source = root / VIDEO
    header, method = split_entry(source / "SKILL.md")
    heading = header.split("\n---\n\n", 1)[1].split("\n", 1)[0]
    guide = heading + "\n\n" + method.replace("](references/", "](")
    files = {root / HELPER / "references/video-prompt.md": guide.encode()}
    for name in ALIASES:
        path = root / name / "SKILL.md"
        alias_header, _ = split_entry(path)
        files[path] = (alias_header + method).encode()
    for filename in REFERENCES:
        contents = (source / "references" / filename).read_bytes()
        for name in (*ALIASES, HELPER):
            files[root / name / "references" / filename] = contents
    rules = Path("references/prompt-writing-rules.md")
    files[root / ASSET / rules] = (source / rules).read_bytes()
    return files


def check_copies(root: Path, *, write: bool = False) -> list[str]:
    problems = []
    for path, contents in expected_files(root).items():
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Unexpected symlink in {path}")
        if path.is_file() and path.read_bytes() == contents:
            continue
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(contents)
        else:
            problems.append(f"Missing or outdated copy: {path.relative_to(root)}")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh derived files in this repository")
    args = parser.parse_args()
    errors = check_copies(Path(__file__).resolve().parents[1], write=args.write)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Video prompt copies are synchronized.")
