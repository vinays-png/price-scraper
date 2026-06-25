import csv
from io import StringIO
from pathlib import Path

from openpyxl import Workbook

FIELDNAMES = [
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


def write_results_csv(results, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(results)

    return path.resolve()


def results_to_csv_bytes(results):
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDNAMES)
    writer.writeheader()
    writer.writerows(results)
    return buffer.getvalue().encode("utf-8")


def results_to_excel_bytes(results):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Price Results"
    sheet.append(FIELDNAMES)
    for row in results:
        sheet.append([row.get(field, "") for field in FIELDNAMES])

    from io import BytesIO
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    return output.getvalue()
