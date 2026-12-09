"""Extract HTS codes from a downloaded proclamation PDF.

Usage: python scripts/02_extract_hts.py proc-11047
"""
import csv
import re
import sys
from pathlib import Path

from pypdf import PdfReader

CODE = re.compile(r"\b(\d{4}\.\d{2}\.\d{2}(?:\.\d{2})?)\b")


def main(doc_id: str) -> None:
    path = Path("sources/files") / f"{doc_id}.pdf"
    text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    # Chapter 99 codes (9903...) are the new tariff headings, not products.
    codes = sorted({c for c in CODE.findall(text) if not c.startswith("99")})
    out = Path("data/processed") / f"hts_codes_{doc_id}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["doc_id", "hts_code"])
        writer.writerows((doc_id, c) for c in codes)
    print(f"{doc_id}: {len(codes)} unique codes -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
