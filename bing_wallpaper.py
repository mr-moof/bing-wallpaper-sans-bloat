"""Set the Bing image of the day as the desktop wallpaper, then exit.

Run once a day by the scheduled task "Bing Daily Wallpaper" (07:00, or at the
next wake/logon if missed). Replaces the Microsoft Bing Wallpaper app.
Standard library only. Exits 1 on failure so Task Scheduler can retry.
"""

import ctypes
import datetime as dt
import json
import os
import sys
import urllib.request

FEED = "https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=en-US"
DATA_DIR = os.path.join(os.environ["LOCALAPPDATA"], "BingDailyWallpaper")
KEEP_IMAGES = 14


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    image = json.loads(fetch(FEED))["images"][0]
    name = image["urlbase"].split("OHR.", 1)[-1]
    path = os.path.join(DATA_DIR, f"bing_{image['startdate']}_{name}.jpg")

    if not os.path.exists(path):
        data = fetch("https://www.bing.com" + image["urlbase"] + "_UHD.jpg")
        if data[:3] != b"\xff\xd8\xff" or not data.endswith(b"\xff\xd9") or len(data) < 100_000:
            raise ValueError(f"not a complete JPEG ({len(data)} bytes)")
        with open(path + ".part", "wb") as f:
            f.write(data)
        os.replace(path + ".part", path)

    # SPI_SETDESKWALLPAPER, persist to profile and broadcast the change
    if not ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, path, 0x01 | 0x02):
        raise OSError("SystemParametersInfoW failed")

    old = sorted(n for n in os.listdir(DATA_DIR) if n.startswith("bing_") and n.endswith(".jpg"))
    for n in old[:-KEEP_IMAGES]:
        try:
            os.remove(os.path.join(DATA_DIR, n))
        except OSError:
            pass  # best effort; the wallpaper is already set


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        with open(os.path.join(DATA_DIR, "error.log"), "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M} {type(exc).__name__}: {exc}\n")
        sys.exit(1)
