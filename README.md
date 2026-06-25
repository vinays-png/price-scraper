# SKU Price Checker Python

Python version of the local price extractor for your Cardio portfolio file.

## What It Does

- reads your source file from CSV or Excel
- supports the Cardio columns `SKU Id`, `FSN`, `ASIN`, `Amazon`, and `Flipkart`
- fetches visible prices from Amazon and Flipkart
- writes a new CSV with price results and scrape notes

## Default Input File

`C:\Users\Vinay\Downloads\Cardio Ads Reporting - Current Portfolio.csv`

## Output File

By default the script writes:

`output\price_results.csv`

## Project Files

- `main.py`: command-line entry point
- `src/file_reader.py`: CSV and Excel loading
- `src/scraper.py`: Playwright scraping logic
- `src/exporter.py`: CSV export

## Install Python

If Python is not installed yet, install Python 3.12 or later from [python.org](https://www.python.org/downloads/windows/).

During installation:

- enable `Add python.exe to PATH`

## Setup

Open a terminal in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
```

## Run

Run for all rows in the default Cardio file:

```powershell
python main.py
```

Run for one SKU only:

```powershell
python main.py --sku SmartRowAeroGlide
```

Run with a custom input file:

```powershell
python main.py --input "C:\path\to\file.csv"
```

## Output Columns

The output file includes:

- source SKU fields
- resolved Amazon URL and Flipkart URL
- Amazon title and price
- Flipkart title and price
- status and notes
- checked timestamp

## Notes

- Direct URLs are more reliable than marketplace search.
- Amazon and Flipkart can block or challenge scraping.
- This project is designed for local use.
