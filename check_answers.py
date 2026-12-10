"""Run figcheck over answer files in a GitHub Actions job.

Writes a table to the job summary, puts an annotation on the line of each
failing sentence and sets the `problems` output.
"""

import glob
import os
import sys
from pathlib import Path

from figcheck import check
from figcheck.cli import load_sources


def flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() == "true"


def answer_files(patterns: str) -> list[Path]:
    files: list[Path] = []
    for pattern in patterns.split():
        matched = sorted(glob.glob(pattern, recursive=True)) or [pattern]
        files += [Path(m) for m in matched if Path(m).is_file()]
    return files


def line_of(text: str, sentence: str) -> int:
    at = text.find(sentence[:60])
    return text.count("\n", 0, at) + 1 if at >= 0 else 1


def escape(value: str) -> str:
    # Workflow commands need %, CR and LF escaped in the message.
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main() -> int:
    files = answer_files(os.environ["FC_ANSWERS"])
    if not files:
        print(f"::error::No answer files match {os.environ['FC_ANSWERS']!r}")
        return 1

    rows, total = [], 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        sources = load_sources(Path(os.environ["FC_SOURCES"].replace("{name}", path.stem)))
        report = check(
            text,
            sources,
            allow_rounding=not flag("FC_EXACT"),
            require_citations=not flag("FC_ALLOW_UNCITED"),
            skip_years=flag("FC_SKIP_YEARS"),
        )
        total += len(report.findings)
        for f in report.findings:
            line = line_of(text, f.sentence)
            print(f"::error file={path},line={line},title=figcheck {f.kind}::{escape(f.describe())}")
            rows.append(f"| `{path}` | {line} | `{f.kind}` | {f.describe()} |")
        print(f"{path}: {report.figures} figures in {report.sentences} sentences, {len(report.findings)} problem(s)")

    summary = [f"### figcheck: {total} problem(s) in {len(files)} answer(s)", ""]
    if rows:
        summary += ["| answer | line | kind | problem |", "| --- | --- | --- | --- |", *rows]
    else:
        summary.append("Every figure is in a source its sentence cites.")
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write("\n".join(summary) + "\n")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"problems={total}\n")

    return 1 if total and flag("FC_FAIL") else 0


if __name__ == "__main__":
    sys.exit(main())
