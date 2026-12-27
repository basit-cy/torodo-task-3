# Task 3: Threat Hunt in DNS Logs

Logs from 16 to 22 November 2026 (IST), head office and depot resolvers. All names are from the fictional Torodo data set.

## 1. What one log line shows

The time, the device's IP address, the name it asked for, the record type and whether the name exists.

## 2. Counts

120,605 records from both logs, 5 damaged lines skipped, 57 duplicates removed.

### Top 20 domains

| # | Domain | Queries |
|---|---|---|
| 1 | ghatpath.example | 24,650 |
| 2 | gcl.internal | 21,992 |
| 3 | fastcdn.example | 17,479 |
| 4 | avshield.example | 10,326 |
| 5 | officecloud.example | 8,642 |
| 6 | jobsbatmya360.example | 4,232 |
| 7 | typeface.example | 3,705 |
| 8 | gaonportal.example | 2,000 |
| 9 | osvendor.example | 1,564 |
| 10 | cdn-mirror-sync.example | 1,562 |
| 11 | browsercorp.example | 1,549 |
| 12 | camvault.example | 1,456 |
| 13 | hoteltools.example | 1,351 |
| 14 | osupdates.example | 1,115 |
| 15 | cloudsync-backup.example | 1,063 |
| 16 | lodgestore.example | 991 |
| 17 | rasoi-club.example | 782 |
| 18 | sahyapay.example | 744 |
| 19 | yogakatta.example | 661 |
| 20 | paysetu.example | 600 |

### Top 10 devices

| # | Device | Queries |
|---|---|---|
| 1 | BGM-CTR-02 | 3,123 |
| 2 | HQ-LT-ACC07 | 2,812 |
| 3 | HQ-CC-11 | 2,121 |
| 4 | HQ-SRV-BKG01 | 2,118 |
| 5 | HQ-SRV-BKG02 | 2,108 |
| 6 | HQ-CC-20 | 2,060 |
| 7 | HQ-CC-17 | 2,035 |
| 8 | HQ-CC-13 | 2,021 |
| 9 | HQ-CC-08 | 1,995 |
| 10 | HQ-CC-02 | 1,994 |

## 3. Normal services removed first

I removed the 17 domains in `network/known_services.csv`. 25,601 records and 442 unknown domains were left. `sahyapay.example` was also explained: change CHG-2026-118 says it is the new payment partner.

## 4. Finding: BGM-CTR-02 keeps calling cdn-mirror-sync.example

The ticket counter PC BGM-CTR-02 at Belagavi depot asked for `cdn-mirror-sync.example` 1,562 times between 17 November 14:25:07 and 22 November 23:59:12 IST. The median gap between queries was 297 seconds (about 5 minutes), and 97% of the gaps were within 15% of this, which looks like a program on a timer and not a person browsing. It was the only device that asked for this domain, and the domain is not in the list of known services. The queries continued after the PC was restarted on 20 November, even though its IP address changed from 10.23.0.42 to 10.23.0.57 (DHCP leases). The first query was on Tuesday, the same day from which the depot reported the PC as "very slow" (CHG-2026-121). I think this is likely malware calling home (beaconing), but DNS logs alone do not prove it. Next, I would disconnect the PC from the network, block the domain on both resolvers and keep all logs. Then I would check the PC for unknown programs and scheduled tasks, and report it to the security lead.

## 5. Also needs follow-up

| Device | What I saw |
|---|---|
| HQ-SRV-RPT01 | 1,041 different long names (up to 151 characters), mostly TXT, under `cloudsync-backup.example` on 21 November 01:11 to 02:35 IST. Possible data leaving through DNS. |
| HQ-LT-ACC07 | 1,638 failed lookups of 75 unknown domains between 16 and 21 November. Possible domain generation (DGA) malware. |

## How to repeat

Put `step3.py`, `step4.py` and `step5.py` in the task kit folder and run each with `python`.
