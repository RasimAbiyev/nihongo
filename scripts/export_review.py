"""Export every lesson line that contains Japanese into a CSV for human review.

Usage: python scripts/export_review.py [output.csv]
Open the CSV in Excel or Google Sheets. Fill the 'verdict' column (OK / ERROR) and 'comment'.
"""
import csv
import re
import sys
from pathlib import Path

from nihongo import content

JA = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def clean(line):
    line = line.replace("**", "").replace("`", "")
    line = re.sub(r"^\s*[-|]\s*", "", line)  # list bullet or table edge
    return line.strip(" |")


def rows():
    for lid in content.lesson_ids():
        for no, line in enumerate(content.lesson_text(lid).splitlines(), 1):
            if line.startswith("#") or set(line.strip()) <= set("|-: "):
                continue
            if JA.search(line):
                yield lid, no, clean(line)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "review/lessons_review.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with out.open("w", newline="", encoding="utf-8-sig") as f:  # BOM so Excel reads UTF-8
        w = csv.writer(f)
        w.writerow(["lesson", "line", "text", "verdict (OK/ERROR)", "comment"])
        for lid, no, text in rows():
            w.writerow([lid, no, text, "", ""])
            n += 1
    print(f"Wrote {n} lines to {out}")


if __name__ == "__main__":
    main()
