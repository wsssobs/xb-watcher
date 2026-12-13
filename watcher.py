import os
import sys
import requests

URL = "https://www.district.in/movies/pvr-cinemas-in-chennai"
NTFY_TOPIC = "xb-mall-booking"

headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
}

resp = requests.get(URL, headers=headers, timeout=20)
text = resp.text.lower()

print(f"HTTP Status: {resp.status_code}, Page Length: {len(text)}")

if resp.status_code == 200 and any(k in text for k in ["xb mall", "pvr: xb", "pvr xb"]):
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
