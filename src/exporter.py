import csv
from pathlib import Path


def write_results_csv(results, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "sku",
        "fsn",
        "asin",
        "source_title",
        "amazon_url",
        "amazon_title",
        "amazon_price",
        "amazon_status",
        "amazon_notes",
        "flipkart_url",
        "flipkart_title",
        "flipkart_price",
        "flipkart_status",
        "flipkart_notes",
        "checked_at_utc",
    ]

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    return path.resolve()
