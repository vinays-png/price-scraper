import argparse
import asyncio
from pathlib import Path

from src.exporter import write_results_csv
from src.file_reader import filter_rows_by_sku, load_rows
from src.scraper import scrape_all_rows

DEFAULT_INPUT = r"C:\Users\Vinay\Downloads\Cardio Ads Reporting - Current Portfolio.csv"
DEFAULT_OUTPUT = Path("output") / "price_results.csv"


def parse_args():
    parser = argparse.ArgumentParser(description="Fetch Amazon and Flipkart prices for Cardio SKUs.")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Path to source CSV or Excel file.")
    parser.add_argument("--sheet", default="", help="Optional sheet name for Excel files.")
    parser.add_argument("--sku", default="", help="Optional single SKU Id to process.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Path to output CSV file.")
    return parser.parse_args()


async def run():
    args = parse_args()
    rows = load_rows(args.input, args.sheet)
    if args.sku:
        rows = filter_rows_by_sku(rows, args.sku)
    if not rows:
        raise SystemExit("No matching SKU rows were found.")

    print(f"Loaded rows: {len(rows)}")
    print(f"Source file: {args.input}")
    print("Starting scrape...")

    results = await scrape_all_rows(rows)
    output_path = write_results_csv(results, args.output)

    print(f"Processed rows: {len(results)}")
    print(f"Output file: {output_path}")


if __name__ == "__main__":
    asyncio.run(run())
