#!/usr/bin/env python3
"""Extract Python code blocks from the tutorial Markdown into pytest files.

Each lesson becomes ``test/tutorials_<path_with_underscores>.py``. Blocks are
written in document order, separated by ``# Block N`` markers, so a lesson
reads like the notebook it accompanies.

Design notes
------------
* Fenced blocks may use three or more backticks. A fence closes only on a run
  of at least the same length, which keeps nested chunks inside Quarto
  examples intact.
* Only ``python`` (and ``py``) blocks are extracted.
* A block whose first meaningful line contains ``no-test`` is documented in
  the generated file but not executed.
* Shell, YAML, TOML, HTML, R, and plain-text blocks are ignored.
"""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TUTORIALS_DIR = REPO_ROOT / "tutorials"
TEST_DIR = REPO_ROOT / "test"

FENCE_RE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})\s*(?P<info>[^\s`]*)?.*$")
PYTHON_LANGUAGES = {"python", "py", "python3"}
SKIP_MARKER = "no-test"


def iter_python_blocks(markdown: str):
    """Yield ``(line_number, code)`` for each Python fenced block."""
    lines = markdown.splitlines()
    index = 0
    while index < len(lines):
        match = FENCE_RE.match(lines[index])
        if not match:
            index += 1
            continue

        fence = match.group("fence")
        fence_char = fence[0]
        fence_len = len(fence)
        info = (match.group("info") or "").lower()
        start_line = index + 1
        index += 1

        body: list[str] = []
        while index < len(lines):
            closing = re.match(
                rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", lines[index]
            )
            if closing:
                break
            body.append(lines[index])
            index += 1

        # Move past the closing fence (if present).
        index += 1

        if info in PYTHON_LANGUAGES:
            yield start_line, "\n".join(body).rstrip()


def sanitize_code(code: str) -> str:
    """Turn IPython magics into comments so the block is valid Python."""
    cleaned: list[str] = []
    for line in code.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("%", "!")):
            indent = line[: len(line) - len(stripped)]
            cleaned.append(f"{indent}# {stripped}")
        else:
            cleaned.append(line)
    return "\n".join(cleaned)


def block_is_skipped(code: str) -> bool:
    for line in code.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        return SKIP_MARKER in stripped.lower()
    return True


def slug_for(path: Path) -> str:
    relative = path.relative_to(TUTORIALS_DIR).with_suffix("")
    return "tutorials_" + "_".join(relative.parts)


def build_test_module(path: Path, blocks: list[tuple[int, str, bool]]) -> str:
    relative = path.relative_to(REPO_ROOT)
    lines = [
        f'"""Auto-generated from {relative}. Do not edit by hand."""',
        "",
        f"# Source: {relative}",
        "# Regenerate with: python scripts/extract_tests.py",
        "",
    ]

    executable = [
        (line_number, code)
        for line_number, code, skipped in blocks
        if not skipped
    ]

    if not blocks:
        lines.append("# No Python blocks found in this lesson.")
        lines.append("")
        return "\n".join(lines)

    lines.append("BLOCKS: list[tuple[int, str]] = [")
    for line_number, code in executable:
        lines.append(f"    # Block at source line {line_number}")
        lines.append(f"    ({line_number}, {code!r}),")
    lines.append("]")
    lines.append("")
    lines.append("")
    lines.append("def test_tutorial_blocks():")
    lines.append('    """Execute every Python block in document order."""')
    lines.append("    namespace: dict = {'__name__': '__main__'}")
    lines.append("    for line_number, code in BLOCKS:")
    lines.append("        location = f'{__file__}:{line_number}'")
    lines.append("        exec(compile(code, location, 'exec'), namespace)")
    lines.append("")
    return "\n".join(lines)


def extract_all(output_dir: Path) -> list[Path]:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    written: list[Path] = []
    for markdown_path in sorted(TUTORIALS_DIR.rglob("*.md")):
        blocks: list[tuple[int, str, bool]] = []
        text = markdown_path.read_text(encoding="utf-8")
        for line_number, code in iter_python_blocks(text):
            if not code.strip():
                continue
            blocks.append((line_number, sanitize_code(code), block_is_skipped(code)))

        if not blocks:
            continue

        test_path = output_dir / f"{slug_for(markdown_path)}.py"
        test_path.write_text(
            build_test_module(markdown_path, blocks),
            encoding="utf-8",
        )
        written.append(test_path)

    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=TEST_DIR,
        help="Directory for generated tests (default: test/)",
    )
    args = parser.parse_args()

    written = extract_all(args.output)
    print(f"Wrote {len(written)} test modules to {args.output}")
    for path in written:
        print(f"  {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
