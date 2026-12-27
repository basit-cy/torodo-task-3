"""Task 3, step 5: regular timing, long random names, failed lookups."""
import csv
from collections import Counter, defaultdict
from statistics import median

from step3 import IST, here, load

with open(here / "network" / "known_services.csv", encoding="utf-8-sig", newline="") as f:
    known = {r["domain"].strip().lower() for r in csv.DictReader(f)}

records, _, _ = load()
left = sorted((r for r in records if r["domain"] not in known), key=lambda r: r["ts"])
pairs = defaultdict(list)
for r in left:
    pairs[(r["host"], r["domain"])].append(r)

def when(r):
    return r["ts"].astimezone(IST).strftime("%d-%b %H:%M:%S")

def show(host, dom, rows):
    gaps = [(b["ts"] - a["ts"]).total_seconds() for a, b in zip(rows, rows[1:])]
    mid = median(gaps) if gaps else 0
    steady = 100 * sum(abs(g - mid) <= 0.15 * mid for g in gaps) / len(gaps) if gaps else 0
    names = {r["qname"] for r in rows}
    print(f"{host}  {dom}")
    print(f"   queries={len(rows)} first={when(rows[0])} last={when(rows[-1])}")
    print(f"   median_gap_s={mid:.1f} steady={steady:.0f}% different_names={len(names)} "
          f"longest_name={max(map(len, names))} types={dict(Counter(r['qtype'] for r in rows))} "
          f"failed={sum(r['rcode'] == 'NXDOMAIN' for r in rows)}")

print("A) SAME GAP again and again (50+ queries, at least 70% steady):")
for (h, d), rows in pairs.items():
    if len(rows) >= 50:
        gaps = [(b["ts"] - a["ts"]).total_seconds() for a, b in zip(rows, rows[1:])]
        mid = median(gaps)
        if mid >= 30 and sum(abs(g - mid) <= 0.15 * mid for g in gaps) >= 0.7 * len(gaps):
            show(h, d, rows)

print("\nB) VERY LONG names (50+ characters, 20+ different names):")
for (h, d), rows in pairs.items():
    names = {r["qname"] for r in rows}
    if len(names) >= 20 and max(map(len, names)) >= 50:
        show(h, d, rows)

print("\nC) Devices with the most FAILED unknown names:")
failed = defaultdict(list)
for r in left:
    if r["rcode"] == "NXDOMAIN":
        failed[r["host"]].append(r)
for h, rows in sorted(failed.items(), key=lambda x: -len(x[1]))[:3]:
    print(f"{h}: failed={len(rows)} different_domains={len({r['domain'] for r in rows})} "
          f"first={when(rows[0])} last={when(rows[-1])}")
