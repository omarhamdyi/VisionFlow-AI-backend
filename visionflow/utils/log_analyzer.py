from __future__ import annotations

from collections import Counter
from pathlib import Path


def parse_line(line: str) -> tuple[str, str]:
    """Extract (level, component) from a `timestamp | LEVEL | component | message` line."""
    parts = [part.strip() for part in line.split("|", maxsplit=3)]
    if len(parts) < 3:
        return "UNKNOWN", "unknown"

    level = parts[1].upper()
    component = parts[2]
    return level, component


def analyze_log(input_path: Path, output_path: Path) -> None:
    """Stream a log file line-by-line, summarize counts, and write ERROR lines with line numbers."""
    total_lines = 0
    counts_by_level: Counter[str] = Counter()
    errors_by_component: Counter[str] = Counter()

    with (
        input_path.open("r", encoding="utf-8") as infile,
        output_path.open("w", encoding="utf-8") as outfile,
    ):
        for line_no, line in enumerate(infile, start=1):
            total_lines += 1
            level, component = parse_line(line)
            counts_by_level[level] += 1

            if level == "ERROR":
                errors_by_component[component] += 1
                outfile.write(f"Line {line_no}: {line}")

    print(f"Total lines:         {total_lines}")
    print(f"Counts by level:     {dict(counts_by_level)}")
    print(f"Errors by component: {dict(errors_by_component)}")
    print(f"Error report saved:  {output_path}")


if __name__ == "__main__":
    analyze_log(Path("samples/pipeline.log"), Path("samples/error_report.log"))