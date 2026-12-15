# Stress and use-case run (smoke)

Synthetic users and documents only (scripts/synthetic_corpus). Numbers are from one machine and one run: a measurement, not a guarantee.

- Target: `http://stress-api:47101`; 60/60 accounts signed in (2.3 s)
- Concurrency 12, 117.0 s of traffic, 1861 requests, 15.9/s
- Server errors (5xx or transport): **6**

## Operations

| Operation | Count | p50 ms | p95 ms | p99 ms | max ms | Status codes |
|---|---:|---:|---:|---:|---:|---|
| auth.login | 60 | 395.9 | 667.4 | 960.8 | 960.8 | 200×60 |
| auth.me | 60 | 454.7 | 1494.4 | 1707.6 | 1707.6 | 200×60 |
| billnyay.appeal | 24 | 437.4 | 1071.3 | 1479.4 | 1479.4 | 200×24 |
| billnyay.audit | 24 | 336.7 | 769.8 | 1736.2 | 1736.2 | 200×24 |
| billnyay.icd_audit | 24 | 229.8 | 1314.9 | 1474.4 | 1474.4 | 200×24 |
| billnyay.outcome | 49 | 217.7 | 810.5 | 1035.9 | 1035.9 | 200×49 |
| bimanyay.analyze | 49 | 367.9 | 1535.9 | 2087.8 | 2087.8 | 200×49 |
| bimanyay.follow_up | 196 | 215.4 | 840.8 | 1535.1 | 2411.2 | 200×196 |
| bimanyay.timeline | 49 | 242.1 | 972.6 | 1066.1 | 1066.1 | 200×49 |
| cases.claim_pack | 60 | 214.0 | 1312.0 | 3110.6 | 3110.6 | 403×60 |
| cases.create | 60 | 387.3 | 1981.1 | 2164.9 | 2164.9 | 201×60 |
| cases.delete | 60 | 207.0 | 1109.1 | 1327.2 | 1327.2 | 204×60 |
| cases.get | 60 | 193.8 | 479.3 | 899.6 | 899.6 | 200×60 |
| cases.list | 60 | 267.5 | 1170.2 | 1351.3 | 1351.3 | 200×60 |
| cases.timeline | 60 | 210.6 | 1869.2 | 2896.0 | 2896.0 | 200×60 |
| daavisetu.claim | 29 | 279.7 | 626.2 | 813.4 | 813.4 | 422×29 |
| daavisetu.claim_pdf | 29 | 225.4 | 684.7 | 860.6 | 860.6 | 409×29 |
| daavisetu.readiness | 29 | 384.4 | 1818.1 | 1907.9 | 1907.9 | 200×29 |
| dawacheck.benchmark | 180 | 288.6 | 1357.2 | 1947.2 | 2329.3 | 200×120, 404×60 |
| dawacheck.translate | 60 | 220.0 | 1012.7 | 1316.0 | 1316.0 | 200×60 |
| deductions.match | 54 | 543.5 | 1434.2 | 1827.4 | 1827.4 | 200×54 |
| deductions.no_match | 54 | 235.1 | 832.6 | 1370.4 | 1370.4 | 200×54 |
| health | 180 | 289.3 | 1250.8 | 1901.0 | 2120.7 | 200×180 |
| letter.read | 78 | 466.0 | 31200.3 | 36874.4 | 36874.4 | 200×72, 503×6 |
| schemesetu.eligibility | 60 | 490.6 | 1530.5 | 2304.5 | 2304.5 | 200×60 |
| upload.pdf | 19 | 284.4 | 1188.8 | 1188.8 | 1188.8 | 202×19 |
| upload.photo | 9 | 416.9 | 698.6 | 698.6 | 698.6 | 202×9 |
| upload.scan | 15 | 337.3 | 2246.9 | 2246.9 | 2246.9 | 202×15 |
| upload.txt | 170 | 353.6 | 1140.9 | 1821.7 | 1928.6 | 202×170 |

## Scenarios

Completed: {'read_letters': 60, 'scheme': 60, 'session': 60, 'bill_audit': 60, 'health': 60, 'deductions': 60, 'preauth': 60, 'upload_all_kinds': 60, 'pharmacy': 60, 'rejected_claim': 60}

Failed in the harness: none

## Letter reader against the stored truth

Overall: wrong-value rate 4.9% , recall 86.0%. Counts: {'correct': 368, 'ok_absent': 72, 'category_match': 29, 'missed': 45, 'wrong': 15, 'spurious': 4}. Statuses: {'read': 66, 'unreadable': 5, 'partly_read': 1}

| Group | Value | Result |
|---|---|---|
| reason | DELAYED_INTIMATION | wrong-value rate 5.1% , recall 86.0% |
| reason | EXCLUSION_COSMETIC | wrong-value rate 5.7% , recall 84.6% |
| reason | EXCLUSION_DENTAL | wrong-value rate 4.9% , recall 97.5% |
| reason | FRAUD_ALLEGED | wrong-value rate 0.0% , recall 82.9% |
| reason | INVESTIGATION_ONLY | wrong-value rate 3.4% , recall 100.0% |
| reason | NON_PAYABLE_ITEMS | wrong-value rate 7.8% , recall 85.5% |
| reason | NOT_MEDICALLY_NECESSARY | wrong-value rate 0.0% , recall 100.0% |
| reason | PED_NON_DISCLOSURE | wrong-value rate 9.1% , recall 88.9% |
| reason | ROOM_RENT_CAPPING | wrong-value rate 0.0% , recall 75.9% |
| reason | WAITING_PERIOD | wrong-value rate 6.8% , recall 78.6% |
| variant | pdf | wrong-value rate 4.5% , recall 61.8% |
| variant | photo | wrong-value rate 40.0% , recall 16.7% |
| variant | scan | n/a |
| variant | txt | wrong-value rate 4.4% , recall 94.2% |
| language | en | wrong-value rate 7.4% , recall 89.8% |
| language | hi | wrong-value rate 3.7% , recall 80.2% |
| language | mr | wrong-value rate 1.1% , recall 86.1% |

These letters are synthetic and the reader was tuned on a different set, so this is a regression and load signal, not a claim about real letters.
