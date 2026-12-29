#!/usr/bin/env python3
"""The facts behind an explanation of a code change. Reads Git and files, changes nothing.

    unfold.py changes [commit or range]            every changed file, with its changed lines
    unfold.py check [commit or range] < draft.md   whether each link in the draft is real and no file is left out

Without a commit, the change is the uncommitted work, new files included. Links are relative to the current folder.
Needs Python 3.9 or later and Git.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path
from urllib.parse import unquote

GENERATED = re.compile(r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|uv\.lock|poetry\.lock|Cargo\.lock|go\.sum)$|\.min\.(js|css)$|\.map$")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")
LINK = re.compile(r"\[(?P<text>[^\]\n]*)\]\((?:<(?P<quoted>[^>\n]+)>|(?P<plain>[^)\s]+))\)")
LINE = re.compile(r"#L(\d+)(?:-L?\d+)?$")
PATTERN = re.compile(r"`([^`\s]*\*[^`\s]*)`")
NAME = re.compile(r"`(?:[\w$]+\.)*([\w$]+)(?:\(\))?`")
CODE_BLOCK = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)
NOT_IN_GIT = "new, not in Git yet"
MANY = 8  # More new files than this in one new folder are shown as one line.
STATUS = {"A": "new", "D": "deleted", "M": "changed", "R": "renamed", "C": "copied", "T": "type changed"}


class Problem(Exception):
    """Something the caller can put right. The message says what."""


@dataclass
class Change:
    path: str
    status: str
    added: int | None = None
    removed: int | None = None
    lines: list[str] = field(default_factory=list)
    was: str | None = None


def git(root: Path, *arguments: str) -> str:
    done = subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", *arguments], capture_output=True)
    if done.returncode:
        raise Problem(done.stderr.decode(errors="replace").strip() or f"git {arguments[0]} failed")
    return done.stdout.decode(errors="replace")


def commit(root: Path, name: str) -> str:
    try:
        return git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}").strip()
    except Problem:
        raise Problem(f"Git doesn't know the commit “{name}”.") from None


def ends(root: Path, target: str | None) -> tuple[str, str | None]:
    """The two sides to compare. The second is None for the files as they are now."""
    nothing = git(root, "hash-object", "-t", "tree", "/dev/null").strip()
    if target is None:
        try:
            return commit(root, "HEAD"), None
        except Problem:
            return nothing, None  # No commit yet, so every file is new.
    if ".." in target:
        left, dots, right = target.partition("..." if "..." in target else "..")
        base, tip = commit(root, left or "HEAD"), commit(root, right or "HEAD")
        return (git(root, "merge-base", base, tip).strip() if dots == "..." else base), tip
    tip = commit(root, target)
    parents = git(root, "rev-list", "--parents", "-n", "1", tip).split()[1:]
    return (parents[0] if parents else nothing), tip


def changed_lines(root: Path, sides: list[str], change: Change) -> list[str]:
    paths = [change.was, change.path] if change.was else [change.path]
    ranges = []
    for text in git(root, "diff", "-M", "-U0", "--no-color", "--no-ext-diff", *sides, "--", *paths).splitlines():
        if found := HUNK.match(text):
            start, count = int(found[1]), int(found[2] or 1)
            ranges.append(f"{start}-{start + count - 1}" if count > 1 else str(start) if count else f"removed after {start}")
    return ranges


def changes(root: Path, target: str | None) -> list[Change]:
    base, tip = ends(root, target)
    sides = [base] + ([tip] if tip else [])
    found: dict[str, Change] = {}

    parts = iter(git(root, "diff", "-M", "--name-status", "-z", "--no-ext-diff", *sides).split("\0"))
    for code in parts:
        if not code:
            continue
        was = next(parts) if code[0] in "RC" else None
        path = next(parts)
        found[path] = Change(path, STATUS.get(code[0], code), was=was)

    parts = iter(git(root, "diff", "-M", "--numstat", "-z", "--no-ext-diff", *sides).split("\0"))
    for counts in parts:
        if not counts:
            continue
        added, removed, path = counts.split("\t")
        if not path:  # A renamed file is followed by its old and its new path.
            _, path = next(parts), next(parts)
        if added != "-":  # Git shows no counts for a file that isn't text.
            found[path].added, found[path].removed = int(added), int(removed)

    for change in found.values():
        if change.added and change.status != "new" and not GENERATED.search(change.path):
            change.lines = changed_lines(root, sides, change)

    if tip is None:
        for path in filter(None, git(root, "ls-files", "--others", "--exclude-standard", "-z").split("\0")):
            data = (root / path).read_bytes() if (root / path).is_file() else b""
            found[path] = Change(path, NOT_IN_GIT, None if b"\0" in data else len(data.splitlines()), 0)
    return sorted(found.values(), key=lambda change: change.path)


def show(change: Change) -> str:
    size = "not text" if change.added is None else f"+{change.added} -{change.removed}"
    notes = [change.status, size]
    if change.was:
        notes.append(f"was {change.was}")
    if GENERATED.search(change.path):
        notes.append("generated")
    if change.lines:
        more = len(change.lines) - 12
        notes.append(f"lines {', '.join(change.lines[:12])}{f' and {more} more places' if more > 0 else ''}")
    return f"{change.path}  ({'; '.join(notes)})"


def listing(root: Path, found: list[Change]) -> list[str]:
    """One line for each file, or for a whole folder that Git doesn't know yet."""
    folders = [name for name in git(root, "ls-files", "--others", "--exclude-standard", "--directory", "-z").split("\0") if name.endswith("/")]
    shown = []
    for folder in folders:
        inside = [change for change in found if change.status == NOT_IN_GIT and change.path.startswith(folder)]
        if len(inside) > MANY:
            shown.append(f"{folder}**  ({NOT_IN_GIT}; {len(inside)} files)")
            found = [change for change in found if change not in inside]
    return sorted([*map(show, found), *shown])


def has(line: str, symbol: str) -> bool:
    return re.search(rf"(?<![\w$]){re.escape(symbol)}(?![\w$])", line) is not None


def problem_with(text: str, link: str) -> str | None:
    """Why a link is wrong, or None. When its text is a name in backticks, that name must be on the line."""
    target = LINE.search(link)
    file = Path(unquote(link[:target.start()] if target else link))
    if not file.exists():
        return "there is no such file here"
    if target is None:
        return None
    number = int(target[1])
    lines = file.read_text(encoding="utf-8", errors="replace").splitlines() if file.is_file() else []
    if not 1 <= number <= len(lines):
        return f"it has {len(lines)} lines"
    said = re.search(r":(\d+)$", text.strip("`"))
    if said and int(said[1]) != number:
        return f"the text says line {said[1]}, the link goes to {number}"
    name = None if text.strip("`") == file.name else NAME.fullmatch(text)
    if name and not has(lines[number - 1], name[1]):
        places = [str(at) for at, line in enumerate(lines, 1) if has(line, name[1])]
        return f"“{name[1]}” isn't on that line, but on {', '.join(places[:8])}" if places else f"“{name[1]}” isn't in the file"
    return None if lines[number - 1].strip() else "that line is empty"


def left_out(draft: str, found: list[Change]) -> list[str]:
    """Changed files that the draft never names: by path, by a name no other changed file has, or by a pattern."""
    text = unquote(draft)
    patterns = PATTERN.findall(text)
    names = [Path(change.path).name for change in found]

    def named(change: Change) -> bool:
        name = Path(change.path).name
        ways = [change.path] + ([name] if names.count(name) == 1 else [])
        return any(re.search(rf"(?<![\w.-]){re.escape(way)}(?![\w-])", text) for way in ways) or any(
            fnmatchcase(change.path, pattern) for pattern in patterns)

    return [change.path for change in found if not named(change)]


def check(root: Path, target: str | None, draft: str) -> list[str]:
    if not draft.strip():
        raise Problem("Give the draft on standard input.")
    problems = []
    for found in LINK.finditer(CODE_BLOCK.sub("", draft)):
        link = found["quoted"] or found["plain"]
        if re.match(r"[a-z][a-z+.-]*:|#", link):
            continue  # A web page, or a place in the draft itself.
        if reason := problem_with(found["text"], link):
            problems.append(f"{found[0]}: {reason}")
    return problems + [f"{path}: changed, but not in the explanation" for path in left_out(draft, changes(root, target))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("changes", "check"))
    parser.add_argument("target", nargs="?", help="a commit or a range, such as main..HEAD")
    given = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip()).resolve()
        if given.action == "check":
            problems = check(root, given.target, sys.stdin.read())
            print("\n".join(problems) or "OK")
            return 1 if problems else 0
        found = changes(root, given.target)
        if not found:
            last = git(root, "log", "-1", "--format=%h %s").strip()
            print(f"Nothing is uncommitted. The last commit is: {last}" if given.target is None else "That changes no files.")
            return 0
        base = ends(root, given.target)[0]
        print(f"{len(found)} files, in {root}\nThe code before: {base[:12]}")
        print("\n".join(listing(root, found)))
        return 0
    except FileNotFoundError:
        print("Git isn't installed.", file=sys.stderr)
    except Problem as problem:
        print(problem, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
