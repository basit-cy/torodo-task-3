"""Task 3, step 4: remove the company's known services and see what is left."""
import csv
from collections import defaultdict

from step3 import here, load

with open(here / "network" / "known_services.csv", encoding="utf-8-sig", newline="") as f:
    known = {r["domain"].strip().lower() for r in csv.DictReader(f)}

records, _, _ = load()
left = [r for r in records if r["domain"] not in known]
print(f"all records: {len(records)}  after removing {len(known)} known services: {len(left)}")

count, devices = defaultdict(int), defaultdict(set)
for r in left:
    count[r["domain"]] += 1
    devices[r["domain"]].add(r["host"])

top = sorted(count, key=count.get, reverse=True)
print(f"unknown domains: {len(top)}\n\nTop 25 unknown domains:")
print("  queries  devices  domain")
for d in top[:25]:
    print(f"  {count[d]:7d}  {len(devices[d]):7d}  {d}")

print("\nUnknown domains asked by only 1 or 2 devices (20 or more queries):")
for d in top:
    if len(devices[d]) <= 2 and count[d] >= 20:
        print(f"  {count[d]:7d}  {d}  <- {', '.join(sorted(devices[d]))}")
