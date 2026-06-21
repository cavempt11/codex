# Temu JP Analyzer

A Python workflow for scanning Temu Japan product data, filtering lightweight high-potential items, and generating AI-assisted product-selection reports.

## Features

- Fetches Temu JP keyword data from a configurable third-party data API.
- Normalizes provider fields such as `item_name` and `sales_7d` into an internal schema.
- Filters by rating, item weight, and weekly sales.
- Deduplicates products across multiple keywords.
- Sends filtered products to an LLM for structured Markdown analysis.
- Automatically slices large product lists before LLM analysis.
- Saves reports under `reports/` using the current date.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Export the required variables before running:

```bash
export TEMU_API_KEY="your_temu_or_thirdparty_api_key"
export TEMU_API_URL="https://api.data-provider.com/v1/temu/market/search"
export OPENAI_API_KEY="your_openai_api_key"
export OPENAI_MODEL="gpt-4o"
```

## Run

```bash
python -m temu_jp_analyzer.main
```

The final Markdown report is written to:

```text
reports/temu_jp_report_YYYY-MM-DD.md
```
