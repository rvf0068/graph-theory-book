#!/usr/bin/env python3
"""Check house-style conventions in the textbook's Org sources.

Enforced conventions:
* each prose paragraph is kept on one physical source line;
* inline mathematics uses \(...\), not dollar delimiters;
* source, export, comment, verbatim and display-math blocks are handled
  separately so code and displayed equations are not mistaken for prose.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG_FILES = sorted(ROOT.rglob("*.org"))

INLINE_DOLLAR_MATH = re.compile(r"(?<!\\)\$(?!\$)[^$\n]+(?<!\\)\$(?!\$)")
DOUBLE_BACKSLASH_MATH = re.compile(r"\\\\[()]")
SOURCE_BEGIN = re.compile(r"^#\+begin_src\b", re.IGNORECASE)
SOURCE_END = re.compile(r"^#\+end_src\b", re.IGNORECASE)
EXPORT_BEGIN = re.compile(r"^#\+begin_export\b", re.IGNORECASE)
EXPORT_END = re.compile(r"^#\+end_export\b", re.IGNORECASE)
RAW_BEGIN = re.compile(r"^#\+begin_(comment|verbatim|example)\b", re.IGNORECASE)
RAW_END = re.compile(r"^#\+end_(comment|verbatim|example)\b", re.IGNORECASE)
LIST_ITEM = re.compile(r"^\s*(?:[-+]\s+|\d+[.)]\s+)")
HEADING = re.compile(r"^\*+\s")
DISPLAY_ENV_BEGIN = re.compile(
    r"^\\begin\{(align\*?|gather\*?|equation\*?|multline\*?|flalign\*?)\}"
)
DISPLAY_ENV_END = re.compile(
    r"^\\end\{(align\*?|gather\*?|equation\*?|multline\*?|flalign\*?)\}"
)


def check(path: Path) -> list[str]:
    errors: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    mode: str | None = None
    display_math = False
    display_env: str | None = None
    previous_prose_line: int | None = None

    def report_math(line_no: int, line: str) -> None:
        if INLINE_DOLLAR_MATH.search(line):
            errors.append(
                f"{path.relative_to(ROOT)}:{line_no}: "
                "use \\(...\\), not $...$, for inline mathematics"
            )
        if DOUBLE_BACKSLASH_MATH.search(line):
            errors.append(
                f"{path.relative_to(ROOT)}:{line_no}: "
                "use a single backslash in inline math delimiters: \\(...\\)"
            )

    for number, line in enumerate(lines, start=1):
        stripped = line.strip()

        if mode == "src":
            if SOURCE_END.match(stripped):
                mode = None
            continue

        if mode == "export":
            report_math(number, line)
            if EXPORT_END.match(stripped):
                mode = None
            continue

        if mode in {"comment", "verbatim", "example"}:
            if RAW_END.match(stripped):
                mode = None
            continue

        if SOURCE_BEGIN.match(stripped):
            mode = "src"
            previous_prose_line = None
            continue
        if EXPORT_BEGIN.match(stripped):
            mode = "export"
            previous_prose_line = None
            continue
        raw_match = RAW_BEGIN.match(stripped)
        if raw_match:
            mode = raw_match.group(1).lower()
            previous_prose_line = None
            continue

        report_math(number, line)

        if display_math:
            if stripped.startswith("|"):
                errors.append(
                    f"{path.relative_to(ROOT)}:{number}: "
                    "a display-math line beginning with '|' is parsed as an Org table; "
                    "use \\lvert and \\rvert for absolute values"
                )
            if r"\]" in stripped:
                display_math = False
            previous_prose_line = None
            continue
        if stripped.startswith(r"\["):
            display_math = r"\]" not in stripped
            previous_prose_line = None
            continue

        if display_env is not None:
            if DISPLAY_ENV_END.match(stripped):
                display_env = None
            previous_prose_line = None
            continue
        env_match = DISPLAY_ENV_BEGIN.match(stripped)
        if env_match:
            if not DISPLAY_ENV_END.match(stripped):
                display_env = env_match.group(1)
            previous_prose_line = None
            continue

        if not stripped:
            previous_prose_line = None
            continue

        if (
            HEADING.match(stripped)
            or stripped.startswith("#+")
            or stripped.startswith("# ")
            or stripped.startswith("# -*-")
            or stripped.startswith("|")
            or re.fullmatch(r"-{5,}", stripped)
            or stripped.startswith(r"\]")
        ):
            previous_prose_line = None
            continue

        if LIST_ITEM.match(line):
            previous_prose_line = number
            continue

        if previous_prose_line is not None:
            errors.append(
                f"{path.relative_to(ROOT)}:{number}: "
                f"prose continues from line {previous_prose_line}; "
                "keep the entire paragraph on one physical line"
            )
        previous_prose_line = number

    return errors


def main() -> int:
    errors: list[str] = []
    for path in ORG_FILES:
        errors.extend(check(path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Org style check passed for {len(ORG_FILES)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
