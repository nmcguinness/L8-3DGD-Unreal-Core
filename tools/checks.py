"""Shared helpers for the repository text checks.

The list of banned terms is not stored in the repository. It is read from
the local file returned by `git rev-parse --git-path info/banned-terms`,
one term per line, matched case-insensitively. Lines starting with '#' are
comments. If the file is missing the checks fail, so a clone without it
cannot pass by accident.
"""

import re
import subprocess
import sys

BINARY_EXTENSIONS = {
    ".uasset", ".umap", ".ubulk", ".uexp", ".upk",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tga", ".exr", ".hdr", ".psd",
    ".ico", ".webp", ".pdf",
    ".fbx", ".obj", ".glb", ".gltf", ".abc",
    ".wav", ".mp3", ".ogg", ".mp4", ".mov",
    ".zip", ".7z",
}


def banned_terms_path():
    out = subprocess.run(
        ["git", "rev-parse", "--git-path", "info/banned-terms"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def load_banned_pattern():
    path = banned_terms_path()
    try:
        with open(path, encoding="ascii") as handle:
            terms = [
                line.strip() for line in handle
                if line.strip() and not line.lstrip().startswith("#")
            ]
    except FileNotFoundError:
        print(f"Banned terms file not found: {path}", file=sys.stderr)
        print("Create it with one term per line before committing.", file=sys.stderr)
        sys.exit(2)
    if not terms:
        print(f"Banned terms file is empty: {path}", file=sys.stderr)
        sys.exit(2)
    return re.compile("|".join(re.escape(t) for t in terms), re.IGNORECASE)


def first_non_ascii(text):
    """Return (line, column, character) of the first non-ASCII character, or None."""
    for line_no, line in enumerate(text.split("\n"), start=1):
        for col, char in enumerate(line, start=1):
            if ord(char) > 127:
                return line_no, col, char
    return None
