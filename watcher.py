import requests
from playwright.sync_api import sync_playwright

URL = "https://www.district.in/movies/pvr-cinemas-in-chennai"
NTFY_TOPIC = "xb-mall-booking"  # Keep your exact ntfy topic here

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        viewport={"width": 1280, "height": 800},
    )
    page = context.new_page()
    response = page.goto(URL, wait_until="networkidle", timeout=45000)
    page.wait_for_timeout(3000)

    status = response.status if response else 0
    text = page.inner_text("body").lower()
    print(f"HTTP Status: {status}, Text Length: {len(text)}")

    if "satyam" in text or "marina" in text:
        print("Confirmed: Chennai PVR theatre list loaded cleanly.")

    if any(k in text for k in ["xb mall", "pvr: xb", "pvr xb"]):
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data="XB Mall is now listed on District Chennai PVR! Tap to book.".encode("utf-8"),
            headers={
                "Title": "PVR XB Mall Bookings Live!",
                "Priority": "urgent",
                "Tags": "tada,movie_camera",
                "Click": URL,
            },
            timeout=10,
        )
        print("ALERT SENT!")
    else:
        print("Not live yet.")

    browser.close()
