import csv
from io import BytesIO, StringIO
from pathlib import Path

from openpyxl import load_workbook


def load_rows(input_path, sheet_name=""):
    path = Path(input_path).expanduser()
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return _load_csv_rows(path)
    if suffix in {".xlsx", ".xlsm", ".xltx", ".xltm"}:
        return _load_excel_rows(path, sheet_name)
    raise ValueError(f"Unsupported file type: {path.suffix}")


def load_rows_from_bytes(filename, file_bytes, sheet_name=""):
    suffix = Path(filename).suffix.lower()

    if suffix == ".csv":
        return _load_csv_rows_from_bytes(file_bytes)
    if suffix in {".xlsx", ".xlsm", ".xltx", ".xltm"}:
        return _load_excel_rows_from_bytes(file_bytes, sheet_name)
    raise ValueError(f"Unsupported file type: {suffix}")


def filter_rows_by_sku(rows, sku):
    target = _clean(sku).lower()
    matched = [row for row in rows if _clean(row.get("sku")).lower() == target]
    return matched


def _load_csv_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [_normalize_row(row) for row in reader if any(_clean(value) for value in row.values())]


def _load_csv_rows_from_bytes(file_bytes):
    text_stream = StringIO(file_bytes.decode("utf-8-sig"))
    reader = csv.DictReader(text_stream)
    return [_normalize_row(row) for row in reader if any(_clean(value) for value in row.values())]


def _load_excel_rows(path, sheet_name):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        return _extract_excel_rows(workbook, sheet_name)
    finally:
        workbook.close()


def _load_excel_rows_from_bytes(file_bytes, sheet_name):
    workbook = load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
    try:
        return _extract_excel_rows(workbook, sheet_name)
    finally:
        workbook.close()


def _extract_excel_rows(workbook, sheet_name):
    worksheet = workbook[sheet_name] if sheet_name else workbook[workbook.sheetnames[0]]
    rows = list(worksheet.iter_rows(values_only=True))
    if not rows:
        return []

    headers = [str(value).strip() if value is not None else "" for value in rows[0]]
    data_rows = []
    for row in rows[1:]:
        record = {headers[index]: row[index] if index < len(row) else "" for index in range(len(headers))}
        if any(_clean(value) for value in record.values()):
            data_rows.append(_normalize_row(record))
    return data_rows


def _normalize_row(row):
    return {
        "sku": _first_value(row, ["SKU Id", "SKU", "Sku", "sku"]),
        "fsn": _first_value(row, ["FSN", "Fsn"]),
        "asin": _first_value(row, ["ASIN", "Amazon ASIN"]),
        "amazon_url": _normalize_url(_first_value(row, ["Amazon", "Amazon URL", "Amazon Link"])),
        "flipkart_url": _normalize_url(_first_value(row, ["Flipkart", "Flipkart URL", "Flipkart Link"])),
        "title": _first_value(row, ["Product Name", "Title", "Name"]),
    }


def _first_value(row, keys):
    for key in keys:
        if key in row and _clean(row.get(key)):
            return _clean(row.get(key))
    return ""


def _normalize_url(value):
    cleaned = _clean(value)
    if not cleaned:
        return ""
    if cleaned.lower().startswith(("http://", "https://")):
        return cleaned
    return f"https://{cleaned.lstrip('/')}"


def _clean(value):
    return str(value or "").strip()
