import html as html_lib
import json
import re
import urllib.request
from datetime import datetime, timezone

UA = "Mozilla/5.0 (compatible; TohokuLiveMonitor/1.0)"
PREFS = ["aomori", "iwate", "akita", "miyagi", "yamagata"]

PATTERN = re.compile(
    r'<a[^>]+href=["\']([^"\']*?/cam/\?id=[^"\']+)["\'][^>]*>.*?<img[^>]+>',
    re.DOTALL | re.IGNORECASE,
)


def parse_page(raw_html: str) -> list[dict]:
    cams = []
    seen = set()
    for m in PATTERN.finditer(raw_html):
        block = m.group(0)
        href = html_lib.unescape(m.group(1))
        src_m = re.search(r'(?:data-src|src)=["\']([^"\']+)["\']', block, re.IGNORECASE)
        alt_m = re.search(r'alt=["\']([^"\']*)["\']', block, re.IGNORECASE)
        if not src_m:
            continue
        vid_m = re.search(r'/vi/([A-Za-z0-9_-]{11})/', src_m.group(1))
        if not vid_m:
            continue
        vid = vid_m.group(1)
        if vid in seen:
            continue
        seen.add(vid)
        name = html_lib.unescape(alt_m.group(1) if alt_m else "").replace("即時影像", "").strip()
        tw_url = "https://tw.live" + href if href.startswith("/") else href
        cams.append(
            {
                "name": name,
                "ytId": vid,
                "twUrl": tw_url,
                "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            }
        )
    return cams


def main():
    result = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "cameras": {},
    }
    for pref in PREFS:
        url = f"https://tw.live/japan/{pref}/"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        cams = parse_page(raw)
        result["cameras"][pref] = cams
        print(f"{pref}: {len(cams)} cams")

    with open("cams.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
