"""Commit message check: banned terms, non-ASCII text and attribution trailers.

Usage: python tools/check_commit_msg.py COMMIT_MSG_FILE
Lines starting with '#' are ignored, as git strips them.
"""

import re
import sys

from checks import first_non_ascii, load_banned_pattern

TRAILER = re.compile(r"^\s*(co-authored-by|generated[- ]by|generated with)\b", re.IGNORECASE)


def main(path):
    banned = load_banned_pattern()
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = [line.rstrip("\n") for line in handle if not line.startswith("#")]

    problems = []
    if not any(line.strip() for line in lines):
        problems.append("commit message is empty")
    for line_no, line in enumerate(lines, start=1):
        if banned.search(line):
            problems.append(f"line {line_no}: banned term")
        if TRAILER.search(line):
            problems.append(f"line {line_no}: attribution trailer not allowed")
    found = first_non_ascii("\n".join(lines))
    if found:
        line_no, col, char = found
        problems.append(f"line {line_no}:{col}: non-ASCII character U+{ord(char):04X}")

    for problem in problems:
        print(f"commit message: {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python tools/check_commit_msg.py COMMIT_MSG_FILE", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
