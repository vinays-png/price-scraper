# SKU Price Checker Python

Python price extractor with both:

- a CLI script for direct runs
- a Streamlit upload app for team-friendly CSV and Excel use

## What It Does

- reads your source file from CSV or Excel
- supports the Cardio columns `SKU Id`, `FSN`, `ASIN`, `Amazon`, and `Flipkart`
- fetches visible prices from Amazon and Flipkart
- lets users upload CSV or Excel files from a browser
- exports result files as CSV or Excel

## Default Input File

`C:\Users\Vinay\Downloads\Cardio Ads Reporting - Current Portfolio.csv`

## Output File

By default the script writes:

`output\price_results.csv`

## Project Files

- `app.py`: Streamlit upload app
- `main.py`: command-line entry point
- `src/file_reader.py`: CSV and Excel loading
- `src/scraper.py`: Playwright scraping logic
- `src/exporter.py`: CSV and Excel export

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

## Run The Upload App

Start the browser app:

```powershell
python -m streamlit run app.py
```

Then open the local URL shown by Streamlit, usually:

`http://localhost:8501`

App flow:

1. Upload `.csv` or `.xlsx`
2. Optionally enter a sheet name for Excel
3. Optionally filter to one SKU
4. Run the scrape
5. Download the result as CSV or Excel

## Run The CLI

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
