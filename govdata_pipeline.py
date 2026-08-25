#!/usr/bin/env python3
"""Demo: public-data pipeline — Health Canada recalls -> clean CSV/JSON.
Portfolio piece for freelance data-gig listings. Zero dependencies (stdlib only)."""
import csv, json, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

FEEDS = [
    "https://recalls-rappels.canada.ca/en/feed/cfia-alerts-recalls",
    "https://recalls-rappels.canada.ca/en/feed/consumer-products-alerts-recalls",
    "https://recalls-rappels.canada.ca/en/feed/health-products-alerts-recalls",
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (portfolio demo)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = []
    for item in root.iter("item"):
        g = lambda t: (item.findtext(t) or "").strip()
        items.append({
            "title": g("title"),
            "link": g("link"),
            "published": g("pubDate"),
            "category": g("category"),
        })
    return items

def main():
    rows = []
    for url in FEEDS:
        try:
            rows.extend(parse(fetch(url)))
            print(f"[ok] {url} -> {len(rows)} cumulative records")
        except Exception as e:
            print(f"[skip] {url}: {e}", file=sys.stderr)
    if not rows:
        sys.exit("no feeds reachable")
    # dedupe by link
    seen, uniq = set(), []
    for r in rows:
        if r["link"] and r["link"] not in seen:
            seen.add(r["link"]); uniq.append(r)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = f"recalls_{ts}"
    with open(f"{base}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["title","link","published","category"])
        w.writeheader(); w.writerows(uniq)
    with open(f"{base}.json", "w") as f:
        json.dump({"generated_utc": ts, "count": len(uniq), "records": uniq}, f, indent=2)
    print(f"DONE {len(uniq)} unique records -> {base}.csv / {base}.json")

if __name__ == "__main__":
    main()
