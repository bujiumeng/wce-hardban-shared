#!/usr/bin/env python3
"""把 ntfy 公共主题里的 WCEHB 上报行汇总进 reports/YYYYMMDD.txt。"""
# trigger: 2026-12-03 18:07
import datetime
import json
import os
import re
import urllib.request

NTFY = "https://ntfy.sh/wcehb-e864b9725e8f4d9d/json?poll=1&since=24h"


def fetch():
    req = urllib.request.Request(NTFY, headers={"User-Agent": "wcehb-collector"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "ignore")


def main():
    try:
        raw = fetch()
    except Exception as e:
        print("fetch failed:", e)
        return

    lines = []
    for chunk in raw.splitlines():
        chunk = chunk.strip()
        if not chunk:
            continue
        try:
            obj = json.loads(chunk)
        except Exception:
            continue
        if obj.get("event") != "message":
            continue
        m = (obj.get("message") or "").strip()
        if re.match(r"^WCEHB\|v[12]\|", m):
            lines.append(m)

    os.makedirs("reports", exist_ok=True)
    day = datetime.datetime.utcnow().strftime("%Y%m%d")
    path = "reports/%s.txt" % day
    old = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="ignore") as f:
            old = [l.strip() for l in f.read().splitlines() if l.strip()]

    seen = set(old)
    added = []
    for l in lines:
        if l in seen:
            continue
        seen.add(l)
        added.append(l)

    if added:
        with open(path, "a", encoding="utf-8") as f:
            for l in added:
                f.write(l + "\n")
    print("fetched %d, added %d" % (len(lines), len(added)))


if __name__ == "__main__":
    main()
