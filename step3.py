"""Task 3, step 3: top 20 domains and top 10 devices (both resolvers)."""
import csv, sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "starter"))
from dnshunt import IST, Leases, parse_hq_line, read_log, registered_domain

def parse_depot_line(line):
    try:
        parts = line.split()
        ts = datetime.strptime(parts[0] + " " + parts[1], "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=IST)
        f = dict(p.split("=", 1) for p in parts[2:])
        if not all(f.get(k) for k in ("client", "qtype", "qname", "rcode", "ancount", "resp_len")):
            return None
        return {"ts": ts, "client": f["client"], "qname": f["qname"], "qtype": f["qtype"],
                "rcode": f["rcode"], "source": "depot"}
    except (ValueError, IndexError):
        return None

def load():
    records, damaged = [], 0
    for name, parser in (("dns-hq.jsonl.gz", parse_hq_line), ("dns-depots.log.gz", parse_depot_line)):
        path = here / "logs" / name
        rows, bad = read_log(path, parser)
        damaged += bad
        records += rows
    # remove exact duplicate records
    seen, clean = set(), []
    for r in records:
        key = (r["source"], r["ts"], r["client"], r["qname"], r["qtype"], r["rcode"])
        if key not in seen:
            seen.add(key)
            clean.append(r)
    leases = Leases(here / "network" / "dhcp_leases.csv", here / "network" / "assets.csv")

    def host_at(ip, ts):
        if ip in leases.static:
            return leases.static[ip]
        for start, end, host in leases.leases.get(ip, []):
            if start <= ts < end:
                return host
        return "unknown " + ip

    for r in clean:
        r["qname"] = r["qname"].rstrip(".").lower()
        r["domain"] = registered_domain(r["qname"])
        r["host"] = host_at(r["client"], r["ts"])
    return clean, damaged, len(records) - len(clean)

if __name__ == "__main__":
    records, damaged, removed = load()
    print(f"records: {len(records)}  damaged lines: {damaged}  duplicates removed: {removed}")
    print("\nTop 20 domains:")
    for d, n in Counter(r["domain"] for r in records).most_common(20):
        print(f"  {n:7d}  {d}")
    print("\nTop 10 devices:")
    for h, n in Counter(r["host"] for r in records).most_common(10):
        print(f"  {n:7d}  {h}")
