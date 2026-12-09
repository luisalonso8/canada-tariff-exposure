"""Download the official source documents listed in sources/sources.csv.

Files go to sources/files/. A log with the retrieval date and a SHA-256
checksum is kept in sources/download_log.csv. Files already present are not
downloaded again unless --refresh is passed.
"""
import csv
import hashlib
import sys
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

SOURCES = Path("sources/sources.csv")
LOG = Path("sources/download_log.csv")
FOLDER = Path("sources/files")
LOG_FIELDS = ["id", "url", "file", "retrieved", "sha256"]


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (research project)"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def read_log() -> dict:
    if not LOG.exists():
        return {}
    with LOG.open(encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def main(refresh: bool = False) -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    log = read_log()
    with SOURCES.open(encoding="utf-8") as f:
        sources = list(csv.DictReader(f))

    for row in sources:
        doc_id, url = row["id"], row["url"].strip()
        if not url:
            print(f"skip {doc_id}: no URL yet")
            continue
        suffix = Path(url.split("?")[0]).suffix or ".html"
        path = FOLDER / f"{doc_id}{suffix}"

        if path.exists() and not refresh:
            data = path.read_bytes()
            retrieved = log.get(doc_id, {}).get("retrieved", "manual")
            print(f"kept {doc_id}")
        else:
            try:
                data = fetch(url)
            except Exception as error:
                print(f"FAILED {doc_id}: {error}. Save it by hand as {path} and rerun.")
                continue
            path.write_bytes(data)
            retrieved = date.today().isoformat()
            print(f"downloaded {doc_id}")

        log[doc_id] = {
            "id": doc_id,
            "url": url,
            "file": str(path),
            "retrieved": retrieved,
            "sha256": hashlib.sha256(data).hexdigest(),
        }

    with LOG.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        writer.writeheader()
        writer.writerows(log.values())


if __name__ == "__main__":
    main(refresh="--refresh" in sys.argv)
