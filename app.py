import asyncio
from datetime import datetime

import pandas as pd
import streamlit as st

from src.exporter import results_to_csv_bytes, results_to_excel_bytes
from src.file_reader import filter_rows_by_sku, load_rows_from_bytes
from src.scraper import scrape_all_rows_with_progress


st.set_page_config(page_title="Price Scraper", page_icon="📈", layout="wide")

st.title("Price Scraper")
st.write("Upload a CSV or Excel file, run the scraper, and download the output with Amazon and Flipkart prices.")

with st.sidebar:
    st.header("Input")
    uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xlsm", "xltx", "xltm"])
    sheet_name = st.text_input("Sheet name", placeholder="Optional for Excel")
    sku_filter = st.text_input("Single SKU filter", placeholder="Optional")
    st.caption("Supported columns: SKU Id, SKU, FSN, ASIN, Amazon, Flipkart, Product Name, Title.")

run_clicked = st.button("Run Price Check", type="primary", use_container_width=True)

status_placeholder = st.empty()
progress_bar = st.progress(0, text="Waiting for upload")
preview_placeholder = st.empty()


def handle_progress(event):
    event_type = event.get("type")
    index = int(event.get("index", 0))
    total = max(int(event.get("total", 1)), 1)
    percent = min(index / total, 1.0) if total else 0.0
    sku = event.get("sku", "")

    if event_type == "row_start":
        progress_bar.progress(percent, text=f"[{index}/{total}] Starting {sku}")
        status_placeholder.info(f"Processing SKU `{sku}`")
    elif event_type == "marketplace":
        marketplace = event.get("marketplace", "").title()
        status = event.get("status", "")
        price = event.get("price", "")
        display_price = price if price != "" else "NA"
        status_placeholder.info(f"{marketplace} for `{sku}`: {status} | price={display_price}")
    elif event_type == "row_complete":
        progress_bar.progress(percent, text=f"[{index}/{total}] Finished {sku}")
    elif event_type == "complete":
        progress_bar.progress(1.0, text="Completed")


if run_clicked:
    if uploaded_file is None:
        st.error("Upload a CSV or Excel file first.")
    else:
        try:
            file_bytes = uploaded_file.getvalue()
            rows = load_rows_from_bytes(uploaded_file.name, file_bytes, sheet_name.strip())
            if sku_filter.strip():
                rows = filter_rows_by_sku(rows, sku_filter.strip())
            if not rows:
                st.error("No matching rows were found in the uploaded file.")
            else:
                st.info(f"Loaded {len(rows)} rows from `{uploaded_file.name}`.")
                with st.spinner("Fetching prices from Amazon and Flipkart..."):
                    results = asyncio.run(scrape_all_rows_with_progress(rows, progress_callback=handle_progress))

                results_df = pd.DataFrame(results)
                timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                csv_bytes = results_to_csv_bytes(results)
                excel_bytes = results_to_excel_bytes(results)

                status_placeholder.success(f"Finished {len(results)} rows.")

                col1, col2, col3 = st.columns(3)
                col1.metric("Rows Processed", len(results))
                col2.metric("Amazon Success", int((results_df["amazon_status"] == "success").sum()))
                col3.metric("Flipkart Success", int((results_df["flipkart_status"] == "success").sum()))

                st.subheader("Preview")
                preview_placeholder.dataframe(results_df, use_container_width=True)

                download_col1, download_col2 = st.columns(2)
                download_col1.download_button(
                    "Download CSV",
                    data=csv_bytes,
                    file_name=f"price-results-{timestamp}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
                download_col2.download_button(
                    "Download Excel",
                    data=excel_bytes,
                    file_name=f"price-results-{timestamp}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
        except Exception as error:
            progress_bar.progress(0, text="Run failed")
            status_placeholder.error(str(error))
