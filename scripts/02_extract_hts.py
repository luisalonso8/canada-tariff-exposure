"""Extract HTS codes from a downloaded proclamation PDF, by section.

Codes are read from Annex I only. Where Annex I is split into parts, each part
is classified by its heading text, not by its letter:
  "New Products Covered..."       -> added
  "Products No Longer Covered..." -> removed
Documents without parts get the section "listed".

Usage: python scripts/02_extract_hts.py proc-11047
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

CODE = re.compile(r"\b(\d{4}\.\d{2}\.\d{2}(?:\.?\d{2})?)\b")
PART = re.compile(r"^Part\s+[AB]\.\s*[–-]\s*(.+)$")


def classify(title: str) -> str:
    title = title.lower()
    if "no longer" in title:
        return "removed"
    if "new products" in title:
        return "added"
    return "listed"


def main(doc_id: str) -> None:
    path = Path("sources/files") / f"{doc_id}.pdf"
    text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    lines = [line.strip() for line in text.splitlines()]

    start = next((i for i, s in enumerate(lines) if s.lower() == "annex i"), None)
    end = next((i for i, s in enumerate(lines) if s.lower() == "annex ii"), None)
    if start is None or end is None:
        print(f"WARNING {doc_id}: could not find the Annex I / Annex II headings")
        start, end = start or 0, end or len(lines)

    section = "listed"
    found = set()
    for line in lines[start + 1 : end]:
        match = PART.match(line)
        if match:
            section = classify(match.group(1))
            continue
        for code in CODE.findall(line):
            if not code.startswith("99"):
                found.add((section, code))

    rows = sorted(found)
    out = Path("data/processed") / f"hts_codes_{doc_id}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["doc_id", "section", "hts_code"])
        writer.writerows((doc_id, s, c) for s, c in rows)
    counts = dict(Counter(s for s, _ in rows))
    print(f"{doc_id}: {counts} -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
