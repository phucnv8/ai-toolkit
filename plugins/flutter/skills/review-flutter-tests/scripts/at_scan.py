#!/usr/bin/env python3
"""Scan Flutter test code against the AT-xx rules. Read-only.

    at_scan.py --base origin/<target branch> [--head HEAD]   # new lines only
    at_scan.py --paths test integration_test                 # whole files
    ... --config <file.json>   # folders, patterns and case IDs of the project
    ... --cases <file.csv>     # print the test case next to each test with a case ID

The config entries are described in
../../flutter-test-conventions/references/project-layer.md.

Prints for each file the rules that apply and the lines worth a look. A printed
line is not a finding yet; the reviewer reads it and decides. The exit code is 0
unless git or an input file fails.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

COMMON = "01-05 07 09-15 17-20 25 29 31"
RULES = {
    "unit": COMMON,
    "widget": COMMON + " 08 16 23",
    "flow": "01-26 29 31",
    "device": "01-26 29-31",
    "robot": "08 13 15 16 21-24 29",
    "support": "14 15 17-19 26-29",
    "fixture": "17 27 29",
}
TESTS = {"unit", "widget", "flow", "device"}
DART = TESTS | {"robot", "support"}

# (rule, pattern, kinds of file, note for the reader)
PATTERNS = [
    ("AT-08", r"warnIfMissed:\s*false", DART, "fine with a reason right above it"),
    ("AT-08", r"\.(tapAt|dragFrom|flingFrom)\(", DART, "fine when the position is what is tested"),
    ("AT-15", r"\bsleep\(|\bTimer(\.periodic)?\(|Future(<[^>]*>)?\.delayed\((?!\s*Duration\.zero)", DART,
     "ignore the pause inside a wait helper with a timeout"),
    ("AT-15", r"\bwait:\s", {"unit", "widget"}, "blocTest waits in real time: should"),
    ("AT-16", r"\bpumpAndSettle\(", DART, "fails on an endless animation"),
    ("AT-17", r"\bDateTime\.now\(\)|\bRandom\(", DART | {"fixture"}, "still green next year?"),
    ("AT-17", r"(?i)(expir|deadline|endAt|end_at)\w*['\"]?\s*:\s*['\"]20\d\d", DART | {"fixture"},
     "is this fixed date far enough away?"),
    ("AT-18", r"\.(platform|instance|global)\s*=[^=]", DART, "look for addTearDown next to it"),
    ("AT-18", r"createTemp(Sync)?\(", DART, "look for addTearDown deleting the folder"),
    ("AT-20", r"\bskip:\s*true|\bretry:\s*\d", TESTS, "reason and ticket are missing"),
    ("AT-21", r"\btester\.(tap|enterText|drag|fling|longPress|tapAt|scrollUntilVisible)\(", {"flow", "device"},
     "actions go through a robot"),
    ("AT-23", r"\bruntimeType\b", DART, "find by key"),
    ("AT-24", r"\bexpect\(", {"robot"}, "business checks belong in the test body"),
    ("AT-29", r"[\w.+-]+@(?!(?:[\w-]+\.)*example\.)(?:[\w-]+\.)+(com|net|org)\b", DART | {"fixture"}, "real person's data?"),
]
# "Nothing happened" checks need the whole passage, so only point at them.
NEGATIVE = re.compile(r"\bfindsNothing\b|\bisEmpty\b|\bverifyNever\(|expect:\s*\(\)\s*=>\s*(const\s*)?(<\w+>)?\[\]")


# Kind by path; the first match wins and None ignores the file.
TEST_DIR = r"(^|/)(test|testing|integration_test|patrol_test)/"
KINDS: list[tuple[str | None, str]] = [
    (None, r"\.(g|freezed|mocks)\.dart$"),
    ("fixture", TEST_DIR + r"(.*/)?(fixtures?|test_data|testdata)/.*(\.json|(?<!_test)\.dart)$"),
    (None, r"(?<!\.dart)$"),
    ("robot", TEST_DIR + r"(.*/)?robots?/(?!.*_test\.dart$)"),
    ("robot", TEST_DIR + r".*_robot\.dart$"),
    ("support", TEST_DIR + r"(?!.*_test\.dart$)"),
    ("device", r"(^|/)(integration_test|patrol_test)/"),
    ("flow", r"(^|/)test/(flows?|journeys?)/"),
    ("unit", TEST_DIR),  # becomes "widget" when it uses testWidgets
]


@dataclass
class Config:
    """What is specific to a project, read from a JSON file in that project."""

    kinds: list = field(default_factory=list)
    patterns: list = field(default_factory=list)
    case_id: str | None = None
    case_id_column: str = "id"
    case_columns: list = field(default_factory=lambda: ["steps", "expected"])

    @staticmethod
    def load(path: str) -> Config:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if unknown := set(data) - set(Config.__dataclass_fields__):
            sys.exit(f"{path}: unknown entry {', '.join(sorted(unknown))}")
        config = Config(**data)
        used = {kind for kind, _ in config.kinds if kind} | {kind for row in config.patterns for kind in row[2]}
        if wrong := used - set(RULES):
            sys.exit(f"{path}: unknown kind {', '.join(sorted(wrong))}")
        return config


def classify(path: str, text: str = "", config: Config = Config()) -> str | None:
    """Kind of file by path; None when it is not test code."""
    for kind, pattern in [*config.kinds, *KINDS]:
        if re.search(pattern, path):
            return "widget" if kind == "unit" and "testWidgets" in text else kind
    return None


def scan(kind: str, lines: list[tuple[int, str]], config: Config = Config()) -> list[tuple[str, int, str, str]]:
    """Lines worth a look: (rule, line number, note, code)."""
    hits = []
    for number, line in lines:
        code = line.strip()
        if code.startswith("//"):
            continue
        for rule, pattern, kinds, note in [*PATTERNS, *config.patterns]:
            if kind in kinds and re.search(pattern, line):
                hits.append((rule, number, note, code))
        if kind in TESTS and NEGATIVE.search(line):
            hits.append(("AT-07", number, "what definite point comes before this check?", code))
    return hits


def added_lines(diff: str) -> dict[str, list[tuple[int, str]]]:
    """New lines per file, from `git diff -U0`."""
    files: dict[str, list[tuple[int, str]]] = {}
    current, number, left = None, 0, 0
    for line in diff.splitlines():
        if left and line[:1] in "+-\\":
            if line.startswith("+") and current is not None:
                files[current].append((number, line[1:]))
                number += 1
                left -= 1
            continue
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
            if current is not None:
                files.setdefault(current, [])
        elif match := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line):
            number, left = int(match[1]), int(match[2] or 1)
    return files


def case_ids(lines: list[tuple[int, str]], pattern: str) -> list[tuple[int, str]]:
    """Case IDs at the start of test names, in order, without repeats."""
    found: dict[str, int] = {}
    for number, line in lines:
        for text in re.findall(r"""['"]([^'"]+)""", line):
            for word in text.split(" "):
                if not re.fullmatch(pattern, word):
                    break
                found.setdefault(word, number)
    return [(number, key) for key, number in found.items()]


def load_cases(path: str, column: str) -> dict[str, dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        if column not in (rows.fieldnames or []):
            sys.exit(f"{path} has no column {column}")
        return {row[column]: row for row in rows}


def print_cases(lines: list[tuple[int, str]], cases: dict[str, dict[str, str]], config: Config) -> None:
    for number, key in case_ids(lines, config.case_id):
        if key not in cases:
            print(f"  CASE   line {number}: {key} is NOT in the list of cases")
            continue
        print(f"  CASE   line {number}: {key}")
        for column in config.case_columns:
            # Excel writes a line break inside a cell as _x000D_.
            if value := " ".join((cases[key].get(column) or "").replace("_x000D_", " ").split()):
                print(f"         {column}: {value}")


def git(*args: str) -> str:
    done = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def from_diff(base: str, head: str, config: Config) -> dict[str, tuple[str, list[tuple[int, str]]]]:
    found = {}
    for path, lines in added_lines(git("diff", "-U0", "--no-ext-diff", "--no-color", f"{base}...{head}")).items():
        if classify(path, config=config):
            found[path] = (git("show", f"{head}:{path}") if path.endswith("_test.dart") else "", lines)
    return found


def from_paths(paths: list[str], config: Config) -> dict[str, tuple[str, list[tuple[int, str]]]]:
    found = {}
    for root in map(Path, paths):
        for file in [root] if root.is_file() else sorted(root.rglob("*")):
            if file.is_file() and classify(file.as_posix(), config=config):
                text = file.read_text(encoding="utf-8", errors="replace")
                found[file.as_posix()] = (text, list(enumerate(text.splitlines(), 1)))
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--base", help="target branch, for example origin/main")
    source.add_argument("--paths", nargs="+", help="files or folders, relative to the repository root")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--config", help="JSON file with the project settings")
    parser.add_argument("--cases", help="list of test cases as CSV")
    args = parser.parse_args()
    config = Config.load(args.config) if args.config else Config()
    if args.cases and not config.case_id:
        parser.error("--cases needs a case_id entry in the --config file")
    cases = load_cases(args.cases, config.case_id_column) if args.cases else None

    files = from_diff(args.base, args.head, config) if args.base else from_paths(args.paths, config)
    if not files:
        print("No test files in this range.")
        return
    total, quiet = 0, []
    for path, (text, lines) in sorted(files.items()):
        kind = classify(path, text, config)
        hits = scan(kind, lines, config)
        total += len(hits)
        if kind == "fixture" and not hits:
            quiet.append(path)
            continue
        print(f"\n{path}  [{kind}]  rules: {RULES[kind]}")
        for rule, number, note, code in hits:
            if rule != "AT-07":
                print(f"  {rule}  line {number}: {code[:110]}\n         -> {note}")
        if negatives := [str(hit[1]) for hit in hits if hit[0] == "AT-07"]:
            print(f"  AT-07  lines {', '.join(negatives)}\n         -> what definite point comes before these checks?")
        if cases is not None and kind in TESTS:
            print_cases(lines, cases, config)
    if quiet:
        print(f"\nFixtures with nothing found, still to be judged by rules {RULES['fixture']}:")
        for path in quiet:
            print(f"  {path}")
    print(f"\n{len(files)} files, {total} lines to look at. Most rules cannot be scanned: read every test, starting with AT-04.")


if __name__ == "__main__":
    main()
