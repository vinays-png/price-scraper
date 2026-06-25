from datetime import datetime, timezone

from playwright.async_api import async_playwright


async def scrape_all_rows(rows):
    return await scrape_all_rows_with_progress(rows)


async def scrape_all_rows_with_progress(rows, progress_callback=None):
    results = []
    total = len(rows)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1440, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        )

        try:
            for index, row in enumerate(rows, start=1):
                sku = row.get("sku", "") or f"row-{index}"
                _notify_progress(progress_callback, {
                    "type": "row_start",
                    "index": index,
                    "total": total,
                    "sku": sku,
                })
                print(f"[{index}/{total}] Starting SKU: {sku}", flush=True)
                page = await context.new_page()
                try:
                    amazon = await scrape_amazon(page, row)
                    _notify_progress(progress_callback, {
                        "type": "marketplace",
                        "marketplace": "amazon",
                        "index": index,
                        "total": total,
                        "sku": sku,
                        "status": amazon["status"],
                        "price": amazon["price"],
                    })
                    print(
                        f"[{index}/{total}] Amazon: {amazon['status']} | price={_display_price(amazon['price'])}",
                        flush=True,
                    )
                    flipkart = await scrape_flipkart(page, row)
                    _notify_progress(progress_callback, {
                        "type": "marketplace",
                        "marketplace": "flipkart",
                        "index": index,
                        "total": total,
                        "sku": sku,
                        "status": flipkart["status"],
                        "price": flipkart["price"],
                    })
                    print(
                        f"[{index}/{total}] Flipkart: {flipkart['status']} | price={_display_price(flipkart['price'])}",
                        flush=True,
                    )
                finally:
                    await page.close()

                results.append(
                    {
                        "sku": row.get("sku", ""),
                        "fsn": row.get("fsn", ""),
                        "asin": row.get("asin", ""),
                        "source_title": row.get("title", ""),
                        "amazon_url": amazon["url"],
                        "amazon_title": amazon["title"],
                        "amazon_price": amazon["price"],
                        "amazon_status": amazon["status"],
                        "amazon_notes": amazon["notes"],
                        "flipkart_url": flipkart["url"],
                        "flipkart_title": flipkart["title"],
                        "flipkart_price": flipkart["price"],
                        "flipkart_status": flipkart["status"],
                        "flipkart_notes": flipkart["notes"],
                        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
                    }
                )
                _notify_progress(progress_callback, {
                    "type": "row_complete",
                    "index": index,
                    "total": total,
                    "sku": sku,
                })
                print(f"[{index}/{total}] Finished SKU: {sku}", flush=True)
        finally:
            await context.close()
            await browser.close()

    _notify_progress(progress_callback, {
        "type": "complete",
        "total": total,
    })
    return results


async def scrape_amazon(page, row):
    target_url = row.get("amazon_url") or _build_amazon_url_from_asin(row.get("asin", ""))
    if not target_url:
        return _empty_result("No Amazon URL or ASIN found.")

    try:
        await page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(2000)
        title = await _text_content(page, ["#productTitle", "title"])
        price_text = await _text_content(
            page,
            [".a-price .a-offscreen", "#corePriceDisplay_desktop_feature_div .a-offscreen"],
        )
        return {
            "url": page.url,
            "title": title,
            "price": _extract_price(price_text),
            "status": "success" if title or price_text else "partial",
            "notes": "Price captured from product page." if price_text else "Opened Amazon page but visible price was not found.",
        }
    except Exception as error:
        return _empty_result(f"Amazon scrape failed: {error}", url=target_url, status="error")


async def scrape_flipkart(page, row):
    target_url = row.get("flipkart_url", "")
    if not target_url:
        return _empty_result("No Flipkart URL found.")

    try:
        await page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(2000)
        extracted = await page.evaluate(
            """
            () => {
                const clean = (value) => String(value || "").replace(/\\s+/g, " ").trim();
                const getMeta = (selector, attr = "content") => clean(document.querySelector(selector)?.getAttribute(attr));
                const getText = (selector) => clean(document.querySelector(selector)?.textContent);
                const bodyText = clean(document.body?.innerText || "");

                const jsonLdPrices = Array.from(document.querySelectorAll('script[type="application/ld+json"]'))
                    .map((node) => node.textContent || "")
                    .map((text) => {
                        try {
                            return JSON.parse(text);
                        } catch (error) {
                            return null;
                        }
                    })
                    .flatMap((value) => Array.isArray(value) ? value : [value])
                    .map((item) => {
                        if (!item || typeof item !== "object") return "";
                        const offers = item.offers;
                        if (Array.isArray(offers)) {
                            return offers.map((offer) => offer && offer.price).find(Boolean) || "";
                        }
                        return offers && offers.price ? offers.price : "";
                    })
                    .filter(Boolean);

                return {
                    title:
                        getText("span.B_NuCI") ||
                        getMeta('meta[property="og:title"]') ||
                        getText("title"),
                    priceText:
                        getText("div.Nx9bqj.CxhGGd") ||
                        getText("div._30jeq3") ||
                        getMeta('meta[property="product:price:amount"]') ||
                        getMeta('meta[name="twitter:data1"]') ||
                        jsonLdPrices[0] ||
                        bodyText,
                    bodyText,
                    pageTitle: getText("title")
                };
            }
            """
        )
        title = extracted.get("title", "")
        price_value = _extract_price(extracted.get("priceText", ""))
        challenge_detected = _looks_like_flipkart_challenge(extracted.get("pageTitle", ""), extracted.get("bodyText", ""))
        return {
            "url": page.url,
            "title": title,
            "price": price_value,
            "status": "blocked" if challenge_detected else ("success" if title or price_value != "" else "partial"),
            "notes": (
                "Flipkart appears to have shown a challenge or blocked automated access."
                if challenge_detected
                else ("Price captured from product page." if price_value != "" else "Opened Flipkart page but visible price was not found.")
            ),
        }
    except Exception as error:
        return _empty_result(f"Flipkart scrape failed: {error}", url=target_url, status="error")


async def _text_content(page, selectors):
    for selector in selectors:
        locator = page.locator(selector).first
        try:
            if await locator.count() > 0:
                text = (await locator.text_content()) or ""
                text = " ".join(text.split())
                if text:
                    return text
        except Exception:
            continue
    return ""


def _extract_price(text):
    cleaned = "".join(character for character in str(text or "") if character.isdigit() or character == ".")
    try:
        return float(cleaned) if cleaned else ""
    except ValueError:
        return ""


def _build_amazon_url_from_asin(asin):
    asin = str(asin or "").strip()
    return f"https://www.amazon.in/dp/{asin}" if asin else ""


def _empty_result(notes, url="", status="missing"):
    return {
        "url": url,
        "title": "",
        "price": "",
        "status": status,
        "notes": notes,
    }


def _display_price(value):
    return value if value != "" else "NA"


def _looks_like_flipkart_challenge(page_title, body_text):
    combined = f"{page_title} {body_text}".lower()
    markers = [
        "access denied",
        "captcha",
        "enter the characters",
        "sorry for the inconvenience",
        "security check",
        "restricted access",
    ]
    return any(marker in combined for marker in markers)


def _notify_progress(progress_callback, payload):
    if callable(progress_callback):
        progress_callback(payload)
