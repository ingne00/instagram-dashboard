"""Copy 0deerr0 (Toon Minute) reel numbers from the 영상 tab's collection into data/deer.csv.

Source: G:\\works\\painted-origins-stats\\data\\metrics.csv (channel=toonminute, platform=instagram, daily 09:00).
For each reel, use the first daily snapshot taken 48 h or more after posting; if none yet, use the
latest snapshot and mark it MEASURING. Same columns as data/metrics.csv.
"""
import csv
from datetime import datetime

SRC = r"G:\works\painted-origins-stats\data\metrics.csv"
OUT = r"G:\works\instagram-dashboard\data\deer.csv"
# Post times from 영상\toonminute\인수인계.md (approximate to the hour for TM01/TM03).
POSTS = {
    "Dg5Jd0JTiCk": ("TM01", "2026-12-14 00:30"),
    "Dg7XFKozjXS": ("TM02", "2026-12-14 20:30"),
    "Dg-EtOkzHNx": ("TM03", "2026-12-15 00:30"),
}
BAR_PLAYS, BAR_RATE = 300, 2.0

snaps = {}
with open(SRC, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["channel"] == "toonminute" and r["platform"] == "instagram" and r["ep"] in POSTS:
            snaps.setdefault(r["ep"], []).append(r)

rows = []
for code, (tid, posted) in POSTS.items():
    if code not in snaps:
        continue
    p = datetime.strptime(posted, "%Y-%m-%d %H:%M")
    ss = sorted(snaps[code], key=lambda r: r["date"])
    aged = [(r, (datetime.strptime(r["date"] + " 09:00", "%Y-%m-%d %H:%M") - p).total_seconds() / 3600) for r in ss]
    due = [(r, h) for r, h in aged if h >= 48]
    r, h = due[0] if due else aged[-1]
    plays = int(r["views"]) if r["views"] else None
    likes = int(r["likes"]) if r["likes"] else 0
    rate = round(100 * likes / plays, 1) if plays else ""
    if not due:
        result = "MEASURING"
    else:
        result = "PASS" if plays and plays >= BAR_PLAYS and rate >= BAR_RATE else "FAIL"
    rows.append({"measured": r["date"] + " 09:00", "age_h": round(h), "account": "0deerr0", "id": tid,
                 "plays": plays if plays is not None else "NA", "likes": likes, "like_rate": rate,
                 "result": result, "posted": posted, "url": f"https://www.instagram.com/0deerr0/reel/{code}/"})

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["measured", "age_h", "account", "id", "plays", "likes", "like_rate", "result", "posted", "url"],
                       quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(rows)
print(f"deer.csv: {len(rows)} reels")
for r in rows:
    print(r["id"], r["plays"], r["likes"], r["result"], r["age_h"])
