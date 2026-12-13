import os, re, time, random
from curl_cffi import requests as cr

PAGE = "https://www.district.in/movies/pvr-cinemas-in-chennai"
NTFY = "https://ntfy.sh/" + os.environ.get("NTFY_TOPIC", "xb-mall-booking")
TEST = os.environ.get("TEST", "") == "true"          # test mode matches "palazzo"
KEYWORD = re.compile(r"palazzo" if TEST else r"\bxb\b|xb\s*mall", re.I)
SCRAPER_KEY = os.environ.get("SCRAPER_KEY", "")      # optional paid fallback
RUN_SECONDS = 24 * 60                                # one run covers ~24 min
INTERVAL = 45                                        # seconds between checks


def ping(title, msg, prio="default"):
    try:
        cr.post(NTFY, data=msg.encode(), timeout=15,
                headers={"Title": title, "Priority": prio, "Click": PAGE})
    except Exception as e:
        print("ntfy fail", e)


def fetch():
    last = None
    for imp in ("chrome", "safari"):
        try:
            r = cr.get(PAGE, impersonate=imp, timeout=25,
                       headers={"Accept-Language": "en-IN,en;q=0.9"})
            if r.status_code == 200:
                return r.text
            last = "status %d" % r.status_code
        except Exception as e:
            last = str(e)
    if SCRAPER_KEY:
        r = cr.get("https://api.scraperapi.com/", timeout=60,
                   params={"api_key": SCRAPER_KEY, "url": PAGE})
        if r.status_code == 200:
            return r.text
        last = "scraperapi %d" % r.status_code
    raise Exception(last)


if TEST:
    ping("Watcher TEST started", "Test mode: matching 'palazzo'.")

end = time.time() + RUN_SECONDS
fails, warned = 0, False
while time.time() < end:
    try:
        html = fetch()
        fails = 0
        if KEYWORD.search(html):
            ping("XB MALL IS LISTED", "PVR XB is on District. Book now!", "urgent")
            print("FOUND")
            break
        print(time.strftime("%H:%M:%S"), "not yet")
    except Exception as e:
        fails += 1
        print("err", e)
        if fails >= 5 and not warned:
            ping("Watcher blind", "District blocking: %s" % e, "high")
            warned = True
    time.sleep(INTERVAL + random.randint(0, 10))
