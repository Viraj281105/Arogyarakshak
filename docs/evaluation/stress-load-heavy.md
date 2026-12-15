# Stress and use-case run (load)

Synthetic users and documents only (scripts/synthetic_corpus). Numbers are from one machine and one run: a measurement, not a guarantee.

- Target: `http://stress-api:47101`; 3000/3000 accounts signed in (187.9 s)
- Concurrency 64, 258.4 s of traffic, 6786 requests, 26.3/s
- Server errors (5xx or transport): **10**

## Operations

| Operation | Count | p50 ms | p95 ms | p99 ms | max ms | Status codes |
|---|---:|---:|---:|---:|---:|---|
| auth.login | 3000 | 2574.9 | 11968.2 | 17985.8 | 33615.2 | 200×3000 |
| auth.me | 138 | 3124.0 | 12342.3 | 17480.2 | 17481.0 | 200×138 |
| billnyay.appeal | 35 | 3877.1 | 9911.0 | 14576.8 | 14576.8 | 200×35 |
| billnyay.audit | 35 | 4688.6 | 10282.9 | 13640.0 | 13640.0 | 200×35 |
| billnyay.icd_audit | 35 | 3216.1 | 9047.9 | 9329.6 | 9329.6 | 200×35 |
| billnyay.outcome | 152 | 2929.6 | 11516.9 | 14859.3 | 15511.6 | 200×152 |
| bimanyay.analyze | 152 | 2824.2 | 10918.8 | 17439.3 | 22401.0 | 200×152 |
| bimanyay.follow_up | 608 | 3138.1 | 12364.7 | 18047.0 | 30008.7 | 200×608 |
| bimanyay.timeline | 152 | 2766.6 | 10917.5 | 15137.7 | 19763.4 | 200×152 |
| cases.claim_pack | 170 | 3332.3 | 13809.8 | 23743.7 | 28436.5 | 200×170 |
| cases.create | 170 | 3112.6 | 10172.3 | 19197.3 | 19622.4 | 201×170 |
| cases.delete | 170 | 2364.3 | 11844.9 | 17368.0 | 22580.0 | 204×170 |
| cases.get | 170 | 1649.4 | 9366.7 | 14273.0 | 14520.8 | 200×170 |
| cases.list | 138 | 3559.4 | 12003.9 | 14567.4 | 16164.4 | 200×138 |
| cases.timeline | 170 | 2740.9 | 13304.8 | 16203.7 | 16976.6 | 200×170 |
| daavisetu.claim | 35 | 2831.9 | 8653.1 | 16567.7 | 16567.7 | 200×35 |
| daavisetu.claim_pdf | 35 | 3006.7 | 12846.3 | 15621.6 | 15621.6 | 200×35 |
| daavisetu.readiness | 35 | 3187.9 | 9283.4 | 12448.4 | 12448.4 | 200×35 |
| dawacheck.benchmark | 210 | 2561.9 | 11335.3 | 16482.2 | 18937.6 | 200×140, 404×70 |
| dawacheck.translate | 70 | 2547.0 | 8638.8 | 13840.1 | 13840.1 | 200×70 |
| deductions.match | 62 | 4325.5 | 14517.8 | 21520.5 | 21520.5 | 200×62 |
| deductions.no_match | 62 | 4002.9 | 9549.6 | 15580.5 | 15580.5 | 200×62 |
| health | 78 | 2781.2 | 9728.6 | 19718.4 | 19718.4 | 200×78 |
| letter.read | 285 | 3449.1 | 33398.5 | 39401.5 | 43215.0 | 200×275, 503×10 |
| schemesetu.eligibility | 87 | 3611.3 | 9337.6 | 21838.9 | 21838.9 | 200×87 |
| upload.pdf | 43 | 2623.9 | 10925.0 | 14050.6 | 14050.6 | 202×43 |
| upload.photo | 21 | 3923.6 | 11283.8 | 13940.4 | 13940.4 | 202×21 |
| upload.scan | 34 | 3002.1 | 9564.2 | 14284.2 | 14284.2 | 202×34 |
| upload.txt | 434 | 2720.4 | 9025.0 | 13638.0 | 17132.7 | 202×434 |

## Scenarios

Completed: {'rejected_claim': 205, 'read_letters': 263, 'bill_audit': 90, 'deductions': 70, 'scheme': 87, 'pharmacy': 70, 'session': 138, 'health': 26, 'preauth': 78, 'upload_all_kinds': 170}

Failed in the harness: none

## Letter reader against the stored truth

Overall: wrong-value rate 4.9% , recall 82.4%. Counts: {'correct': 1349, 'wrong': 62, 'missed': 226, 'ok_absent': 281, 'category_match': 115, 'spurious': 7}. Statuses: {'read': 247, 'unreadable': 27, 'partly_read': 1}

| Group | Value | Result |
|---|---|---|
| reason | DELAYED_INTIMATION | wrong-value rate 3.8% , recall 85.9% |
| reason | EXCLUSION_COSMETIC | wrong-value rate 9.6% , recall 75.0% |
| reason | EXCLUSION_DENTAL | wrong-value rate 5.2% , recall 84.8% |
| reason | FRAUD_ALLEGED | wrong-value rate 5.3% , recall 76.3% |
| reason | INVESTIGATION_ONLY | wrong-value rate 6.5% , recall 87.4% |
| reason | NON_PAYABLE_ITEMS | wrong-value rate 3.3% , recall 81.7% |
| reason | NOT_MEDICALLY_NECESSARY | wrong-value rate 3.7% , recall 82.1% |
| reason | PED_NON_DISCLOSURE | wrong-value rate 7.4% , recall 77.0% |
| reason | ROOM_RENT_CAPPING | wrong-value rate 1.0% , recall 89.9% |
| reason | WAITING_PERIOD | wrong-value rate 5.8% , recall 73.6% |
| variant | pdf | wrong-value rate 2.4% , recall 27.5% |
| variant | photo | wrong-value rate 44.4% , recall 11.6% |
| variant | scan | wrong-value rate 41.7% , recall 12.1% |
| variant | txt | wrong-value rate 4.4% , recall 93.4% |
| language | en | wrong-value rate 6.1% , recall 88.6% |
| language | hi | wrong-value rate 5.3% , recall 81.6% |
| language | mr | wrong-value rate 3.1% , recall 76.9% |

These letters are synthetic and the reader was tuned on a different set, so this is a regression and load signal, not a claim about real letters.
