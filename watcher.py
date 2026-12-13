import os
import requests
import xml.etree.ElementTree as ET

NTFY_TOPIC = "xb-mall-opening"
KEYWORDS = ["xb mall", "xb-mall", "xb esthell", "xb-esthell", "pvr: xb", "pvr xb"]
PROOF_FILE = "verified.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "*/*",
}

def push(title: str, msg: str, link: str):
    r = requests.post(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=msg.encode("utf-8"),
        headers={
            "Title": title,
            "Priority": "urgent",
            "Tags": "tada,movie_camera",
            "Click": link,
        },
        timeout=10,
    )
    print(f"Push sent -> HTTP {r.status_code}")

def search_bms(query: str) -> str:
    url = f"https://in.bookmyshow.com/quickbook-search.bms?q={requests.utils.quote(query)}&ct=CHEN"
    r = requests.get(url, headers=HEADERS, timeout=15)
    print(f"BMS Search ({query}) -> HTTP {r.status_code}")
    return r.text.lower() if r.status_code == 200 else ""

def check_indexed_pages():
    queries = [
        ("BookMyShow", 'site:in.bookmyshow.com/cinemas/chennai "xb"'),
        ("District", 'site:district.in/movies "xb" chennai'),
    ]
    for label, q in queries:
        rss = f"https://news.google.com/rss/search?q={requests.utils.quote(q)}&hl=en-IN&gl=IN&ceid=IN:en"
        r = requests.get(rss, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            root = ET.fromstring(r.text)
            for item in root.findall(".//item"):
                title = (item.findtext("title") or "").lower()
                link = item.findtext("link") or ""
                if any(k in title for k in KEYWORDS):
                    return label, link
    return None

# 1. One-time automatic self-test against an existing Velachery theatre ("grand mall")
if not os.path.exists(PROOF_FILE):
    sample = search_bms("grand mall")
    if "grand mall" in sample:
        push(
            "Watcher Verified & Active!",
            "Live BMS scraping + iPhone push confirmed via PVR Grand Mall. Now watching for XB Mall every 5 mins.",
            "https://in.bookmyshow.com/explore/cinemas-chennai",
        )
        with open(PROOF_FILE, "w") as f:
            f.write("ok")
        print("First-run proof complete and saved.")

# 2. Real check for XB Mall on BookMyShow + District
bms_text = search_bms("xb")
if any(k in bms_text for k in KEYWORDS):
    push(
        "BOOKINGS LIVE (BookMyShow)!",
        "PVR XB Mall is now live on BookMyShow! Tap to book.",
        "https://in.bookmyshow.com/explore/cinemas-chennai",
    )
    print("XB Mall FOUND on BMS!")
else:
    indexed = check_indexed_pages()
    if indexed:
        source, link = indexed
        push(
            f"BOOKINGS LIVE ({source})!",
            f"PVR XB Mall is now live on {source}! Tap to book.",
            link,
        )
        print(f"XB Mall FOUND on {source}!")
    else:
        print("XB Mall not live yet.")
