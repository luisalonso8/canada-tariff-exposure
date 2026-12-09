# Canada Tariff Exposure

## Summary

This project maps how United States tariffs on Canadian goods reach each Canadian province. Definitions come first: every number on the map is meant to come with a plain explanation of what is counted, from which legal document, and from which date.

The first release covers the Section 338 measures of August to October 2026 on alcohol, dairy and vehicles. All sources are official government documents. Bank research is used only to find leads, never as a source.

Status: the data pipeline works. The dashboard is under construction.

## Features

- Official proclamations downloaded once, with a log of the date retrieved and a SHA-256 checksum for each file
- Product codes (Harmonized Tariff Schedule of the United States, HTS) extracted from each annex
- Product status by date: duty, import ban, or none
- Provincial exposure map (planned)
- Plain-language explanation for every measure shown on the map (planned)
- CUSMA (Canada-United States-Mexico Agreement) treatment shown as an explicit assumption, not hidden (planned)

## Dashboard

Planned, built with Python Shiny. The map will show provincial exports affected by each measure, with a panel explaining the definition, the legal source and the effective date.

Definitions used so far:

- **Duty:** the product is on the annex of a proclamation imposing an additional 50% duty, in force on that date.
- **Ban:** the product is excluded from importation into the United States for goods imported on or after the effective date.
- **None:** not covered on that date, including products removed by a later proclamation.
- Codes are matched by prefix. A listed 8-digit code covers its 10-digit sub-lines unless a later annex removes them.

Section 338 measures are not exempted for CUSMA-compliant goods. Other tariff measures are treated differently, so the exposure calculation will state its CUSMA assumption.

## AI chatbot

Planned for v1.1. It lets you ask the map questions in plain language. It translates the question into SQL over the project tables (text-to-SQL), so answers come from the data and not from a document index. Limits will be listed here when it exists.

## Demo

Coming once the app is deployed.

## Repository structure

```
scripts/        pipeline, run in order
  01_download_sources.py
  02_extract_hts.py
  03_build_product_status.py
  check_status.py
sources/        official documents and their metadata
  sources.csv
  download_log.csv
  files/
data/
  doc_dates.csv       effective date of each measure
  raw/
  processed/          HTS code lists and product_status.csv
app/            Shiny dashboard (planned)
outputs/
```

## Data pipeline

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python scripts/01_download_sources.py      # use --refresh to download again
uv run python scripts/02_extract_hts.py proc-11047
uv run python scripts/03_build_product_status.py
```

Run step 02 once per proclamation listed in `data/doc_dates.csv`. Step 03 writes `data/processed/product_status.csv` with one row per product, date and status.

Checks: extracted code counts were compared with the counts stated in the official documents, and the status table totals were checked by hand for each measure.

## Data sources

(paste the table from the script here)

Statistics Canada and Finance Canada sources will be added when the trade and counter-tariff data are included.

