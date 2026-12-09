"""Build the product-by-date status table (duty, ban, or none) per basis."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

DATES = ["2026-08-22", "2026-09-15", "2026-09-29", "2026-10-30"]


def load_events() -> list:
    events = []
    with open("data/doc_dates.csv", encoding="utf-8") as f:
        docs = list(csv.DictReader(f))
    for doc in docs:
        path = Path("data/processed") / f"hts_codes_{doc['doc_id']}.csv"
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if doc["kind"] == "import_ban":
                    status = "ban"
                elif row["section"] == "removed":
                    status = "none"
                else:
                    status = "duty"
                events.append({
                    "basis": doc["basis"], "code": row["hts_code"],
                    "date": doc["effective_date"], "status": status,
                    "doc_id": doc["doc_id"],
                })
    return events


def status_at(code: str, basis: str, date: str, events: list) -> str:
    best = None
    for e in events:
        if e["basis"] != basis or e["date"] > date or not code.startswith(e["code"]):
            continue
        key = (len(e["code"]), e["date"])
        if best is None or key > best[0]:
            best = (key, e["status"])
    return best[1] if best else "none"


def main() -> None:
    events = load_events()
    codes = defaultdict(set)
    for e in events:
        codes[e["basis"]].add(e["code"])

    rows, summary = [], Counter()
    for basis, basis_codes in sorted(codes.items()):
        for code in sorted(basis_codes):
            for date in DATES:
                status = status_at(code, basis, date, events)
                rows.append([basis, code, date, status])
                summary[(basis, date, status)] += 1

    out = Path("data/processed/product_status.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["basis", "hts_code", "date", "status"])
        writer.writerows(rows)
    for key in sorted(summary):
        print(*key, summary[key])
    print(f"-> {out}")


if __name__ == "__main__":
    main()
