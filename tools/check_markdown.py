"""Markdown check for notes and labs.

Usage: python tools/check_markdown.py FILE [FILE ...]

For each file:
- the YAML frontmatter is present, closed, and parses to a mapping;
- every code fence is closed and every opening fence has a language tag;
- every Mermaid block contains accTitle and accDescr;
- every relative link and image path points to a file that exists.
"""

import os
import re
import sys

try:
    import yaml
except ImportError:
    print("PyYAML is required: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

FENCE = re.compile(r"^(```|~~~)(.*)$")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_SRC = re.compile(r"<img[^>]+src=\"([^\"]+)\"", re.IGNORECASE)


def check_frontmatter(path, lines):
    if not lines or lines[0] != "---":
        return [f"{path}:1: frontmatter missing (file must start with ---)"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return [f"{path}:1: frontmatter not closed"]
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as error:
        return [f"{path}: frontmatter does not parse: {error}"]
    if not isinstance(data, dict):
        return [f"{path}: frontmatter is not a mapping"]
    return []


def check_fences(path, lines):
    problems = []
    open_fence = None
    block = []
    for number, line in enumerate(lines, start=1):
        match = FENCE.match(line)
        if open_fence is None:
            if match:
                marker, info = match.group(1), match.group(2).strip()
                if not info:
                    problems.append(f"{path}:{number}: code fence has no language tag")
                open_fence = (marker, info, number)
                block = []
        elif match and match.group(1) == open_fence[0] and not match.group(2).strip():
            if open_fence[1] == "mermaid":
                text = "\n".join(block)
                if "accTitle:" not in text or "accDescr:" not in text:
                    problems.append(
                        f"{path}:{open_fence[2]}: Mermaid block missing accTitle or accDescr"
                    )
            open_fence = None
        else:
            block.append(line)
    if open_fence is not None:
        problems.append(f"{path}:{open_fence[2]}: code fence not closed")
    return problems


def outside_fences(lines):
    inside = None
    for number, line in enumerate(lines, start=1):
        match = FENCE.match(line)
        if inside is None and match:
            inside = match.group(1)
            continue
        if inside is not None:
            if match and match.group(1) == inside and not match.group(2).strip():
                inside = None
            continue
        yield number, line


def check_links(path, lines):
    problems = []
    base = os.path.dirname(path)
    for number, line in outside_fences(lines):
        line = re.sub(r"`[^`]*`", "", line)
        targets = LINK.findall(line) + HTML_SRC.findall(line)
        for target in targets:
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not os.path.exists(os.path.normpath(os.path.join(base, file_part))):
                problems.append(f"{path}:{number}: link target not found: {target}")
    return problems


def main(paths):
    problems = []
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = handle.read().replace("\r\n", "\n").split("\n")
        problems += check_frontmatter(path, lines)
        problems += check_fences(path, lines)
        problems += check_links(path, lines)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
