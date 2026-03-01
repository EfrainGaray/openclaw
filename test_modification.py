#!/usr/bin/env python3
"""Apply or revert a safe, idempotent marker comment across tracked text files.

Usage:
  python3 test_modification.py            # apply marker
  python3 test_modification.py --revert   # revert marker
  python3 test_modification.py --dry-run  # preview only
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

MARKER_BODY = "OPENCLAW_TEST_MARKER: codex-controlled-test"

HASH_COMMENT_EXTS = {
    ".py",
    ".sh",
    ".bash",
    ".zsh",
    ".yml",
    ".yaml",
    ".toml",
    ".ini",
    ".conf",
    ".cfg",
    ".properties",
    ".rb",
    ".r",
    ".pl",
    ".nix",
    ".dockerignore",
    ".gitignore",
    ".env",
}

SLASH_COMMENT_EXTS = {
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".mts",
    ".cts",
    ".java",
    ".c",
    ".cc",
    ".cpp",
    ".cxx",
    ".h",
    ".hpp",
    ".hh",
    ".cs",
    ".go",
    ".rs",
    ".swift",
    ".kt",
    ".kts",
    ".scala",
    ".css",
    ".scss",
    ".less",
    ".proto",
}

HTML_COMMENT_EXTS = {".html", ".htm", ".xml", ".svg", ".md", ".mdx"}
SQL_COMMENT_EXTS = {".sql", ".lua"}
TEX_COMMENT_EXTS = {".tex", ".bib"}

SPECIAL_HASH_FILENAMES = {
    "dockerfile",
    "makefile",
    ".env.example",
    ".editorconfig",
    ".npmrc",
    ".shellcheckrc",
}

SPECIAL_SLASH_SUFFIXES = {".d.ts"}

CODING_RE = re.compile(r"coding[:=]\\s*[-\\w.]+")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revert", action="store_true", help="Remove marker comments")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Repository root (defaults to script directory)",
    )
    return parser.parse_args()


def list_tracked_files(repo_root: Path) -> list[Path]:
    output = subprocess.check_output(
        ["git", "-C", str(repo_root), "ls-files", "-z"],
        text=False,
    )
    rel_paths = [p for p in output.decode("utf-8").split("\0") if p]
    return [repo_root / rel for rel in rel_paths]


def is_binary(raw: bytes) -> bool:
    if b"\x00" in raw:
        return True
    if not raw:
        return False
    # High ratio of non-text control bytes usually indicates binary data.
    sample = raw[:4096]
    control_bytes = sum(1 for b in sample if b < 9 or (13 < b < 32))
    return (control_bytes / max(len(sample), 1)) > 0.30


def detect_comment_style(path: Path) -> str | None:
    name = path.name.lower()
    suffixes = path.suffixes
    suffix = suffixes[-1].lower() if suffixes else ""
    full_suffix = "".join(s.lower() for s in suffixes)

    if name in SPECIAL_HASH_FILENAMES:
        return "hash"
    if full_suffix in SPECIAL_SLASH_SUFFIXES:
        return "slash"
    if suffix in HASH_COMMENT_EXTS:
        return "hash"
    if suffix in SLASH_COMMENT_EXTS:
        return "slash"
    if suffix in HTML_COMMENT_EXTS:
        return "html"
    if suffix in SQL_COMMENT_EXTS:
        return "sql"
    if suffix in TEX_COMMENT_EXTS:
        return "tex"
    return None


def marker_for_style(style: str) -> str:
    if style == "hash":
        return f"# {MARKER_BODY}"
    if style == "slash":
        return f"// {MARKER_BODY}"
    if style == "html":
        return f"<!-- {MARKER_BODY} -->"
    if style == "sql":
        return f"-- {MARKER_BODY}"
    if style == "tex":
        return f"% {MARKER_BODY}"
    raise ValueError(f"Unsupported style: {style}")


def detect_newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def insertion_index(path: Path, lines: list[str], style: str) -> int:
    idx = 0
    if lines and lines[0].startswith("#!"):
        idx = 1

    if style == "hash" and path.suffix.lower() == ".py":
        while idx < min(len(lines), 2) and CODING_RE.search(lines[idx]):
            idx += 1

    if style == "html":
        if idx < len(lines) and lines[idx].lstrip().startswith("<?xml"):
            idx += 1
        if idx < len(lines) and lines[idx].lstrip().lower().startswith("<!doctype"):
            idx += 1

    return idx


def apply_or_revert_marker(path: Path, revert: bool, dry_run: bool) -> str:
    raw = path.read_bytes()
    if is_binary(raw):
        return "skip:binary"

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return "skip:non_utf8"

    style = detect_comment_style(path)
    if style is None:
        return "skip:unsupported"

    marker = marker_for_style(style)
    newline = detect_newline(text)
    has_trailing_newline = text.endswith(("\n", "\r\n"))
    lines = text.splitlines()

    marker_present = any(line.strip() == marker for line in lines)

    if revert:
        if not marker_present:
            return "noop"
        new_lines = [line for line in lines if line.strip() != marker]
    else:
        if marker_present:
            return "noop"
        idx = insertion_index(path, lines, style)
        new_lines = lines[:idx] + [marker] + lines[idx:]

    new_text = newline.join(new_lines)
    if has_trailing_newline:
        new_text += newline

    if not dry_run:
        path.write_text(new_text, encoding="utf-8", newline="")

    return "changed"


def main() -> int:
    args = parse_args()
    repo_root = args.repo_root.resolve()

    if not (repo_root / ".git").exists():
        raise SystemExit(f"Not a git repository root: {repo_root}")

    results: Counter[str] = Counter()

    for path in list_tracked_files(repo_root):
        if path.is_symlink() or not path.is_file():
            results["skip:non_file"] += 1
            continue
        result = apply_or_revert_marker(path, revert=args.revert, dry_run=args.dry_run)
        results[result] += 1

    mode = "revert" if args.revert else "apply"
    print(f"Mode: {mode}{' (dry-run)' if args.dry_run else ''}")
    for key in sorted(results):
        print(f"{key}: {results[key]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
