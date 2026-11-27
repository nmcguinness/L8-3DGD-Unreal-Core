"""File check: banned terms in paths and text, non-ASCII text, CRLF line endings.

CRLF is reported only for files that .gitattributes does not normalise to LF.

Usage: python tools/check_files.py FILE [FILE ...]
Binary files are checked by path only.
"""

import os
import subprocess
import sys

from checks import BINARY_EXTENSIONS, first_non_ascii, load_banned_pattern


def is_binary(path, data):
    if os.path.splitext(path)[1].lower() in BINARY_EXTENSIONS:
        return True
    return b"\x00" in data[:8192]


def normalised_to_lf(path):
    """True when .gitattributes makes git store this file with LF endings.

    A CRLF working copy is then harmless: git converts it when staging.
    """
    out = subprocess.run(
        ["git", "check-attr", "text", "eol", "--", path],
        capture_output=True, text=True,
    )
    attrs = {}
    for line in out.stdout.splitlines():
        parts = line.rsplit(": ", 2)
        if len(parts) == 3:
            attrs[parts[1]] = parts[2]
    return attrs.get("text") in ("set", "auto") and attrs.get("eol") == "lf"


def check_file(path, banned):
    problems = []
    match = banned.search(path.replace("\\", "/"))
    if match:
        problems.append(f"{path}: banned term in path")

    if os.path.splitext(path)[1].lower() in BINARY_EXTENSIONS:
        return problems
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as error:
        return problems + [f"{path}: cannot read ({error})"]
    if is_binary(path, data):
        return problems

    if b"\r\n" in data and not normalised_to_lf(path):
        problems.append(f"{path}: CRLF line endings (use LF)")

    text = data.decode("utf-8", errors="replace")
    found = first_non_ascii(text)
    if found:
        line_no, col, char = found
        problems.append(
            f"{path}:{line_no}:{col}: non-ASCII character U+{ord(char):04X}"
        )

    for line_no, line in enumerate(text.split("\n"), start=1):
        if banned.search(line):
            problems.append(f"{path}:{line_no}: banned term")
    return problems


def main(paths):
    banned = load_banned_pattern()
    problems = []
    for path in paths:
        if os.path.isfile(path):
            problems.extend(check_file(path, banned))
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
