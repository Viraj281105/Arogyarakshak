# Stress and use-case run (load)

Synthetic users and documents only (scripts/synthetic_corpus). Numbers are from one machine and one run: a measurement, not a guarantee.

- Target: `http://stress-api:47101`; 400/400 accounts signed in (24.6 s)
- Concurrency 24, 182.3 s of traffic, 3475 requests, 19.1/s
- Server errors (5xx or transport): **23**

## Operations

| Operation | Count | p50 ms | p95 ms | p99 ms | max ms | Status codes |
|---|---:|---:|---:|---:|---:|---|
| auth.login | 400 | 1066.0 | 3581.9 | 5170.5 | 5398.1 | 200×400 |
| auth.me | 75 | 334.0 | 2857.1 | 25156.0 | 25156.0 | 200×75 |
| billnyay.appeal | 29 | 999.7 | 2754.7 | 3153.1 | 3153.1 | 200×29 |
| billnyay.audit | 29 | 336.7 | 2833.1 | 2979.0 | 2979.0 | 200×29 |
| billnyay.icd_audit | 29 | 498.5 | 2673.4 | 2850.3 | 2850.3 | 200×29 |
| billnyay.outcome | 125 | 346.1 | 2264.2 | 2818.3 | 3907.6 | 200×125 |
| bimanyay.analyze | 125 | 529.5 | 2664.9 | 6478.3 | 21578.0 | 200×125 |
| bimanyay.follow_up | 500 | 332.7 | 2068.5 | 4032.4 | 6077.1 | 200×500 |
| bimanyay.timeline | 125 | 327.5 | 1992.3 | 3957.0 | 4043.2 | 200×125 |
| cases.claim_pack | 147 | 524.4 | 1946.2 | 3905.7 | 4782.1 | 200×147 |
| cases.create | 147 | 498.8 | 2437.7 | 3737.0 | 4344.7 | 201×147 |
| cases.delete | 147 | 473.5 | 2615.5 | 5479.0 | 6299.4 | 204×147 |
| cases.get | 147 | 280.7 | 2279.6 | 4353.9 | 7234.7 | 200×147 |
| cases.list | 75 | 373.8 | 2610.4 | 4080.1 | 4080.1 | 200×75 |
| cases.timeline | 147 | 527.4 | 2469.2 | 3773.5 | 4581.6 | 200×147 |
| daavisetu.claim | 24 | 437.4 | 3793.7 | 4869.0 | 4869.0 | 200×24 |
| daavisetu.claim_pdf | 24 | 268.6 | 3036.7 | 5663.3 | 5663.3 | 200×24 |
| daavisetu.readiness | 24 | 423.8 | 3847.5 | 4719.3 | 4719.3 | 200×24 |
| dawacheck.benchmark | 165 | 329.3 | 2671.8 | 3378.5 | 4012.4 | 200×110, 404×55 |
| dawacheck.translate | 55 | 332.2 | 3102.4 | 4082.4 | 4082.4 | 200×55 |
| deductions.match | 42 | 689.6 | 3707.7 | 30002.5 | 30002.5 | 200×42 |
| deductions.no_match | 42 | 412.0 | 2801.5 | 3167.8 | 3167.8 | 200×42 |
| health | 60 | 347.7 | 2847.2 | 4519.9 | 4519.9 | 200×60 |
| letter.read | 246 | 599.1 | 33024.8 | 36480.4 | 46098.9 | 200×223, 503×23 |
| schemesetu.eligibility | 72 | 620.2 | 2856.7 | 3882.3 | 3882.3 | 200×72 |
| upload.pdf | 38 | 503.9 | 2516.0 | 3700.7 | 3700.7 | 202×38 |
| upload.photo | 31 | 545.8 | 3504.6 | 7989.5 | 7989.5 | 202×31 |
| upload.scan | 27 | 514.6 | 2249.2 | 3202.3 | 3202.3 | 202×27 |
| upload.txt | 378 | 493.6 | 2977.2 | 4532.8 | 7030.0 | 202×378 |

## Scenarios

Completed: {'read_letters': 225, 'bill_audit': 65, 'rejected_claim': 157, 'scheme': 72, 'session': 75, 'preauth': 68, 'deductions': 50, 'health': 20, 'pharmacy': 55, 'upload_all_kinds': 147}

Failed in the harness: none

## Letter reader against the stored truth

Overall: wrong-value rate 3.3% , recall 86.4%. Counts: {'correct': 1166, 'missed': 149, 'category_match': 100, 'ok_absent': 206, 'wrong': 35, 'spurious': 5}. Statuses: {'read': 206, 'unreadable': 15, 'partly_read': 2}

| Group | Value | Result |
|---|---|---|
| reason | DELAYED_INTIMATION | wrong-value rate 6.3% , recall 81.4% |
| reason | EXCLUSION_COSMETIC | wrong-value rate 2.2% , recall 88.3% |
| reason | EXCLUSION_DENTAL | wrong-value rate 4.6% , recall 86.0% |
| reason | FRAUD_ALLEGED | wrong-value rate 0.0% , recall 84.9% |
| reason | INVESTIGATION_ONLY | wrong-value rate 0.8% , recall 96.7% |
| reason | NON_PAYABLE_ITEMS | wrong-value rate 3.4% , recall 86.2% |
| reason | NOT_MEDICALLY_NECESSARY | wrong-value rate 4.3% , recall 91.8% |
| reason | PED_NON_DISCLOSURE | wrong-value rate 4.0% , recall 96.0% |
| reason | ROOM_RENT_CAPPING | wrong-value rate 3.5% , recall 70.3% |
| reason | WAITING_PERIOD | wrong-value rate 3.8% , recall 88.7% |
| variant | pdf | wrong-value rate 0.0% , recall 57.6% |
| variant | photo | wrong-value rate 42.9% , recall 6.0% |
| variant | scan | wrong-value rate 100.0% , recall 0.0% |
| variant | txt | wrong-value rate 3.2% , recall 94.8% |
| language | en | wrong-value rate 4.9% , recall 91.2% |
| language | hi | wrong-value rate 2.0% , recall 78.3% |
| language | mr | wrong-value rate 2.0% , recall 87.1% |

These letters are synthetic and the reader was tuned on a different set, so this is a regression and load signal, not a claim about real letters.
