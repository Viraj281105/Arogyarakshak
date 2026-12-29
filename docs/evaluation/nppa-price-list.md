# NPPA price list: what was read and where NPPA's table differs

Made by `scripts/import_nppa_prices.py`; do not edit by hand. Source: National Pharmaceutical Pricing Authority (NPPA).

The prices in `packages/dawacheck/dawacheck/data/nppa_ceilings.json` come from the text of the orders. NPPA's own price table (`ceiling-prices.csv`, `special-packs.csv`) was only compared with them.

## Orders

| Order | Date | Rows read | File |
|---|---|---|---|
| S.O. 1575(E) | 2026-03-25 | 767 | so-1575.pdf |
| S.O. 1581(E) | 2026-03-25 | 138 | so-1581.pdf |
| S.O. 1582(E) | 2026-03-25 | 6 | so-1582.pdf |
| S.O. 1587(E) | 2026-03-25 | 2 | so-1587.pdf |
| S.O. 1583(E) | 2026-03-25 | 8 | so-1583.pdf |
| S.O. 1584(E) | 2026-03-25 | 4 | so-1584.pdf |
| S.O. 1586(E) | 2026-03-25 | 6 | so-1586.pdf |
| S.O. 1588(E) | 2026-03-25 | 2 | so-1588.pdf |
| S.O. 1589(E) | 2026-03-25 | 2 | so-1589.pdf |
| S.O. 3004(E) | 2026-06-11 | 2 | so-3004.pdf |
| S.O. 3005(E) | 2026-06-11 | 2 | so-3005.pdf |
| S.O. 3006(E) | 2026-06-11 | 3 | so-3006.pdf |
| S.O. 3715(E) | 2026-07-08 | 1 | so-3715.pdf |
| S.O. 6001(E) | 2026-11-02 | 1 | so-6001.pdf |
| S.O. 2681(E) | 2026-05-27 | 1 (by hand) | so-review-2026-06.pdf |

## Rows replaced by a later order

These prices are not used.

| Order | No. | Medicine | Old price | Replaced by |
|---|---|---|---|---|
| S.O. 1575(E) | 141 | Carboplatin, Injection 10mg/mL | 60.49 | S.O. 3004(E) |
| S.O. 1575(E) | 182 | Cisplatin, Injection 1mg/mL | 7.26 | S.O. 3004(E) |
| S.O. 1575(E) | 59 | Anti- tetanus immunoglobulin, As licensed (250IU) | 1274.68 | S.O. 3005(E) |
| S.O. 1575(E) | 60 | Anti- tetanus immunoglobulin, As licensed (500IU) | 1920.79 | S.O. 3005(E) |
| S.O. 1575(E) | 92 | BCG vaccine, As licensed  | 8.20 | S.O. 3006(E) |
| S.O. 1575(E) | 472 | Measles Rubella vaccine, As licensed  | 72.90 | S.O. 3006(E) |
| S.O. 1575(E) | 473 | Measles vaccine, As licensed  | 51.40 | S.O. 3006(E) |
| S.O. 1575(E) | 58 | Anti-rabies immunoglobulin, Injection 300 IU/ml | 112.19 | S.O. 3715(E) |
| S.O. 1575(E) | 562 | Oxaliplatin, Injection 5 mg/mL in 10 mL vial | 2287.59 | S.O. 6001(E) |
| S.O. 1575(E) | 95 | Benzathine benzylpenicillin, Powder for Injection 6 lac units | 11.97 | S.O. 2681(E) |

## Orders without a price

- S.O. 2682(E) (2026-05-27): Corrects two brand names in the list of manufacturers of S.O. 1584(E). No price changes.
- S.O. 5690(E) (2026-10-17): Caps the trade margin at 30 percent for cancer medicines outside the list. The highest price follows from what each manufacturer charges, so the order prints none.
- S.O. 6222(E) (2026-11-13): Prolongs the ceilings for knee implants, which are in an older order that is not saved here.

## Price: 42

The price in the order is used.

| Order | No. | The order says | The table says |
|---|---|---|---|
| S.O. 1575(E) | 14 | Actinomycin D, Powder for Injection 0.5mg: 338.98 | no. 160: ACTINOMYCIN D, POWDER FOR INJECTION 0.5 MG: 338.97 |
| S.O. 1575(E) | 18 | Acyclovir, Powder for Injection 500 mg: 541.14 | no. 164: ACYCLOVIR, POWDER FOR INJECTION 500 MG: 541.13 |
| S.O. 1575(E) | 267 | Docetaxel, Powder for Injection 20mg: 2937.27 | no. 397: DOCETAXEL, POWDER FOR INJECTION 20 MG: 2937.26 |
| S.O. 1575(E) | 268 | Docetaxel, Powder for Injection 80mg: 10581.82 | no. 398: DOCETAXEL, POWDER FOR INJECTION 80 MG: 10581.80 |
| S.O. 1575(E) | 269 | Dolutegravir, Tablet 50mg: 115.50 | no. 399: DOLUTEGRAVIR, TABLET 50 MG: 115.49 |
| S.O. 1575(E) | 278 | Doxycycline, Powder for Injection 100 mg: 514.71 | no. 407: DOXYCYCLINE, INJECTION 100 MG: 514.70 |
| S.O. 1575(E) | 287 | Enoxaparin, Injection 40mg/0.4mL: 114.68 | no. 418: ENOXAPARIN, INJECTION 40 MG/ 0.4 ML: 114.67 |
| S.O. 1575(E) | 287 | Enoxaparin, Injection 60mg/0.6 ml: 114.68 | no. 417: ENOXAPARIN, INJECTION 60 MG/ 0.6 ML: 114.67 |
| S.O. 1575(E) | 288 | Entecavir, Tablet 1mg: 133.37 | no. 419: ENTECAVIR, TABLET 1 MG: 133.36 |
| S.O. 1575(E) | 291 | Erythropoietin, Injection 10000 IU/mL: 2016.39 | no. 421: ERYTHROPOIETIN, INJECTION 10000 IU/ML: 2016.38 |
| S.O. 1575(E) | 336 | Gemcitabine, Powder for Injection 1000mg: 5726.84 | no. 473: GEMCITABINE, POWDER FOR INJECTION 1000 MG: 5726.83 |
| S.O. 1575(E) | 365 | Hormone Releasing IUD, Contains 52 mg of Levonorgestrel: 4202.06 | no. 502: HORMONE RELEASING IUD, DEVICE CONTAINS 52 MGOF LEVONORGESTREL: 4202.05 |
| S.O. 1575(E) | 368 | Human chorionic gonadotropin, Injection 2000 IU: 351.91 | no. 503: HUMAN CHORIONIC GONADOTROPIN, INJECTION 2000 IU: 351.90 |
| S.O. 1575(E) | 388 | Ifosfamide, Powder for Injection 2000mg: 658.60 | no. 527: IFOSFAMIDE, INJECTION 2000 MG: 658.59 |
| S.O. 1575(E) | 389 | Ifosfamide, Powder for Injection 1000mg: 326.62 | no. 526: IFOSFAMIDE, INJECTION 1000 MG: 326.61 |
| S.O. 1575(E) | 410 | IUD containing Copper, As licensed: 287.77 | no. 547: IUDS CONTAINING COPPER, DEVICE --: 287.76 |
| S.O. 1575(E) | 413 | Japanese encephalitis vaccine, As licensed (4mcg to 6 mcg): 693.43 | no. 550: Japanese Encephalitis, VACCINE 4 MCG to 6 MCG: 693.42 |
| S.O. 1575(E) | 414 | Japanese encephalitis vaccine, As licensed (upto 3 mcg): 531.12 | no. 551: Japanese Encephalitis, VACCINE Upto 3 MCG: 531.11 |
| S.O. 1575(E) | 421 | L-Asparaginase, Powder for Injection 5000 KU: 1059.73 | no. 559: L-ASPARAGINASE, POWDER FOR INJECTION 5000 KU: 1059.72 |
| S.O. 1575(E) | 425 | Lenalidomide, Capsule 25 mg: 299.30 | no. 563: LENALIDOMIDE, CAPSULE 25 MG: 299.29 |
| S.O. 1575(E) | 477 | Medroxyprogesterone acetate, Injection 150mg/mL: 296.72 | no. 613: MEDROXYPROGESTERONE INJECTABLE, INJECTION 150 MG: 296.71 |
| S.O. 1575(E) | 485 | Meropenem, Powder for Injection 500 mg (as trihydrate): 740.38 | no. 621: MEROPENEM, INJECTION 500 MG: 740.37 |
| S.O. 1575(E) | 516 | Mifepristone, Tablet 200mg: 359.35 | no. 654: MIFEPRISTONE, TABLET 200 MG: 359.34 |
| S.O. 1575(E) | 529 | Naloxone, Injection 0.4mg/mL: 94.95 | no. 666: NALOXONE, INJECTION 400 MCG: 94.94 |
| S.O. 1575(E) | 545 | Nitrous oxide, As licensed for medical purpose: 292.85 | no. 682: NITROUS OXIDE, INHALER --: 292.84 |
| S.O. 1575(E) | 642 | Raltegravir, Tablet 400mg: 151.35 | no. 778: RALTEGRAVIR, TABLET 400 MG: 151.34 |
| S.O. 1575(E) | 659 | Risperidone, Injection (Long acting) 25mg: 1976.65 | no. 792: RISPERIDONE, INJECTION 25 MG: 1976.64 |
| S.O. 1575(E) | 660 | Risperidone, Injection (Long acting) 37.5 mg: 2713.03 | no. 795: RISPERIDONE, INJECTION 37.5 MG: 2713.02 |
| S.O. 1575(E) | 663 | Rota virus vaccine, As licensed: 875.10 | no. 800: ROTAVIRUS, VACCINE --: 875.09 |
| S.O. 1575(E) | 672 | Snake venom antiserum, Lyophilized polyvalent - As Licensed: 681.24 | no. 810: Snake venom antiserum- Lyophilized polyvalent, INJECTION --: 681.23 |
| S.O. 1575(E) | 684 | Sofosbuvir, Tablet 400mg: 537.73 | no. 822: SOFOSBUVIR, TABLET 400 MG: 537.72 |
| S.O. 1575(E) | 708 | Temozolomide, Capsule 250mg: 4407.35 | no. 846: TEMOZOLOMIDE, CAPSULE 250 MG: 4407.34 |
| S.O. 1575(E) | 710 | Temozolomide, Tablet 20 mg: 344.73 | no. 849: TEMOZOLOMIDE, TABLET 20 MG: 344.72 |
| S.O. 1575(E) | 711 | Temozolomide, Tablet 250 mg: 3848.39 | no. 847: TEMOZOLOMIDE, TABLET 250 MG: 3848.38 |
| S.O. 1575(E) | 712 | Tenecteplase, Injection 40mg/vial: 51599.62 | no. 851: TENECTEPLASE, INJECTION 40 MG: 51599.61 |
| S.O. 1575(E) | 717 | Tenofovir Disproxil Fumarate (A) +Lamivudine (B)+ Efavirenz(C), Tablet 300mg(A)+ 300mg (B) + 600mg(C): 105.32 | no. 856: TENOFOVIR (A)+LAMIVUDINE (B) + EFAVIRENZ (C), TABLET 300 MG(A) + 300 MG(B) + 600 MG�: 105.31 |
| S.O. 1575(E) | 719 | Tenofovir Disproxil Fumarate + Lamivudine + Dolutegravir, Tablet 300mg + 300mg + 50 mg: 117.75 | no. 400: DOLUTEGRAVIR + LAMIVUDINE + TENOFOVIR, TABLET 50/300/300 MG: 117.74 |
| S.O. 1575(E) | 739 | Trastuzumab, Injection 440mg/50mL: 56039.24 | no. 878: TRASTUZUMAB, INJECTION 440 MG/ 50 ML: 56039.23 |
| S.O. 1575(E) | 743 | Vancomycin, Powder for Injection 500 mg: 325.27 | no. 886: VANCOMYCIN, INJECTION 500 MG: 325.26 |
| S.O. 1575(E) | 744 | Vancomycin, Powder for Injection 1000mg: 481.56 | no. 884: VANCOMYCIN, INJECTION 1000 MG: 481.55 |
| S.O. 1575(E) | 746 | Vancomycin, Capsule 250 mg: 156.05 | no. 885: VANCOMYCIN, CAPSULE 250 MG: 156.04 |
| S.O. 1575(E) | 747 | Vecuronium, Powder for injection 10mg: 120.19 | no. 889: VECURONIUM, POWDER FOR INJECTION 10 MG: 120.18 |

## In the table, not in the orders: 0


## In the orders, not in the table: 0


## Strength or a figure in it: 82

The wording of the order is used.

| Order | No. | The order says | The table says |
|---|---|---|---|
| S.O. 1575(E) | 2 | 5-amino salicylic Acid (Mesalazine/Mesalamine), Retention Enema (Foam): 17.11 | no. 623: MESALAZINE, FOAM 1000 MG: 17.11 |
| S.O. 1575(E) | 3 | 5-amino salicylic Acid (Mesalazine/Mesalamine), Retention Enema (Liquid): 2.17 | no. 624: MESALAZINE, LIQUID 4000 MG: 2.17 |
| S.O. 1575(E) | 29 | Alprostadil, Injection 0.5mg/mL: 6253.38 | no. 174: ALPROSTADIL, INJECTION 500 MCG: 6253.38 |
| S.O. 1575(E) | 46 | Amoxicillin, Oral liquid 125 mg/5 mL (p): 1.05 | no. 190: AMOXYCILLIN, SUSPENSION 125 MG: 1.05 |
| S.O. 1575(E) | 48 | Amoxicillin (A) + Clavulanic acid (B), Dry Syrup 125mg (A) + 31.25mg (B)/5mL(p): 2.10 | no. 193: AMOXYCILLIN + CLAVULANIC ACID, DRY SYRUP 125/31.25 MG: 2.10 |
| S.O. 1575(E) | 49 | Amoxicillin (A) + Clavulanic acid (B), Powder for Injection 1 g (A) +200mg (B): 145.06 | no. 195: AMOXYCILLIN + CLAVULANIC ACID, INJECTION 1000/200 MG: 145.06 |
| S.O. 1575(E) | 51 | Amoxicillin (A) +Clavulanic acid (B), Oral liquid 200 mg (A) + 28.5mg(B)/5 mL(p): 2.07 | no. 194: AMOXYCILLIN + CLAVULANIC ACID, ORAL SUSPENSION 200/28.5 MG: 2.07 |
| S.O. 1575(E) | 56 | Ampicillin, Powder for Injection 1 gm: 25.51 | no. 201: AMPICILLIN, POWDER FOR INJECTION 1000 MG: 25.51 |
| S.O. 1575(E) | 68 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), Combi pack (A+B) 1 Tablet 50mg (A) + 1Tablet (500mg + 25mg) (B): 23.09 | no. 211: ARTESUNATE + SULFADOXINE + PYRIMETHAMINE, KIT 50/500/25 MG: 23.09 |
| S.O. 1575(E) | 94 | Benzathine benzylpenicillin, Powder for Injection 12 lac units: 20.28 | no. 239: BENZATHINE BENZYLPENICILLIN, POWDER FOR INJECTION 1200000 IU: 20.28 |
| S.O. 1575(E) | 109 | Budesonide, Respirator solution for use in nebulizer 0.5mg/mL: 12.19 | no. 255: BUDESONIDE, NASAL SPRAY 50 MCG: 12.19 |
| S.O. 1575(E) | 110 | Budesonide, Respirator solution for use in nebulizer 1mg/mL: 13.46 | no. 254: BUDESONIDE, INHALER 100 MCG: 13.46 |
| S.O. 1575(E) | 145 | Cefadroxil, Oral liquid 125mg/5mL(p): 0.69 | no. 284: CEFADROXIL, SUSPENSION 125 MG: 0.69 |
| S.O. 1575(E) | 148 | Cefixime, Oral liquid 50 mg/5 mL (p): 1.67 | no. 285: CEFIXIME, ORAL SUSPENSION 50 MG: 1.67 |
| S.O. 1575(E) | 160 | Cefuroxime, Oral liquid 125mg/5mL(p): 5.44 | no. 299: CEFUROXIME, ORAL SUSPENSION 125 MG: 5.44 |
| S.O. 1575(E) | 164 | Cetirizine, Oral liquid 5mg/5mL(p): 0.67 | no. 302: CETIRIZINE, SUSPENSION 5 MG: 0.67 |
| S.O. 1575(E) | 168 | Chloroquine, Oral liquid 50mg/5mL: 0.35 | no. 307: CHLOROQUINE, SUSPENSION 50 MG: 0.35 |
| S.O. 1575(E) | 180 | Ciprofloxacin, Oral liquid 250mg/5mL(p): 0.75 | no. 312: CIPROFLOXACIN, ORAL SUSPENSION 250 MG: 0.75 |
| S.O. 1575(E) | 185 | Clarithromycin, Oral liquid 125mg/5mL(p): 4.76 | no. 315: CLARITHROMYCIN, SUSPENSION 125 MG: 4.76 |
| S.O. 1575(E) | 218 | Co-trimoxazole [Sulphamethoxazole(A) +Trimethoprim(B)]*, Oral liquid 200 mg (A) + 40 mg(B)/5mL(p): 0.36 | no. 880: TRIMETHOPRIM + SULPHAMETHOXAZOLE, SUSPENSION 200/40 MG: 0.36 |
| S.O. 1575(E) | 241 | Dexamethasone, Injection 4mg/mL (2 ML): 5.21 | no. 375: DEXAMETHASONE, INJECTION 4 MG/ML: 5.21 |
| S.O. 1575(E) | 242 | Dexamethasone, Injection 4mg/mL (5 ML): 2.63 | no. 374: DEXAMETHASONE, INJECTION 4 MG/ML: 2.63 |
| S.O. 1575(E) | 243 | Dexamethasone, Injection 4mg/mL (Pack of 10ML): 1.61 | no. 373: DEXAMETHASONE, INJECTION 4 MG/ML: 1.61 |
| S.O. 1575(E) | 244 | Dexamethasone, Injection 4mg/mL (Pack of 20 ML): 1.38 | no. 370: DEXAMETHASONE, INJECTION 4 MG/ML: 1.38 |
| S.O. 1575(E) | 245 | Dexamethasone, Injection 4mg/mL (Pack of 30ML): 0.93 | no. 376: DEXAMETHASONE, INJECTION 4 MG/ML: 0.93 |
| S.O. 1575(E) | 252 | Dicyclomine, Injection 10mg/mL (Less than 10ML Pack): 3.40 | no. 384: DICYCLOMINE, INJECTION 10 MG: 3.40 |
| S.O. 1575(E) | 253 | Dicyclomine, Injection 10mg/mL (10 ML & more pack)): 2.15 | no. 383: DICYCLOMINE, INJECTION 10 MG: 2.15 |
| S.O. 1575(E) | 256 | Diethylcarbamazine (DEC), Oral liquid 120mg/5mL(p): 0.49 | no. 386: DIETHYLCARBAMAZINE, SYRUP 120 MG: 0.49 |
| S.O. 1575(E) | 316 | Fludrocortisone, Tablet 0.1mg: 13.52 | no. 447: FLUDROCORTISONE, TABLET 100 MCG: 13.52 |
| S.O. 1575(E) | 338 | Gentamicin, Injection 40mg/mL (1.5 ml): 2.97 | no. 477: GENTAMICIN, INJECTION 40 MG: 2.97 |
| S.O. 1575(E) | 340 | Gentamicin, Injection 40mg/mL (Pack of 10ml): 1.55 | no. 475: GENTAMICIN, INJECTION 40 MG: 1.55 |
| S.O. 1575(E) | 341 | Gentamicin, Injection 40mg/mL (Pack of 20ml): 1.59 | no. 479: GENTAMICIN, INJECTION 40 MG: 1.59 |
| S.O. 1575(E) | 342 | Gentamicin, Injection 40mg/mL (Pack of 30ml): 1.26 | no. 480: GENTAMICIN, INJECTION 40 MG: 1.26 |
| S.O. 1575(E) | 343 | Gentamicin, Injection 40mg/mL (2ml): 4.96 | no. 476: GENTAMICIN, INJECTION 40 MG: 4.96 |
| S.O. 1575(E) | 347 | Glycerin/glycerol (as mentioned in IP), Topical - Lotion: 1.26 | no. 487: GLYCEROL, LOTION 15 %: 1.26 |
| S.O. 1575(E) | 348 | Glycerin/glycerol (as mentioned in IP), Topical - Cream: 2.43 | no. 486: GLYCEROL, CREAM 15 %: 2.43 |
| S.O. 1575(E) | 355 | Haloperidol, Oral liquid 2mg/5mL: 2.29 | no. 492: HALOPERIDOL, LIQUID 2 MG: 2.29 |
| S.O. 1575(E) | 359 | Halothane, Liquid for inhalation: 6.25 | no. 498: HALOTHANE, LIQUID 100 %: 6.25 |
| S.O. 1575(E) | 379 | Hydroxy propylmethyl cellulose, Injection 2%: 29.91 | no. 519: HYDROXY PROPYL METHYL CELLULOSE (2 % W/ V), PREFILLED SYRINGE --: 29.91 |
| S.O. 1575(E) | 399 | Irinotecan HCl trihydrate, Solution for injection 20mg/mL: 988.06 | no. 536: IRINOTECAN, INJECTION 40 MG: 988.06 |
| S.O. 1575(E) | 401 | Isoflurane, Liquid for inhalation: 9.88 | no. 538: ISOFLURANE, LIQUID 100 %: 9.88 |
| S.O. 1575(E) | 459 | Lignocaine (A) +Adrenaline(B), Injection 2%(A)+1:200000(5 mcg/mL)(B): 1.08 | no. 597: LIDOCAINE + ADRENALINE, INJECTION 2%/0.005MG: 1.08 |
| S.O. 1575(E) | 498 | Metoclopramide, Injection 5mg/mL (Less than 10ML Pack): 2.74 | no. 636: METOCLOPRAMIDE, INJECTION 5 MG/ML: 2.74 |
| S.O. 1575(E) | 499 | Metoclopramide, Injection 5mg/mL (10 ML & More Pack): 1.67 | no. 635: METOCLOPRAMIDE, INJECTION 5 MG/ML: 1.67 |
| S.O. 1575(E) | 500 | Metoclopramide, Oral liquid 5mg/5mL(p): 0.51 | no. 637: METOCLOPRAMIDE, SYRUP 5 MG: 0.51 |
| S.O. 1575(E) | 510 | Metronidazole, Injection 500mg/100mL: 0.21 | no. 647: METRONIDAZOLE, INJECTION 500 MG: 0.21 |
| S.O. 1575(E) | 529 | Naloxone, Injection 0.4mg/mL: 94.95 | no. 666: NALOXONE, INJECTION 400 MCG: 94.94 |
| S.O. 1575(E) | 555 | Ondansetron, Oral liquid 2mg/5mL(p): 1.29 | no. 691: ONDANSETRON, ORAL SOLUTION 2 MG: 1.29 |
| S.O. 1575(E) | 572 | Paracetamol, Oral liquid 120 mg/5 mL (p): 0.62 | no. 712: PARACETAMOL, SUSPENSION 120 MG: 0.62 |
| S.O. 1575(E) | 576 | Paracetamol, Injection 150mg/mL (2ML): 4.07 | no. 709: PARACETAMOL, INJECTION 150 MG: 4.07 |
| S.O. 1575(E) | 577 | Paracetamol, Injection 150mg/mL (100 ML): 1.64 | no. 710: PARACETAMOL, INJECTION 150 MG: 1.64 |
| S.O. 1575(E) | 584 | Pheniramine, Injection 22.75mg/mL (2ml): 2.83 | no. 722: PHENIRAMINE, INJECTION 22.75 MG: 2.83 |
| S.O. 1575(E) | 585 | Pheniramine, Injection 22.75mg/mL (10ml): 2.11 | no. 723: PHENIRAMINE, INJECTION 22.75 MG: 2.11 |
| S.O. 1575(E) | 596 | Phenytoin, Oral liquid 125mg/5mL(p): 1.13 | no. 736: PHENYTOIN, ORAL SUSPENSION 125 MG: 1.13 |
| S.O. 1575(E) | 614 | Prednisolone, Oral liquid 5mg/5mL(p): 0.50 | no. 752: PREDNISOLONE, SUSPENSION 5 MG: 0.50 |
| S.O. 1575(E) | 667 | Salbutamol, Oral liquid 2mg/5mL: 0.18 | no. 803: SALBUTAMOL, SYRUP 2 MG: 0.18 |
| S.O. 1575(E) | 721 | Tetanus toxoid, As licensed (5ml): 26.14 | no. 858: TETANUS, INJECTION 0.5 ML: 26.14 |
| S.O. 1575(E) | 727 | Thiopentone, Powder for injection 1g: 56.65 | no. 867: THIOPENTAL SODIUM, INJECTION 1000 MG: 56.65 |
| S.O. 1575(E) | 728 | Thiopentone, Powder for injection 0.5g: 46.79 | no. 866: THIOPENTAL SODIUM, INJECTION 500 MG: 46.79 |
| S.O. 1575(E) | 732 | Tramadol, Injection 50mg/mL (upto 2ml pack): 12.07 | no. 871: TRAMADOL, INJECTION 50 MG: 12.07 |
| S.O. 1575(E) | 92 | BCG vaccine, As licensed: 8.20 | no. 237: BCG, VACCINE 40 MG: 8.20 |
| S.O. 1575(E) | 473 | Measles vaccine, As licensed: 51.40 | no. 609: MEASLES, INJECTION 0.5 ML: 51.40 |
| S.O. 1575(E) | 562 | Oxaliplatin, Injection 5 mg/mL in 10 mL vial: 2287.59 | no. 697: OXALIPLATIN, INJECTION 50 MG: 2287.59 |
| S.O. 1575(E) | 95 | Benzathine benzylpenicillin, Powder for Injection 6 lac units: 11.97 | no. 240: BENZATHINE BENZYLPENICILLIN, POWDER FOR INJECTION 600000 IU: 11.97 |
| S.O. 1581(E) | 10 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), 1 Tablet 100 mg(A) + 1 Tablet (750 mg+ 37.5 mg) (B): 37.60 | no. 16: Artesunate (A) + Sulphadoxine -Pyrimethamine (B), Tablet 100 mg(A) + 1 Tablet (750 mg+ 37.5 mg) (B): 37.60 |
| S.O. 1581(E) | 11 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), 1 Tablet 150 mg(A) + 2 Tablet (500 mg+ 25 mg) (B): 51.05 | no. 17: Artesunate (A) + Sulphadoxine -Pyrimethamine (B), Tablet 150 mg(A) + 2 Tablet (500 mg+ 25 mg) (B): 51.05 |
| S.O. 1581(E) | 12 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), 1 Tablet 200 mg(A) + 2 Tablet (750 mg+ 37.5 mg) (B): 46.54 | no. 18: Artesunate (A) + Sulphadoxine -Pyrimethamine (B), Tablet 200 mg(A) + 2 Tablet (750 mg+ 37.5 mg) (B): 46.54 |
| S.O. 1581(E) | 13 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), 1 Tablet 25 mg(A) + 1 Tablet (250 mg+ 12.5 mg) (B): 25.07 | no. 19: Artesunate (A) + Sulphadoxine -Pyrimethamine (B), Tablet 25 mg(A) + 1 Tablet (250 mg+ 12.5 mg) (B): 25.07 |
| S.O. 1581(E) | 15 | Benzyl penicillin, Powder for Injection 10 Lac Units: 14.92 | no. 22: Benzyl penicillin, Powder For Injection 1000000: 14.92 |
| S.O. 1581(E) | 22 | Cefazolin, Powder for Injection 1 gm: 31.29 | no. 29: Cefazolin, Powder For Injection 1000 mg: 31.29 |
| S.O. 1581(E) | 33 | Daunarubicin, Powder for I.V. Injection 20 mg (5 mg/ml): 310.03 | no. 40: Daunorubicin, Powder For Injection 20 mg: 310.03 |
| S.O. 1581(E) | 37 | Dicyclomine, Oral Solution 10mg/5ml: 0.20 | no. 44: Dicyclomine, Injection 10 mg/ml (1ml & 2ml Pack): 0.20 |
| S.O. 1581(E) | 45 | Glucose, Injection 50%: 0.62 | no. 55: Glucose, Injection 5%: 0.62 |
| S.O. 1581(E) | 125 | TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ≤5Lf (≥ 2IU) Tetanus Toxoid ≥ 5Lf (≥ 40IU): 23.89 | no. 133: TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ?5Lf (? 2IU) Tetanus Toxoid ? 5Lf (? 40IU) 5 LF: 23.89 |
| S.O. 1581(E) | 126 | TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ≤5Lf (≥ 2IU) Tetanus Toxoid ≥ 5Lf (≥ 40IU): 224.52 | no. 135: TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ?5Lf (? 2IU) Tetanus Toxoid ? 5Lf (? 40IU) 5 LF: 224.52 |
| S.O. 1581(E) | 127 | TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ≤25Lf (≥ 30IU) Tetanus Toxoid ≥ 5Lf (≥ 40IU): 20.48 | no. 134: TD Vaccine, Each dose of 0.5ml contains: Diphtheria Toxoid ?25Lf (? 30IU) Tetanus Toxoid ? 5Lf (? 40IU) 25 LF: 20.48 |
| S.O. 1581(E) | 130 | Tramadol, Injection 50 mg/ml (20 ml Pack): 1.59 | no. 138: Tramadol, Injection 50 mg: 1.59 |
| S.O. 1586(E) | 1 | Metronidazole, Injection (0.5%w/v) /500mg/100ml in 100ml pack for packages in non-glass with special features: 0.25 | no. 17: METRONIDAZOLE, INJECTION 500mg/100ml in 100ml pack for packages in non-glass container: 0.25 |
| S.O. 1588(E) | 1 | Piperacillin (A) + Tazobactam (B), Powder for Injection 2 g (A) + 250 mg(B): 225.56 | no. 19: PIPERACILLIN + TAZOBACTAM, INJECTION 2000/250 MG: 225.56 |
| S.O. 1588(E) | 2 | Piperacillin (A) + Tazobactam (B), Powder for Injection 4 g (A) + 500 mg(B): 470.34 | no. 20: PIPERACILLIN + TAZOBACTAM, INJECTION 4000/500 MG: 470.34 |
| S.O. 1589(E) | 1 | Meropenem, Powder for Injection 500 mg (as trihydrate): 851.43 | no. 21: MEROPENEM, INJECTION 1000 MG: 851.43 |
| S.O. 1589(E) | 2 | Meropenem, Powder for Injection 1000 mg (as trihydrate): 1121.96 | no. 22: MEROPENEM, INJECTION 500 MG: 1121.96 |

## Name: 127

The order's name is shown. Where both names mean one medicine, the matcher knows both (`scripts/nppa_readings.py`).

| Order | No. | The order says | The table says |
|---|---|---|---|
| S.O. 1575(E) | 1 | 5-amino salicylic Acid (Mesalazine/Mesalamine), Suppository 500 mg: 17.86 | no. 148: 5-AMINOSALICYLIC ACID, SUPPOSITORY 500 MG: 17.86 |
| S.O. 1575(E) | 2 | 5-amino salicylic Acid (Mesalazine/Mesalamine), Retention Enema (Foam): 17.11 | no. 623: MESALAZINE, FOAM 1000 MG: 17.11 |
| S.O. 1575(E) | 3 | 5-amino salicylic Acid (Mesalazine/Mesalamine), Retention Enema (Liquid): 2.17 | no. 624: MESALAZINE, LIQUID 4000 MG: 2.17 |
| S.O. 1575(E) | 10 | Acetazolamide, Capsule 250mg: 5.17 | no. 154: ACETAZOLAMIDE SYSTEMIC, CAPSULE 250 MG: 5.17 |
| S.O. 1575(E) | 11 | Acetylsalicylic acid, Enteric coated Tablet 75 mg: 0.36 | no. 214: ASPIRIN, TABLET DT 75 MG: 0.36 |
| S.O. 1575(E) | 13 | Acetylsalicylic acid, Conventional / Effervescent / Dispersible / Enteric coated Tablets 325 mg: 0.68 | no. 215: ASPIRIN, TABLET 325 MG: 0.68 |
| S.O. 1575(E) | 17 | Acyclovir, Powder for Injection 250 mg: 436.64 | no. 158: ACICLOVIR, INJECTION 250 MG: 436.64 |
| S.O. 1575(E) | 19 | Acyclovir, Tablet 800mg: 38.57 | no. 159: ACICLOVIR, TABLET 800 MG: 38.57 |
| S.O. 1575(E) | 20 | Acyclovir, Ointment 3%: 11.95 | no. 157: ACICLOVIR, OINTMENT 3 %: 11.95 |
| S.O. 1575(E) | 44 | Amoxicillin, Powder for Injection 250 mg: 25.38 | no. 191: AMOXYCILLIN, INJECTION 250 MG: 25.38 |
| S.O. 1575(E) | 45 | Amoxicillin, Powder for Injection 500 mg: 55.96 | no. 192: AMOXYCILLIN, INJECTION 500 MG: 55.96 |
| S.O. 1575(E) | 46 | Amoxicillin, Oral liquid 125 mg/5 mL (p): 1.05 | no. 190: AMOXYCILLIN, SUSPENSION 125 MG: 1.05 |
| S.O. 1575(E) | 47 | Amoxicillin (A) + Clavulanic acid (B), Powder for Injection 500mg (A) + 100mg (B): 103.78 | no. 196: AMOXYCILLIN + CLAVULANIC ACID, INJECTION 500/100 MG: 103.78 |
| S.O. 1575(E) | 48 | Amoxicillin (A) + Clavulanic acid (B), Dry Syrup 125mg (A) + 31.25mg (B)/5mL(p): 2.10 | no. 193: AMOXYCILLIN + CLAVULANIC ACID, DRY SYRUP 125/31.25 MG: 2.10 |
| S.O. 1575(E) | 49 | Amoxicillin (A) + Clavulanic acid (B), Powder for Injection 1 g (A) +200mg (B): 145.06 | no. 195: AMOXYCILLIN + CLAVULANIC ACID, INJECTION 1000/200 MG: 145.06 |
| S.O. 1575(E) | 51 | Amoxicillin (A) +Clavulanic acid (B), Oral liquid 200 mg (A) + 28.5mg(B)/5 mL(p): 2.07 | no. 194: AMOXYCILLIN + CLAVULANIC ACID, ORAL SUSPENSION 200/28.5 MG: 2.07 |
| S.O. 1575(E) | 52 | Amphotericin B, Conventional Injection 50mg/vial: 232.86 | no. 197: AMPHOTERICIN B - CONVENTIONAL, INJECTION 50 MG: 232.86 |
| S.O. 1575(E) | 57 | Anti-rabies immunoglobulin, Injection 150 IU/ml: 3182.21 | no. 203: ANTI RABIES SERA - IMMUNOGLOBULINS, INJECTION 150 IU: 3182.21 |
| S.O. 1575(E) | 61 | Anti- tetanus immunoglobulin, As licensed (1000IU): 2748.64 | no. 862: TETANUS, INJECTION 1000 IU: 2748.64 |
| S.O. 1575(E) | 68 | Artesunate (A) + Sulphadoxine - Pyrimethamine (B), Combi pack (A+B) 1 Tablet 50mg (A) + 1Tablet (500mg + 25mg) (B): 23.09 | no. 211: ARTESUNATE + SULFADOXINE + PYRIMETHAMINE, KIT 50/500/25 MG: 23.09 |
| S.O. 1575(E) | 77 | Atropine, Drops 1%: 4.04 | no. 223: ATROPINE EYE DROPS / OINTMENT, DROPS 1 %: 4.04 |
| S.O. 1575(E) | 78 | Atropine, Ointment 1%: 4.82 | no. 224: ATROPINE EYE DROPS / OINTMENT, OINTMENT 1 %: 4.82 |
| S.O. 1575(E) | 93 | Bendamustine hydrochloride, Injection 100 mg/vial: 5065.58 | no. 238: BENDAMUSTINE, INJECTION 100 MG: 5065.58 |
| S.O. 1575(E) | 100 | Betamethasone valerate, Cream 0.05%: 0.68 | no. 247: BETAMETHASONE, CREAM 0.05 %: 0.68 |
| S.O. 1575(E) | 101 | Betamethasone valerate, Lotion 0.05%: 0.67 | no. 248: BETAMETHASONE, LOTION 0.05 %: 0.67 |
| S.O. 1575(E) | 102 | Betamethasone valerate, Gel 0.05%: 0.48 | no. 246: BETAMETHASONE, GEL 0.05 %: 0.48 |
| S.O. 1575(E) | 103 | Betamethasone valerate, Cream 0.1%: 1.07 | no. 245: BETAMETHASONE, CREAM 0.1 %: 1.07 |
| S.O. 1575(E) | 114 | Budesonide, Nasal Spray 100 mcg/dose: 0.83 | no. 259: BUDESONIDE NASAL SPRAY, NASAL SPRAY 100 MCG: 0.83 |
| S.O. 1575(E) | 115 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 400 mcg (A) + 6 mcg (B): 7.12 | no. 463: FORMOTERAL + BUDESONIDE, INHALER 6/400 MCG: 7.12 |
| S.O. 1575(E) | 116 | Budesonide (A)+ Formoterol (B), Inhalation (MDI) 100 mcg (A) + 6 mcg (B): 2.17 | no. 466: FORMOTERAL + BUDESONIDE, INHALER 6/100 MCG: 2.17 |
| S.O. 1575(E) | 117 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 100 mcg (A) + 6 mcg (B): 4.43 | no. 461: FORMOTERAL + BUDESONIDE, CAPSULE 6/100 MCG: 4.43 |
| S.O. 1575(E) | 118 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 200 mcg (A) + 6 mcg (B): 5.86 | no. 465: FORMOTERAL + BUDESONIDE, INHALER 6/200 MCG: 5.86 |
| S.O. 1575(E) | 119 | Budesonide (A) + Formoterol (B), Inhalation (MDI) 200mcg (A) + 6mcg (B): 3.03 | no. 464: FORMOTERAL + BUDESONIDE, INHALER 6/200 MCG: 3.03 |
| S.O. 1575(E) | 120 | Budesonide (A) + Formoterol (B), Inhalation (MDI) 400mcg (A) + 6mcg (B): 3.45 | no. 462: FORMOTERAL + BUDESONIDE, INHALER 6/400 MCG: 3.45 |
| S.O. 1575(E) | 169 | Cholecalciferol, Tablet 1000 IU: 4.42 | no. 899: VITAMIN D3 (CHOLECALCIFEROL), TABLET 1000 IU: 4.42 |
| S.O. 1575(E) | 170 | Cholecalciferol, Oral liquid 400 IU/mL: 2.68 | no. 900: VITAMIN D3 (CHOLECALCIFEROL), SYRUP 400 IU: 2.68 |
| S.O. 1575(E) | 171 | Cholecalciferol, Tablet 60000 IU: 23.04 | no. 901: VITAMIN D3 (CHOLECALCIFEROL), TABLET 60000 IU: 23.04 |
| S.O. 1575(E) | 172 | Cholecalciferol, Capsule 60000 IU: 31.52 | no. 896: VITAMIN D3 (CHOLECALCIFEROL), CAPSULE 60000 IU: 31.52 |
| S.O. 1575(E) | 173 | Cholecalciferol, Capsule 1000 IU: 5.01 | no. 898: VITAMIN D3 (CHOLECALCIFEROL), CAPSULE 1000 IU: 5.01 |
| S.O. 1575(E) | 174 | Cholecalciferol, Solid oral dosage form 60000 IU Sachet/Granules/Powder: 34.79 | no. 897: VITAMIN D3 (CHOLECALCIFEROL), GRANULES 60000 IU: 34.79 |
| S.O. 1575(E) | 175 | Cholecalciferol, Solid oral dosage form 1000 IU Sachet/Granules/Powder: 23.69 | no. 902: VITAMIN D3 (CHOLECALCIFEROL), GRANULES 1000 IU: 23.69 |
| S.O. 1575(E) | 194 | Clomiphene citrate, Capsule 50mg: 28.03 | no. 327: CLOMIFENE, CAPSULE 50 MG: 28.03 |
| S.O. 1575(E) | 195 | Clomiphene citrate, Capsule 100 mg: 52.37 | no. 326: CLOMIFENE, CAPSULE 100 MG: 52.37 |
| S.O. 1575(E) | 196 | Clomiphene citrate, Tablet 100 mg: 14.28 | no. 328: CLOMIPHENE, TABLET 100 MG: 14.28 |
| S.O. 1575(E) | 197 | Clomiphene citrate, Tablet 50mg: 9.05 | no. 329: CLOMIPHENE, TABLET 50 MG: 9.05 |
| S.O. 1575(E) | 218 | Co-trimoxazole [Sulphamethoxazole(A) +Trimethoprim(B)]*, Oral liquid 200 mg (A) + 40 mg(B)/5mL(p): 0.36 | no. 880: TRIMETHOPRIM + SULPHAMETHOXAZOLE, SUSPENSION 200/40 MG: 0.36 |
| S.O. 1575(E) | 254 | Diethylcarbamazine (DEC), Tablet 100mg: 1.71 | no. 387: DIETHYLCARBAMAZINE, TABLET 100 MG: 1.71 |
| S.O. 1575(E) | 255 | Diethylcarbamazine (DEC), Tablet 50mg: 0.57 | no. 385: DIETHYLCARBAMAZINE, TABLET 50 MG: 0.57 |
| S.O. 1575(E) | 256 | Diethylcarbamazine (DEC), Oral liquid 120mg/5mL(p): 0.49 | no. 386: DIETHYLCARBAMAZINE, SYRUP 120 MG: 0.49 |
| S.O. 1575(E) | 265 | Disposable Pen containing Insulin Glargine, Injection 100 IU/ml: 250.00 | no. 481: GLARGINE, DISPOSABLE PEN 100 IU: 250.00 |
| S.O. 1575(E) | 279 | D-Penicillamine, Capsule 250 mg: 16.02 | no. 715: PENICILLAMINE, CAPSULE 250 MG: 16.02 |
| S.O. 1575(E) | 280 | DPT+ Hib+ Hep B Vaccine, As licensed: 77.47 | no. 410: DPT + Hib + Hep B, VACCINE --: 77.47 |
| S.O. 1575(E) | 347 | Glycerin/glycerol (as mentioned in IP), Topical - Lotion: 1.26 | no. 487: GLYCEROL, LOTION 15 %: 1.26 |
| S.O. 1575(E) | 348 | Glycerin/glycerol (as mentioned in IP), Topical - Cream: 2.43 | no. 486: GLYCEROL, CREAM 15 %: 2.43 |
| S.O. 1575(E) | 360 | Heparin, Injection 1000IU/mL: 21.72 | no. 696: OTHER HEPARINS, SOLUTION 1000 IU: 21.72 |
| S.O. 1575(E) | 361 | Heparin, Injection 5000IU/mL: 61.40 | no. 882: UNFRACTIONATED HEPARINS - SYSTEMIC, INJECTION 5000 IU: 61.40 |
| S.O. 1575(E) | 362 | Hepatitis B immunoglobulin, As Licensed: 5630.73 | no. 500: HEPATITIS IMMUNOGLOBULIN, INJECTION --: 5630.73 |
| S.O. 1575(E) | 363 | Hepatitis B vaccine, As Licensed: 80.71 | no. 499: HEPATITIS B, VACCINE --: 80.71 |
| S.O. 1575(E) | 364 | Homatropine, Drops 2%: 6.55 | no. 501: HOMATROPINE EYE DROPS / OINTMENT, EYE DROPS 2 %: 6.55 |
| S.O. 1575(E) | 379 | Hydroxy propylmethyl cellulose, Injection 2%: 29.91 | no. 519: HYDROXY PROPYL METHYL CELLULOSE (2 % W/ V), PREFILLED SYRINGE --: 29.91 |
| S.O. 1575(E) | 383 | Hyoscine butylbromide, Injection 20 mg/ml: 11.51 | no. 521: HYOSCINE, INJECTION 20 MG: 11.51 |
| S.O. 1575(E) | 392 | Imatinib, Capsule 100mg: 75.25 | no. 530: IMATINIB MESYLATE, CAPSULE 100 MG: 75.25 |
| S.O. 1575(E) | 393 | Insulin (Soluble), Injection 40 IU/ml: 17.40 | no. 532: INTERMEDIATE-ACTING INSULIN(SOLUBLE), INJECTION 40 IU/ ML: 17.40 |
| S.O. 1575(E) | 394 | Insulin Glargine, Injection 100 IU/ml: 208.34 | no. 482: GLARGINE, INJECTION 100 IU: 208.34 |
| S.O. 1575(E) | 395 | Insulin Intermediate Acting (NPH), Injection 40IU/mL: 17.40 | no. 531: INTERMEDIATE-ACTING INSULIN(SOLUBLE), INJECTION 40 IU/ ML: 17.40 |
| S.O. 1575(E) | 399 | Irinotecan HCl trihydrate, Solution for injection 20mg/mL: 988.06 | no. 536: IRINOTECAN, INJECTION 40 MG: 988.06 |
| S.O. 1575(E) | 410 | IUD containing Copper, As licensed: 287.77 | no. 547: IUDS CONTAINING COPPER, DEVICE --: 287.76 |
| S.O. 1575(E) | 413 | Japanese encephalitis vaccine, As licensed (4mcg to 6 mcg): 693.43 | no. 550: Japanese Encephalitis, VACCINE 4 MCG to 6 MCG: 693.42 |
| S.O. 1575(E) | 414 | Japanese encephalitis vaccine, As licensed (upto 3 mcg): 531.12 | no. 551: Japanese Encephalitis, VACCINE Upto 3 MCG: 531.11 |
| S.O. 1575(E) | 427 | Leuprolide acetate, Powder for injection 22.5 mg: 17491.66 | no. 566: LEUPRORELIN, INJECTION 22.5 MG: 17491.66 |
| S.O. 1575(E) | 428 | Leuprolide acetate, Powder for injection 11.25mg: 9517.65 | no. 565: LEUPRORELIN, INJECTION 11.25 MG: 9517.65 |
| S.O. 1575(E) | 429 | Leuprolide acetate, Powder for injection 3.75 mg: 3187.41 | no. 567: LEUPRORELIN, INJECTION 3.75 MG: 3187.41 |
| S.O. 1575(E) | 455 | Lignocaine, Injection 1%: 9.08 | no. 595: LIDOCAINE, INJECTION 1 %: 9.08 |
| S.O. 1575(E) | 456 | Lignocaine, Injection 5% with 7.5% glucose: 3.58 | no. 594: LIDOCAINE, INJECTION 5 % with 7.5 %: 3.58 |
| S.O. 1575(E) | 457 | Lignocaine, Topical forms 2-5 %: 1.11 | no. 593: LIDOCAINE, Topical forms 2-5%: 1.11 |
| S.O. 1575(E) | 458 | Lignocaine, Injection 2%: 1.17 | no. 596: LIDOCAINE, INJECTION 2 %: 1.17 |
| S.O. 1575(E) | 459 | Lignocaine (A) +Adrenaline(B), Injection 2%(A)+1:200000(5 mcg/mL)(B): 1.08 | no. 597: LIDOCAINE + ADRENALINE, INJECTION 2%/0.005MG: 1.08 |
| S.O. 1575(E) | 465 | Lopinavir (A) + Ritonavir(B), Tablet 200 mg (A) + 50mg (B): 49.12 | no. 798: RITONAVIR + LOPINAVIR, TABLET 50/200 MG: 49.12 |
| S.O. 1575(E) | 477 | Medroxyprogesterone acetate, Injection 150mg/mL: 296.72 | no. 613: MEDROXYPROGESTERONE INJECTABLE, INJECTION 150 MG: 296.71 |
| S.O. 1575(E) | 528 | N-acetylcysteine, Injection 200 mg/mL: 24.21 | no. 155: ACETYLCYSTEINE, INJECTION 200 MG: 24.21 |
| S.O. 1575(E) | 534 | Nicotine (for nicotine replacement therapy), Lozenge 2mg: 8.11 | no. 674: NICOTINE, LOZENGES 2 MG: 8.11 |
| S.O. 1575(E) | 535 | Nicotine (for nicotine replacement therapy), Gum 2 mg: 8.80 | no. 676: NICOTINE, GUM 2 MG: 8.80 |
| S.O. 1575(E) | 536 | Nicotine (for nicotine replacement therapy), Gum 4 mg: 10.90 | no. 671: NICOTINE, GUM 4 MG: 10.90 |
| S.O. 1575(E) | 537 | Nicotine (for nicotine replacement therapy), Lozenge 4mg: 9.98 | no. 672: NICOTINE, LOZENGES 4 MG: 9.98 |
| S.O. 1575(E) | 538 | Nicotine (for nicotine replacement therapy), Oral Dosage forms 2mg Pastille: 7.29 | no. 675: NICOTINE, PASTILLES 2 MG: 7.29 |
| S.O. 1575(E) | 539 | Nicotine (for nicotine replacement therapy), Oral Dosage forms 4mg Pastille: 8.02 | no. 673: NICOTINE, PASTILLES 4 MG: 8.02 |
| S.O. 1575(E) | 546 | Noradrenaline, Injection 2mg/mL: 20.65 | no. 683: NOREPINEPHRINE, INJECTION 2 MG: 20.65 |
| S.O. 1575(E) | 558 | Oral Rehydration Salts, As Licensed: 1.02 | no. 172: ALL ORAL ELECTROLYTES - ORS, POWDER --: 1.02 |
| S.O. 1575(E) | 559 | Oral Rehydration Salts, As licensed: 0.15 | no. 173: ALL ORAL ELECTROLYTES - ORS, SYRUP --: 0.15 |
| S.O. 1575(E) | 560 | Ormeloxifene (Centchroman), Tablet 30mg: 8.65 | no. 695: ORMELOXIFENE, TABLET 30 MG: 8.65 |
| S.O. 1575(E) | 563 | Oxygen – Liquid Medical Oxygen, As licensed for medical purpose: 17.43 | no. 700: OXYGEN, LIQUID MEDICAL OXYGEN --: 17.43 |
| S.O. 1575(E) | 564 | Oxygen (in cylinder), As licensed for medical purpose: 29.52 | no. 699: OXYGEN, IN CYLINDER --: 29.52 |
| S.O. 1575(E) | 578 | Peritoneal dialysis solution, As licensed: 0.22 | no. 716: PERITONEAL DIALYSIS SOLUTIONS, INFUSION --: 0.22 |
| S.O. 1575(E) | 599 | Phytomenadione (Vitamin K1), Injection 10mg/mL: 54.36 | no. 737: PHYTOMENADIONE, INJECTION 10 MG: 54.36 |
| S.O. 1575(E) | 600 | Phytomenadione (Vitamin K1), Tablet 10mg: 14.89 | no. 738: PHYTOMENADIONE (VITAMINK1)10 MG, TABLET 10 MG: 14.89 |
| S.O. 1575(E) | 612 | Pralidoxime chloride (2- PAM), Injection 25mg/mL: 4.67 | no. 750: PRALIDOXIME, INJECTION 25 MG: 4.67 |
| S.O. 1575(E) | 620 | Premix Insulin 30:70 Injection (Regular:NPH), Injection 40 IU /ml: 17.40 | no. 509: HUMAN PREMIX INSULIN, INJECTION 40 IU: 17.40 |
| S.O. 1575(E) | 632 | Protamine Sulphate, Injection 10mg/mL: 10.01 | no. 769: PROTAMINE, INJECTION 10 MG: 10.01 |
| S.O. 1575(E) | 641 | Rabies vaccine, As licensed: 387.80 | no. 204: ANTI RABIES VACCINE - ARV, VACCINE --: 387.80 |
| S.O. 1575(E) | 648 | Riboflavin, Tablet 10mg: 1.12 | no. 784: RIBOFLAVINE, TABLET 10 MG: 1.12 |
| S.O. 1575(E) | 663 | Rota virus vaccine, As licensed: 875.10 | no. 800: ROTAVIRUS, VACCINE --: 875.09 |
| S.O. 1575(E) | 672 | Snake venom antiserum, Lyophilized polyvalent - As Licensed: 681.24 | no. 810: Snake venom antiserum- Lyophilized polyvalent, INJECTION --: 681.23 |
| S.O. 1575(E) | 673 | Snake Venom Antiserum, Soluble/ Liquid Polyvalent - As Licensed: 438.96 | no. 811: Snake Venom Antiserum-Soluble/ Liquid Polyvalent, INJECTION --: 438.96 |
| S.O. 1575(E) | 715 | Tenofovir Alafenamide Fumarate (TAF), Tablet 25mg: 50.04 | no. 854: TENOFOVIR ALAFENAMIDE, TABLET 25 MG: 50.04 |
| S.O. 1575(E) | 716 | Tenofovir Disproxil Fumarate (A) + Lamivudine (B), Tablet 300mg (A) + 300mg(B): 46.67 | no. 855: TENOFOVIR (A)+LAMIVUDINE (B), TABLET 300 MG(A) + 300 MG(B): 46.67 |
| S.O. 1575(E) | 717 | Tenofovir Disproxil Fumarate (A) +Lamivudine (B)+ Efavirenz(C), Tablet 300mg(A)+ 300mg (B) + 600mg(C): 105.32 | no. 856: TENOFOVIR (A)+LAMIVUDINE (B) + EFAVIRENZ (C), TABLET 300 MG(A) + 300 MG(B) + 600 MG�: 105.31 |
| S.O. 1575(E) | 718 | Tenofovir Disproxil Fumarate (TDF)*, Tablet 300mg: 46.94 | no. 853: TENOFOVIR, TABLET 300 MG: 46.94 |
| S.O. 1575(E) | 719 | Tenofovir Disproxil Fumarate + Lamivudine + Dolutegravir, Tablet 300mg + 300mg + 50 mg: 117.75 | no. 400: DOLUTEGRAVIR + LAMIVUDINE + TENOFOVIR, TABLET 50/300/300 MG: 117.74 |
| S.O. 1575(E) | 721 | Tetanus toxoid, As licensed (5ml): 26.14 | no. 858: TETANUS, INJECTION 0.5 ML: 26.14 |
| S.O. 1575(E) | 722 | Tetanus toxoid, As licensed (0.5ml): 12.77 | no. 861: TETANUS, INJECTION 0.5 ML: 12.77 |
| S.O. 1575(E) | 726 | Thiamine, Injection 100 mg/mL: 27.34 | no. 895: VITAMIN B1 PLAIN (WITH ADDITIVES), INJECTION 100 MG: 27.34 |
| S.O. 1575(E) | 727 | Thiopentone, Powder for injection 1g: 56.65 | no. 867: THIOPENTAL SODIUM, INJECTION 1000 MG: 56.65 |
| S.O. 1575(E) | 728 | Thiopentone, Powder for injection 0.5g: 46.79 | no. 866: THIOPENTAL SODIUM, INJECTION 500 MG: 46.79 |
| S.O. 1575(E) | 741 | Tropicamide, Eye drop 1 %: 9.65 | no. 881: TROPICAMIDE EYE DROPS / OINTMENT, DROPS 1 %: 9.65 |
| S.O. 1575(E) | 763 | Zidovudine (A) +Lamivudine(B), Tablet 300mg(A)+150mg(B): 21.60 | no. 558: LAMIVUDINE + ZIDOVUDINE, TABLET 150/300 MG: 21.60 |
| S.O. 1575(E) | 59 | Anti- tetanus immunoglobulin, As licensed (250IU): 1274.68 | no. 859: TETANUS, INJECTION 250 IU: 1274.68 |
| S.O. 1575(E) | 60 | Anti- tetanus immunoglobulin, As licensed (500IU): 1920.79 | no. 860: TETANUS, INJECTION 500 IU: 1920.79 |
| S.O. 1575(E) | 92 | BCG vaccine, As licensed: 8.20 | no. 237: BCG, VACCINE 40 MG: 8.20 |
| S.O. 1575(E) | 472 | Measles Rubella vaccine, As licensed: 72.90 | no. 801: RUBELLA (GERMAN MEASLES), INJECTION --: 72.90 |
| S.O. 1575(E) | 473 | Measles vaccine, As licensed: 51.40 | no. 609: MEASLES, INJECTION 0.5 ML: 51.40 |
| S.O. 1575(E) | 58 | Anti-rabies immunoglobulin, Injection 300 IU/ml: 112.19 | no. 202: ANTI RABIES SERA - IMMUNOGLOBULINS, INJECTION 300 IU: 112.19 |
| S.O. 1581(E) | 33 | Daunarubicin, Powder for I.V. Injection 20 mg (5 mg/ml): 310.03 | no. 40: Daunorubicin, Powder For Injection 20 mg: 310.03 |
| S.O. 1581(E) | 80 | Methylrosanilinium chloride (Gentian Violet), Paint 1%: 0.10 | no. 53: GENTIAN VIOLET, PAINT 1 %: 0.10 |
| S.O. 1581(E) | 88 | Oral poliomyelitis vaccine, : 130.73 | no. 96: Oral poliomyelitis, Vaccine --: 130.73 |
| S.O. 1582(E) | 3 | Condoms, : 11.65 | no. 3: Condom, CONDOM: 11.65 |
| S.O. 1586(E) | 4 | Dextrose (Glucose), Injection (25% w/v) in 100 ml pack for packages in non-glass with special features: 0.24 | no. 18: GLUCOSE, Injection 25% in 100 ml pack for packages in non-glass container: 0.24 |
| S.O. 1586(E) | 5 | Dextrose (Glucose), Injection (25% w/v) in 500 ml pack for packages in non-glass with special features: 0.24 | no. 14: GLUCOSE, INJECTION 25 % in 500ml pack for packages in non-glass container: 0.24 |

## Form or wording: 236

Mostly "per ml" missing from the table, which would make a strength per ml look like the content of a vial.

| Order | No. | The order says | The table says |
|---|---|---|---|
| S.O. 1575(E) | 8 | Abacavir (A) +Lamivudine(B), Tablet 600mg (A) +300mg (B): 74.06 | no. 152: ABACAVIR (A)+LAMIVUDINE (B), TABLET 600 (A) + 300 MG (B): 74.06 |
| S.O. 1575(E) | 11 | Acetylsalicylic acid, Enteric coated Tablet 75 mg: 0.36 | no. 214: ASPIRIN, TABLET DT 75 MG: 0.36 |
| S.O. 1575(E) | 12 | Acetylsalicylic acid, Conventional/Effervescent/Dispersible/ Enteric coated Tablets 150 mg: 0.72 | no. 156: ACETYLSALICYLIC ACID, EFFERVESCENT/ DISPERSIBLE/ ENTERIC COATED TABLET 150 MG: 0.72 |
| S.O. 1575(E) | 13 | Acetylsalicylic acid, Conventional / Effervescent / Dispersible / Enteric coated Tablets 325 mg: 0.68 | no. 215: ASPIRIN, TABLET 325 MG: 0.68 |
| S.O. 1575(E) | 17 | Acyclovir, Powder for Injection 250 mg: 436.64 | no. 158: ACICLOVIR, INJECTION 250 MG: 436.64 |
| S.O. 1575(E) | 22 | Adenosine, Injection 3mg/mL: 95.09 | no. 165: ADENOSINE, INJECTION 3 MG: 95.09 |
| S.O. 1575(E) | 23 | Adrenaline, Injection 1mg/mL: 12.52 | no. 166: ADRENALINE, INJECTION 1 MG: 12.52 |
| S.O. 1575(E) | 30 | Amikacin, Injection 250mg/mL: 55.47 | no. 175: AMIKACIN, INJECTION 250 MG: 55.47 |
| S.O. 1575(E) | 33 | Amiodarone, Injection 50mg/mL: 21.64 | no. 176: AMIODARONE, INJECTION 50 MG: 21.64 |
| S.O. 1575(E) | 44 | Amoxicillin, Powder for Injection 250 mg: 25.38 | no. 191: AMOXYCILLIN, INJECTION 250 MG: 25.38 |
| S.O. 1575(E) | 45 | Amoxicillin, Powder for Injection 500 mg: 55.96 | no. 192: AMOXYCILLIN, INJECTION 500 MG: 55.96 |
| S.O. 1575(E) | 47 | Amoxicillin (A) + Clavulanic acid (B), Powder for Injection 500mg (A) + 100mg (B): 103.78 | no. 196: AMOXYCILLIN + CLAVULANIC ACID, INJECTION 500/100 MG: 103.78 |
| S.O. 1575(E) | 52 | Amphotericin B, Conventional Injection 50mg/vial: 232.86 | no. 197: AMPHOTERICIN B - CONVENTIONAL, INJECTION 50 MG: 232.86 |
| S.O. 1575(E) | 53 | Amphotericin B Lipid, Injection 50mg/ vial: 1933.08 | no. 198: AMPHOTERICIN B - LIPID, INJECTION 50 MG: 1933.08 |
| S.O. 1575(E) | 54 | Amphotericin B Liposomal, Injection 50mg/ vial: 6807.87 | no. 199: AMPHOTERICIN B - LIPOSOMAL, INJECTION 50 MG: 6807.87 |
| S.O. 1575(E) | 57 | Anti-rabies immunoglobulin, Injection 150 IU/ml: 3182.21 | no. 203: ANTI RABIES SERA - IMMUNOGLOBULINS, INJECTION 150 IU: 3182.21 |
| S.O. 1575(E) | 61 | Anti- tetanus immunoglobulin, As licensed (1000IU): 2748.64 | no. 862: TETANUS, INJECTION 1000 IU: 2748.64 |
| S.O. 1575(E) | 62 | Arsenic Trioxide, Injection 1mg/ml: 31.27 | no. 205: ARSENIC TRIOXIDE, INJECTION 1 MG: 31.27 |
| S.O. 1575(E) | 65 | Artemether (A) +Lumefantrine(B), Tablet 20 mg (A) + 120 mg (B): 12.95 | no. 208: ARTEMETHER + LUMEFANTRINE, TABLET 20/120 MG: 12.95 |
| S.O. 1575(E) | 71 | Atazanavir (A) +Ritonavir(B), Tablet 300mg(A) + Tablet 100mg(B): 102.23 | no. 216: ATAZANAVIR (A)+RITONAVIR (B), TABLET 300 MG(A) + 100 MG(B): 102.23 |
| S.O. 1575(E) | 76 | Atracurium, Injection 10 mg/ml: 17.39 | no. 221: ATRACURIUM, INJECTION 10 MG: 17.39 |
| S.O. 1575(E) | 82 | Azithromycin, Powder for Injection 500mg: 209.63 | no. 229: AZITHROMYCIN, INJECTION 500 MG: 209.63 |
| S.O. 1575(E) | 93 | Bendamustine hydrochloride, Injection 100 mg/vial: 5065.58 | no. 238: BENDAMUSTINE, INJECTION 100 MG: 5065.58 |
| S.O. 1575(E) | 99 | Betamethasone, Injection 4mg/mL: 4.85 | no. 244: BETAMETHASONE, INJECTION 4 MG: 4.85 |
| S.O. 1575(E) | 107 | Bleomycin, Powder for Injection 15units: 693.68 | no. 252: BLEOMYCIN, INJECTION 15 IU: 693.68 |
| S.O. 1575(E) | 111 | Budesonide, Inhalation (MDI) 100 mcg/dose: 1.44 | no. 258: BUDESONIDE, INHALER 100 MCG: 1.44 |
| S.O. 1575(E) | 112 | Budesonide, Inhalation (MDI) 200 mcg/dose: 2.08 | no. 257: BUDESONIDE, INHALER 200 MCG: 2.08 |
| S.O. 1575(E) | 113 | Budesonide, Inhalation (DPI) 200 mcg/dose: 3.41 | no. 256: BUDESONIDE, INHALER 200 MCG: 3.41 |
| S.O. 1575(E) | 114 | Budesonide, Nasal Spray 100 mcg/dose: 0.83 | no. 259: BUDESONIDE NASAL SPRAY, NASAL SPRAY 100 MCG: 0.83 |
| S.O. 1575(E) | 115 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 400 mcg (A) + 6 mcg (B): 7.12 | no. 463: FORMOTERAL + BUDESONIDE, INHALER 6/400 MCG: 7.12 |
| S.O. 1575(E) | 116 | Budesonide (A)+ Formoterol (B), Inhalation (MDI) 100 mcg (A) + 6 mcg (B): 2.17 | no. 466: FORMOTERAL + BUDESONIDE, INHALER 6/100 MCG: 2.17 |
| S.O. 1575(E) | 117 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 100 mcg (A) + 6 mcg (B): 4.43 | no. 461: FORMOTERAL + BUDESONIDE, CAPSULE 6/100 MCG: 4.43 |
| S.O. 1575(E) | 118 | Budesonide (A)+ Formoterol (B), Inhalation (DPI) 200 mcg (A) + 6 mcg (B): 5.86 | no. 465: FORMOTERAL + BUDESONIDE, INHALER 6/200 MCG: 5.86 |
| S.O. 1575(E) | 119 | Budesonide (A) + Formoterol (B), Inhalation (MDI) 200mcg (A) + 6mcg (B): 3.03 | no. 464: FORMOTERAL + BUDESONIDE, INHALER 6/200 MCG: 3.03 |
| S.O. 1575(E) | 120 | Budesonide (A) + Formoterol (B), Inhalation (MDI) 400mcg (A) + 6mcg (B): 3.45 | no. 462: FORMOTERAL + BUDESONIDE, INHALER 6/400 MCG: 3.45 |
| S.O. 1575(E) | 124 | Buprenorphine, Tablet (Sub-lingual) 0.4mg: 9.65 | no. 263: BUPRENORPHINE, TABLET 0.4 MG: 9.65 |
| S.O. 1575(E) | 125 | Buprenorphine (A) +Naloxone (B), Tablet (Sub-lingual) 2mg(A)+0.5mg(B): 37.86 | no. 265: BUPRENORPHINE + NALOXONE, TABLET 2/0.5 MG: 37.86 |
| S.O. 1575(E) | 126 | Buprenorphine (A) +Naloxone (B), Tablet (Sub-lingual) 0.4mg(A)+0.1mg(B): 12.11 | no. 264: BUPRENORPHINE + NALOXONE, TABLET 0.4/0.1 MG: 12.11 |
| S.O. 1575(E) | 129 | Calamine, Lotion (As per IP): 0.98 | no. 268: CALAMINE, LOTION --: 0.98 |
| S.O. 1575(E) | 143 | Carboxymethyl cellulose, Drops 1%: 16.98 | no. 281: CARBOXY METHYL CELLULOSE, EYE DROPS 1 %: 16.98 |
| S.O. 1575(E) | 170 | Cholecalciferol, Oral liquid 400 IU/mL: 2.68 | no. 900: VITAMIN D3 (CHOLECALCIFEROL), SYRUP 400 IU: 2.68 |
| S.O. 1575(E) | 174 | Cholecalciferol, Solid oral dosage form 60000 IU Sachet/Granules/Powder: 34.79 | no. 897: VITAMIN D3 (CHOLECALCIFEROL), GRANULES 60000 IU: 34.79 |
| S.O. 1575(E) | 175 | Cholecalciferol, Solid oral dosage form 1000 IU Sachet/Granules/Powder: 23.69 | no. 902: VITAMIN D3 (CHOLECALCIFEROL), GRANULES 1000 IU: 23.69 |
| S.O. 1575(E) | 189 | Clindamycin, Injection 150mg/mL: 62.05 | no. 319: CLINDAMYCIN, INJECTION 150 MG: 62.05 |
| S.O. 1575(E) | 203 | Clonazepam, Tablet 1mg: 4.88 | no. 333: CLONAZEPAM, TABLET 1 MG: 4.88 |
| S.O. 1575(E) | 208 | Clotrimazole, Drops 1%: 3.45 | no. 340: CLOTRIMAZOLE, EAR DROPS 1 %: 3.45 |
| S.O. 1575(E) | 227 | Cytosine arabinoside, Injection 1000mg/vial: 1157.47 | no. 359: Cytosine arabinoside, INJECTION 1000 MG: 1157.47 |
| S.O. 1575(E) | 228 | Cytosine arabinoside, Injection 100mg/vial: 142.94 | no. 360: Cytosine arabinoside, INJECTION 100 MG: 142.94 |
| S.O. 1575(E) | 229 | Cytosine arabinoside, Injection 500mg/vial: 549.20 | no. 358: Cytosine arabinoside, INJECTION 500 MG: 549.20 |
| S.O. 1575(E) | 237 | Darunavir (A) +Ritonavir (B), Tablet 600mg (A) + 100mg (B): 149.98 | no. 368: DARUNAVIR + RITONAVIR, TABLET 600/100 MG: 149.98 |
| S.O. 1575(E) | 265 | Disposable Pen containing Insulin Glargine, Injection 100 IU/ml: 250.00 | no. 481: GLARGINE, DISPOSABLE PEN 100 IU: 250.00 |
| S.O. 1575(E) | 271 | Domperidone, Oral Liquid 1mg/mL: 1.27 | no. 402: DOMPERIDONE, ORAL LIQUID 1 MG/ML: 1.27 |
| S.O. 1575(E) | 278 | Doxycycline, Powder for Injection 100 mg: 514.71 | no. 407: DOXYCYCLINE, INJECTION 100 MG: 514.70 |
| S.O. 1575(E) | 280 | DPT+ Hib+ Hep B Vaccine, As licensed: 77.47 | no. 410: DPT + Hib + Hep B, VACCINE --: 77.47 |
| S.O. 1575(E) | 288 | Entecavir, Tablet 1mg: 133.37 | no. 419: ENTECAVIR, TABLET 1 MG: 133.36 |
| S.O. 1575(E) | 300 | Ethinylestradiol (A)+ Levonorgestrel (B), Tablet 0.03mg(A) + Tablet 0.15mg(B): 3.25 | no. 431: ETHINYLESTRADIOL (A)+LEVONORGESTREL (B), TABLET 0.03 MG(A) + 0.15 MG(B): 3.25 |
| S.O. 1575(E) | 327 | Fluphenazine, Injection 25mg/mL: 56.59 | no. 458: FLUPHENAZINE, INJECTION 25 MG: 56.59 |
| S.O. 1575(E) | 339 | Gentamicin, Injection 10mg/mL: 2.47 | no. 478: GENTAMICIN, INJECTION 10 MG: 2.47 |
| S.O. 1575(E) | 345 | Glimepiride, Tablet 1mg: 3.78 | no. 483: GLIMEPIRIDE, TABLET 1 MG: 3.78 |
| S.O. 1575(E) | 346 | Glucose, Injection 25%: 0.20 | no. 485: GLUCOSE, INFUSION 25 %: 0.20 |
| S.O. 1575(E) | 360 | Heparin, Injection 1000IU/mL: 21.72 | no. 696: OTHER HEPARINS, SOLUTION 1000 IU: 21.72 |
| S.O. 1575(E) | 361 | Heparin, Injection 5000IU/mL: 61.40 | no. 882: UNFRACTIONATED HEPARINS - SYSTEMIC, INJECTION 5000 IU: 61.40 |
| S.O. 1575(E) | 362 | Hepatitis B immunoglobulin, As Licensed: 5630.73 | no. 500: HEPATITIS IMMUNOGLOBULIN, INJECTION --: 5630.73 |
| S.O. 1575(E) | 363 | Hepatitis B vaccine, As Licensed: 80.71 | no. 499: HEPATITIS B, VACCINE --: 80.71 |
| S.O. 1575(E) | 364 | Homatropine, Drops 2%: 6.55 | no. 501: HOMATROPINE EYE DROPS / OINTMENT, EYE DROPS 2 %: 6.55 |
| S.O. 1575(E) | 365 | Hormone Releasing IUD, Contains 52 mg of Levonorgestrel: 4202.06 | no. 502: HORMONE RELEASING IUD, DEVICE CONTAINS 52 MGOF LEVONORGESTREL: 4202.05 |
| S.O. 1575(E) | 366 | Human chorionic gonadotropin, Injection 5000 IU: 427.50 | no. 504: HUMAN CHORIONIC GONADOTROPIN, INJECTION 5000 IU/ML: 427.50 |
| S.O. 1575(E) | 369 | Human normal immunoglobulin, Solution for infusion (16.5%): 481.68 | no. 508: Human Normal Immunoglobulin, INFUSION 16.5 %: 481.68 |
| S.O. 1575(E) | 370 | Human normal immunoglobulin, Solution for infusion (10%): 207.87 | no. 507: Human Normal Immunoglobulin, INFUSION 10 %: 207.87 |
| S.O. 1575(E) | 371 | Human normal immunoglobulin, Solution for infusion (5%): 149.57 | no. 506: Human Normal Immunoglobulin, INFUSION 5 %: 149.57 |
| S.O. 1575(E) | 376 | Hydrocortisone, Powder for Injection 200mg: 67.17 | no. 516: HYDROCORTISONE, INJECTION 200 MG: 67.17 |
| S.O. 1575(E) | 383 | Hyoscine butylbromide, Injection 20 mg/ml: 11.51 | no. 521: HYOSCINE, INJECTION 20 MG: 11.51 |
| S.O. 1575(E) | 388 | Ifosfamide, Powder for Injection 2000mg: 658.60 | no. 527: IFOSFAMIDE, INJECTION 2000 MG: 658.59 |
| S.O. 1575(E) | 389 | Ifosfamide, Powder for Injection 1000mg: 326.62 | no. 526: IFOSFAMIDE, INJECTION 1000 MG: 326.61 |
| S.O. 1575(E) | 394 | Insulin Glargine, Injection 100 IU/ml: 208.34 | no. 482: GLARGINE, INJECTION 100 IU: 208.34 |
| S.O. 1575(E) | 396 | Iohexol, Injection 300mg iodine/mL: 19.87 | no. 533: IOHEXOL, INJECTION 300 MG: 19.87 |
| S.O. 1575(E) | 397 | Iohexol, Injection 350mg iodine/mL: 14.58 | no. 534: IOHEXOL, INFUSION 350 MG: 14.58 |
| S.O. 1575(E) | 398 | Ipratropium, Respirator solution for use in nebulizer 250mcg/mL: 2.98 | no. 535: IPRATROPIUM, SOLUTION 250 MCG: 2.98 |
| S.O. 1575(E) | 406 | Ispaghula, Granules/Husk/Powder: 0.97 | no. 543: ISPAGHULA, POWDER --: 0.97 |
| S.O. 1575(E) | 407 | Itraconazole, Oral liquid 10mg/mL: 5.06 | no. 545: ITRACONAZOLE, ORAL SOLUTION 10 MG: 5.06 |
| S.O. 1575(E) | 410 | IUD containing Copper, As licensed: 287.77 | no. 547: IUDS CONTAINING COPPER, DEVICE --: 287.76 |
| S.O. 1575(E) | 413 | Japanese encephalitis vaccine, As licensed (4mcg to 6 mcg): 693.43 | no. 550: Japanese Encephalitis, VACCINE 4 MCG to 6 MCG: 693.42 |
| S.O. 1575(E) | 414 | Japanese encephalitis vaccine, As licensed (upto 3 mcg): 531.12 | no. 551: Japanese Encephalitis, VACCINE Upto 3 MCG: 531.11 |
| S.O. 1575(E) | 415 | Ketamine, Injection 50mg/mL: 12.41 | no. 552: KETAMINE, INJECTION 50 MG: 12.41 |
| S.O. 1575(E) | 416 | Labetalol, Injection 5mg/mL: 51.18 | no. 554: LABETALOL, INJECTION 5 MG: 51.18 |
| S.O. 1575(E) | 423 | Latanoprost, Drops 0.005%: 238.17 | no. 561: LATANOPROST, EAR DROPS 0.005 %: 238.17 |
| S.O. 1575(E) | 426 | Letrozole, Tablet 2.5mg: 30.02 | no. 564: LETROZOLE, TABLET 2.50 MG: 30.02 |
| S.O. 1575(E) | 427 | Leuprolide acetate, Powder for injection 22.5 mg: 17491.66 | no. 566: LEUPRORELIN, INJECTION 22.5 MG: 17491.66 |
| S.O. 1575(E) | 428 | Leuprolide acetate, Powder for injection 11.25mg: 9517.65 | no. 565: LEUPRORELIN, INJECTION 11.25 MG: 9517.65 |
| S.O. 1575(E) | 429 | Leuprolide acetate, Powder for injection 3.75 mg: 3187.41 | no. 567: LEUPRORELIN, INJECTION 3.75 MG: 3187.41 |
| S.O. 1575(E) | 434 | Levetiracetam, Oral liquid 100 mg/mL (p): 4.07 | no. 568: LEVETIRACETAM, SYRUP 100 MG: 4.07 |
| S.O. 1575(E) | 436 | Levodopa (A) + Carbidopa (B), Modified Release–Tablet 200mg (A) + 50mg (B): 4.84 | no. 578: LEVODOPA + CARBIDOPA, MODIFIED RELEASE TABLET 200/50 MG: 4.84 |
| S.O. 1575(E) | 439 | Levodopa (A) +Carbidopa(B), Tablet 250mg(A) +25mg(B): 4.53 | no. 576: LEVODOPA + CARBIDOPA, TABLET 250/25 MG: 4.53 |
| S.O. 1575(E) | 440 | Levodopa (A) +Carbidopa(B), Modified Release–Tablet 100 mg (A) + 25 mg (B): 2.86 | no. 577: LEVODOPA + CARBIDOPA, MODIFIED RELEASE TABLET 100/25 MG: 2.86 |
| S.O. 1575(E) | 456 | Lignocaine, Injection 5% with 7.5% glucose: 3.58 | no. 594: LIDOCAINE, INJECTION 5 % with 7.5 %: 3.58 |
| S.O. 1575(E) | 465 | Lopinavir (A) + Ritonavir(B), Tablet 200 mg (A) + 50mg (B): 49.12 | no. 798: RITONAVIR + LOPINAVIR, TABLET 50/200 MG: 49.12 |
| S.O. 1575(E) | 470 | Mannitol, Injection 20 %: 0.36 | no. 607: MANNITOL, INFUSION 20 %: 0.36 |
| S.O. 1575(E) | 471 | Mannitol, Injection 10 %: 0.19 | no. 608: MANNITOL, INFUSION 10 %: 0.19 |
| S.O. 1575(E) | 477 | Medroxyprogesterone acetate, Injection 150mg/mL: 296.72 | no. 613: MEDROXYPROGESTERONE INJECTABLE, INJECTION 150 MG: 296.71 |
| S.O. 1575(E) | 481 | Meglumine diatrizoate, Injection 60%w/v: 9.69 | no. 617: MEGLUMINE DIATRIZOATE, INJECTION 60 %: 9.69 |
| S.O. 1575(E) | 482 | Meglumine diatrizoate, Injection 76%w/v: 10.45 | no. 618: MEGLUMINE DIATRIZOATE, INJECTION 76 %: 10.45 |
| S.O. 1575(E) | 485 | Meropenem, Powder for Injection 500 mg (as trihydrate): 740.38 | no. 621: MEROPENEM, INJECTION 500 MG: 740.37 |
| S.O. 1575(E) | 486 | Meropenem, Powder for Injection 1000mg (as trihydrate): 975.62 | no. 622: MEROPENEM, INJECTION 1000 MG: 975.62 |
| S.O. 1575(E) | 487 | Mesna, Injection 100mg/mL: 15.88 | no. 625: MESNA, INJECTION 100 MG: 15.88 |
| S.O. 1575(E) | 503 | Metoprolol, Modified Release Tablet 100 mg: 15.35 | no. 644: METOPROLOL, TABLET ER 100 MG: 15.35 |
| S.O. 1575(E) | 507 | Metoprolol, Injection 1mg/ML: 3.48 | no. 640: METOPROLOL, INJECTION 1 MG: 3.48 |
| S.O. 1575(E) | 512 | Midazolam, Nasal Spray 1.25mg/ actuation: 222.02 | no. 653: MIDAZOLAM, NASAL SPRAY 1.25 MG: 222.02 |
| S.O. 1575(E) | 513 | Midazolam, Nasal Spray 0.5 mg/actuation: 81.85 | no. 652: MIDAZOLAM, NASAL SPRAY 0.5 MG: 81.85 |
| S.O. 1575(E) | 514 | Midazolam, Injection 1mg/mL: 6.06 | no. 650: MIDAZOLAM, INJECTION 1 MG: 6.06 |
| S.O. 1575(E) | 515 | Midazolam, Injection 5mg/mL: 11.14 | no. 651: MIDAZOLAM, INJECTION 5 MG: 11.14 |
| S.O. 1575(E) | 519 | Montelukast, Tablet 5 mg (including chewable Tablets): 12.30 | no. 658: MONTELUKAST, TABLET 5 MG: 12.30 |
| S.O. 1575(E) | 522 | Morphine, Injection 10mg/mL: 20.07 | no. 660: MORPHINE, INJECTION 10 MG: 20.07 |
| S.O. 1575(E) | 523 | Morphine, Injection 15mg/mL: 15.29 | no. 661: MORPHINE, INJECTION 15 MG: 15.29 |
| S.O. 1575(E) | 528 | N-acetylcysteine, Injection 200 mg/mL: 24.21 | no. 155: ACETYLCYSTEINE, INJECTION 200 MG: 24.21 |
| S.O. 1575(E) | 530 | Natamycin, Drops 5%: 23.94 | no. 667: NATAMYCIN, EYE DROPS 5 %: 23.94 |
| S.O. 1575(E) | 531 | Neostigmine, Injection 0.5mg/mL: 5.13 | no. 669: NEOSTIGMINE, INJECTION 0.5 MG: 5.13 |
| S.O. 1575(E) | 534 | Nicotine (for nicotine replacement therapy), Lozenge 2mg: 8.11 | no. 674: NICOTINE, LOZENGES 2 MG: 8.11 |
| S.O. 1575(E) | 537 | Nicotine (for nicotine replacement therapy), Lozenge 4mg: 9.98 | no. 672: NICOTINE, LOZENGES 4 MG: 9.98 |
| S.O. 1575(E) | 538 | Nicotine (for nicotine replacement therapy), Oral Dosage forms 2mg Pastille: 7.29 | no. 675: NICOTINE, PASTILLES 2 MG: 7.29 |
| S.O. 1575(E) | 539 | Nicotine (for nicotine replacement therapy), Oral Dosage forms 4mg Pastille: 8.02 | no. 673: NICOTINE, PASTILLES 4 MG: 8.02 |
| S.O. 1575(E) | 545 | Nitrous oxide, As licensed for medical purpose: 292.85 | no. 682: NITROUS OXIDE, INHALER --: 292.84 |
| S.O. 1575(E) | 546 | Noradrenaline, Injection 2mg/mL: 20.65 | no. 683: NOREPINEPHRINE, INJECTION 2 MG: 20.65 |
| S.O. 1575(E) | 556 | Ondansetron, Injection 2mg/mL: 6.10 | no. 693: ONDANSETRON, INJECTION 2 MG: 6.10 |
| S.O. 1575(E) | 558 | Oral Rehydration Salts, As Licensed: 1.02 | no. 172: ALL ORAL ELECTROLYTES - ORS, POWDER --: 1.02 |
| S.O. 1575(E) | 559 | Oral Rehydration Salts, As licensed: 0.15 | no. 173: ALL ORAL ELECTROLYTES - ORS, SYRUP --: 0.15 |
| S.O. 1575(E) | 561 | Oxaliplatin, Injection 100mg(as licensed): 5099.25 | no. 698: OXALIPLATIN, INJECTION 100 MG: 5099.25 |
| S.O. 1575(E) | 563 | Oxygen – Liquid Medical Oxygen, As licensed for medical purpose: 17.43 | no. 700: OXYGEN, LIQUID MEDICAL OXYGEN --: 17.43 |
| S.O. 1575(E) | 564 | Oxygen (in cylinder), As licensed for medical purpose: 29.52 | no. 699: OXYGEN, IN CYLINDER --: 29.52 |
| S.O. 1575(E) | 565 | Oxytocin, Injection 5 IU/mL: 18.27 | no. 701: OXYTOCIN, INJECTION 5 IU: 18.27 |
| S.O. 1575(E) | 566 | Oxytocin, Injection 10IU/mL: 40.82 | no. 702: OXYTOCIN, INJECTION 10 IU: 40.82 |
| S.O. 1575(E) | 578 | Peritoneal dialysis solution, As licensed: 0.22 | no. 716: PERITONEAL DIALYSIS SOLUTIONS, INFUSION --: 0.22 |
| S.O. 1575(E) | 588 | Phenobarbitone, Injection 200mg/mL: 22.68 | no. 724: PHENOBARBITONE, INJECTION 200 MG: 22.68 |
| S.O. 1575(E) | 591 | Phenytoin, Injection 50mg/mL: 6.09 | no. 729: PHENYTOIN, INJECTION 50 MG: 6.09 |
| S.O. 1575(E) | 592 | Phenytoin, Modified Release Tablet 300mg: 6.72 | no. 731: PHENYTOIN, TABLET ER 300 MG: 6.72 |
| S.O. 1575(E) | 599 | Phytomenadione (Vitamin K1), Injection 10mg/mL: 54.36 | no. 737: PHYTOMENADIONE, INJECTION 10 MG: 54.36 |
| S.O. 1575(E) | 601 | Pilocarpine, Drops 2 %: 16.64 | no. 739: PILOCARPINE, EYE DROPS 2 %: 16.64 |
| S.O. 1575(E) | 602 | Piperacillin (A) +Tazobactam(B), Powder for Injection 1000mg(A)+125mg(B): 102.05 | no. 741: PIPERACILLIN + TAZOBACTAM, INJECTION 1000/125 MG: 102.05 |
| S.O. 1575(E) | 603 | Piperacillin (A) +Tazobactam(B), Powder for Injection 2000mg(A)+250mg(B): 196.15 | no. 740: PIPERACILLIN + TAZOBACTAM, INJECTION 2000/250 MG: 196.15 |
| S.O. 1575(E) | 604 | Piperacillin (A) +Tazobactam(B), Powder for Injection 4000mg(A)+500mg(B): 409.00 | no. 742: PIPERACILLIN + TAZOBACTAM, INJECTION 4000/500 MG: 409.00 |
| S.O. 1575(E) | 606 | Potassium chloride, Injection 150mg/mL: 2.46 | no. 743: POTASSIUM CHLORIDE, INJECTION 150 MG: 2.46 |
| S.O. 1575(E) | 607 | Povidone iodine, Solution 5%: 0.45 | no. 749: POVIDONE IODINE, LIQUID 5 %: 0.45 |
| S.O. 1575(E) | 612 | Pralidoxime chloride (2- PAM), Injection 25mg/mL: 4.67 | no. 750: PRALIDOXIME, INJECTION 25 MG: 4.67 |
| S.O. 1575(E) | 620 | Premix Insulin 30:70 Injection (Regular:NPH), Injection 40 IU /ml: 17.40 | no. 509: HUMAN PREMIX INSULIN, INJECTION 40 IU: 17.40 |
| S.O. 1575(E) | 625 | Propofol, Injection 10mg/mL: 6.65 | no. 762: PROPOFOL, INJECTION 10 MG: 6.65 |
| S.O. 1575(E) | 632 | Protamine Sulphate, Injection 10mg/mL: 10.01 | no. 769: PROTAMINE, INJECTION 10 MG: 10.01 |
| S.O. 1575(E) | 640 | Quinine, Injection 300 mg/mL: 9.73 | no. 776: QUININE, INJECTION 300 MG: 9.73 |
| S.O. 1575(E) | 641 | Rabies vaccine, As licensed: 387.80 | no. 204: ANTI RABIES VACCINE - ARV, VACCINE --: 387.80 |
| S.O. 1575(E) | 658 | Risperidone, Oral liquid 1mg/mL: 2.26 | no. 796: RISPERIDONE, ORAL SOLUTION 1 MG: 2.26 |
| S.O. 1575(E) | 659 | Risperidone, Injection (Long acting) 25mg: 1976.65 | no. 792: RISPERIDONE, INJECTION 25 MG: 1976.64 |
| S.O. 1575(E) | 660 | Risperidone, Injection (Long acting) 37.5 mg: 2713.03 | no. 795: RISPERIDONE, INJECTION 37.5 MG: 2713.02 |
| S.O. 1575(E) | 662 | Rituximab, Injection 10mg/mL: 780.10 | no. 799: RITUXIMAB, INJECTION 10 MG: 780.10 |
| S.O. 1575(E) | 663 | Rota virus vaccine, As licensed: 875.10 | no. 800: ROTAVIRUS, VACCINE --: 875.09 |
| S.O. 1575(E) | 666 | Salbutamol, Respirator Solution (Solution for Nebulizer 5mg/mL): 1.05 | no. 806: SALBUTAMOL, SOLUTION 5 MG: 1.05 |
| S.O. 1575(E) | 668 | Salbutamol, Inhalation (MDI/DPI) 100mcg/dose: 0.50 | no. 805: SALBUTAMOL, INHALER 100 MCG: 0.50 |
| S.O. 1575(E) | 671 | Sevoflurane, Liquid for inhalation: 31.92 | no. 809: SEVOFLURANE, INHALER --: 31.92 |
| S.O. 1575(E) | 672 | Snake venom antiserum, Lyophilized polyvalent - As Licensed: 681.24 | no. 810: Snake venom antiserum- Lyophilized polyvalent, INJECTION --: 681.23 |
| S.O. 1575(E) | 673 | Snake Venom Antiserum, Soluble/ Liquid Polyvalent - As Licensed: 438.96 | no. 811: Snake Venom Antiserum-Soluble/ Liquid Polyvalent, INJECTION --: 438.96 |
| S.O. 1575(E) | 674 | Sodium bicarbonate, Injection (as per IP) 8.4%: 1.38 | no. 813: SODIUM BICARBONATE, INJECTION 8.4 %: 1.38 |
| S.O. 1575(E) | 675 | Sodium bicarbonate, Injection (as per IP) 7.5%: 1.04 | no. 812: SODIUM BICARBONATE, INJECTION 7.5 %: 1.04 |
| S.O. 1575(E) | 676 | Sodium nitroprusside, Injection 10mg/mL: 29.18 | no. 814: SODIUM NITROPRUSSIDE, INJECTION 10 MG: 29.18 |
| S.O. 1575(E) | 683 | Sodium Valproate, Injection 100mg/mL: 6.91 | no. 819: SODIUM VALPROATE, INJECTION 100 MG: 6.91 |
| S.O. 1575(E) | 695 | Surfactant, Suspension for intratracheal instillation (As licensed): 80.89 | no. 833: SURFACTANT, SUSPENSION --: 80.89 |
| S.O. 1575(E) | 697 | Tacrolimus, Capsule 1mg: 41.60 | no. 834: TACROLIMUS, CAPSULE 1 MG: 41.60 |
| S.O. 1575(E) | 699 | Tacrolimus, Tablet 1mg: 40.94 | no. 837: TACROLIMUS, TABLET 1 MG: 40.94 |
| S.O. 1575(E) | 712 | Tenecteplase, Injection 40mg/vial: 51599.62 | no. 851: TENECTEPLASE, INJECTION 40 MG: 51599.61 |
| S.O. 1575(E) | 713 | Tenecteplase, Injection 30mg/vial: 37796.29 | no. 850: TENECTEPLASE, INJECTION 30 MG: 37796.29 |
| S.O. 1575(E) | 719 | Tenofovir Disproxil Fumarate + Lamivudine + Dolutegravir, Tablet 300mg + 300mg + 50 mg: 117.75 | no. 400: DOLUTEGRAVIR + LAMIVUDINE + TENOFOVIR, TABLET 50/300/300 MG: 117.74 |
| S.O. 1575(E) | 722 | Tetanus toxoid, As licensed (0.5ml): 12.77 | no. 861: TETANUS, INJECTION 0.5 ML: 12.77 |
| S.O. 1575(E) | 726 | Thiamine, Injection 100 mg/mL: 27.34 | no. 895: VITAMIN B1 PLAIN (WITH ADDITIVES), INJECTION 100 MG: 27.34 |
| S.O. 1575(E) | 730 | Tiotropium, Inhalation (MDI) 9 mcg/dose: 2.85 | no. 869: TIOTROPIUM, INHALER 9 MCG: 2.85 |
| S.O. 1575(E) | 731 | Tiotropium, Inhalation (DPI) 18mcg/dose: 10.97 | no. 870: TIOTROPIUM, INHALER 18 MCG: 10.97 |
| S.O. 1575(E) | 741 | Tropicamide, Eye drop 1 %: 9.65 | no. 881: TROPICAMIDE EYE DROPS / OINTMENT, DROPS 1 %: 9.65 |
| S.O. 1575(E) | 743 | Vancomycin, Powder for Injection 500 mg: 325.27 | no. 886: VANCOMYCIN, INJECTION 500 MG: 325.26 |
| S.O. 1575(E) | 744 | Vancomycin, Powder for Injection 1000mg: 481.56 | no. 884: VANCOMYCIN, INJECTION 1000 MG: 481.55 |
| S.O. 1575(E) | 745 | Vancomycin, Powder for Injection 250 mg: 257.28 | no. 887: VANCOMYCIN, INJECTION 250 MG: 257.28 |
| S.O. 1575(E) | 751 | Vincristine, Injection 1mg/mL: 58.90 | no. 892: VINCRISTINE, INJECTION 1 MG: 58.90 |
| S.O. 1575(E) | 752 | Vitamin A, Tablet 50000IU (including Chewable Tablet): 0.74 | no. 894: VITAMIN A, TABLET 50000 IU: 0.74 |
| S.O. 1575(E) | 753 | Vitamin A, Injection 50000IU/mL: 2.31 | no. 893: VITAMIN A, INJECTION 50000 IU: 2.31 |
| S.O. 1575(E) | 763 | Zidovudine (A) +Lamivudine(B), Tablet 300mg(A)+150mg(B): 21.60 | no. 558: LAMIVUDINE + ZIDOVUDINE, TABLET 150/300 MG: 21.60 |
| S.O. 1575(E) | 141 | Carboplatin, Injection 10mg/mL: 60.49 | no. 280: CARBOPLATIN, INJECTION 10 MG: 60.49 |
| S.O. 1575(E) | 182 | Cisplatin, Injection 1mg/mL: 7.26 | no. 314: CISPLATIN, INJECTION 1 MG: 7.26 |
| S.O. 1575(E) | 59 | Anti- tetanus immunoglobulin, As licensed (250IU): 1274.68 | no. 859: TETANUS, INJECTION 250 IU: 1274.68 |
| S.O. 1575(E) | 60 | Anti- tetanus immunoglobulin, As licensed (500IU): 1920.79 | no. 860: TETANUS, INJECTION 500 IU: 1920.79 |
| S.O. 1575(E) | 472 | Measles Rubella vaccine, As licensed: 72.90 | no. 801: RUBELLA (GERMAN MEASLES), INJECTION --: 72.90 |
| S.O. 1575(E) | 58 | Anti-rabies immunoglobulin, Injection 300 IU/ml: 112.19 | no. 202: ANTI RABIES SERA - IMMUNOGLOBULINS, INJECTION 300 IU: 112.19 |
| S.O. 1581(E) | 1 | Abacavir (A) + Lamivudine (B), Tablet 60 mg(A) + 30 mg(B): 25.61 | no. 7: Abacavir (A)+Lamivudine (B), Tablet 60 (A) + 30 mg (B): 25.61 |
| S.O. 1581(E) | 14 | Benzoyl Peroxide, Cream 2.5%: 2.97 | no. 21: Benzoyl Peroxide, Cream 2.50%: 2.97 |
| S.O. 1581(E) | 16 | Betamethasone, Lotion 0.1%: 1.05 | no. 23: Betamethasone, Lotion 0.10%: 1.05 |
| S.O. 1581(E) | 17 | Budesonide, Nasal Spray 50 mcg/dose: 1.30 | no. 24: Budesonide, Nasal Spray 50 MCG: 1.30 |
| S.O. 1581(E) | 18 | Budesonide, Inhalation (DPI) 100 mcg/dose: 2.55 | no. 25: Budesonide, Inhalation 100 MCG: 2.55 |
| S.O. 1581(E) | 20 | Calcium gluconate, Injection 100 mg/ml: 0.69 | no. 27: Calcium gluconate, Injection 100 mg: 0.69 |
| S.O. 1581(E) | 26 | Chlorhexidine, Solution 5% (Concentrate for dilution): 0.19 | no. 33: Chlorhexidine, Solution (concentrate for dilution) 5%: 0.19 |
| S.O. 1581(E) | 28 | Cloxacillin, Powder for Injection 250mg: 5.67 | no. 35: Cloxacillin, Powder 250 mg: 5.67 |
| S.O. 1581(E) | 40 | Diphtheria antitoxin, 10000 IU: 1670.88 | no. 47: Diphtheria antitoxin, Injection 10000 IU: 1670.88 |
| S.O. 1581(E) | 41 | DPT vaccine, : 18.07 | no. 48: DPT vaccine, VACCINE: 18.07 |
| S.O. 1581(E) | 44 | Gadobenate, Injection 529 mg/ml: 138.95 | no. 52: Gadobenate, Injection 529 mg: 138.95 |
| S.O. 1581(E) | 67 | Haemodialysis fluid, As license: 0.04 | no. 76: Haemodialysis fluid, As Licensed --: 0.04 |
| S.O. 1581(E) | 73 | Ipratropium, Inhalation (MDI/DPI) 20 mcg/dose: 0.78 | no. 82: Ipratropium, Inhalation 20 MCG: 0.78 |
| S.O. 1581(E) | 74 | Ketamine, Injection 10 mg/ml: 13.51 | no. 83: Ketamine, Injection 10 mg: 13.51 |
| S.O. 1581(E) | 76 | Levothyroxine, Tablet 37.50 mcg: 1.51 | no. 85: Levothyroxine, Tablet 37.5 mcg: 1.51 |
| S.O. 1581(E) | 78 | Lopinavir (A) + Ritonavir (B), Tablet 100 mg(A) + 25 mg(B): 29.98 | no. 87: Lopinavir (A)+Ritonavir (B), Tablet 100/25 mg: 29.98 |
| S.O. 1581(E) | 88 | Oral poliomyelitis vaccine, : 130.73 | no. 96: Oral poliomyelitis, Vaccine --: 130.73 |
| S.O. 1581(E) | 89 | Para-aminosalicylic acid, Granules (As licensed): 3.62 | no. 97: Para-aminosalicylic acid, Granules --: 3.62 |
| S.O. 1581(E) | 90 | Paracetamol, Injection 150 mg/ml: 3.92 | no. 99: Paracetamol, Injection 150 mg: 3.92 |
| S.O. 1581(E) | 91 | Paracetamol, Injection 150 mg/ml: 5.34 | no. 100: Paracetamol, Injection 150 mg: 5.34 |
| S.O. 1581(E) | 92 | Paracetamol, Injection 150 mg/ml: 11.10 | no. 101: Paracetamol, Injection 150 mg: 11.10 |
| S.O. 1581(E) | 93 | Paracetamol, Injection 150 mg/ml: 13.98 | no. 102: Paracetamol, Injection 150 mg: 13.98 |
| S.O. 1581(E) | 94 | Paracetamol, Injection 150 mg/ml: 16.86 | no. 103: Paracetamol, Injection 150 mg: 16.86 |
| S.O. 1581(E) | 95 | Paracetamol, Injection 150 mg/ml: 22.60 | no. 98: Paracetamol, Injection 150 mg: 22.60 |
| S.O. 1581(E) | 97 | Phenylephrine, Drop 10%: 10.31 | no. 105: PHENYLEPHRINE, DROPS 10 %: 10.31 |
| S.O. 1581(E) | 100 | Phenytoin, Injection 25 mg/ml: 3.20 | no. 107: Phenytoin, Injection 25 mg: 3.20 |
| S.O. 1581(E) | 102 | Potassium permanganate, Crystals for topical solution: 0.56 | no. 110: Potassium permanganate, Crystal for topical solution --: 0.56 |
| S.O. 1581(E) | 103 | Povidone iodine, Scrub 7.5%: 2.04 | no. 111: Povidone iodine, Scrub 7.50%: 2.04 |
| S.O. 1581(E) | 115 | Sodium Chloride, Injection 0.9%: 75.66 | no. 124: Sodium chloride, Injection 0.90%: 75.66 |
| S.O. 1581(E) | 116 | Sodium Chloride, Injection 0.9%: 59.67 | no. 129: Sodium chloride, Injection 0.90%: 59.67 |
| S.O. 1581(E) | 117 | Sodium Chloride, Injection 0.9%: 22.36 | no. 127: Sodium chloride, Injection 0.90%: 22.36 |
| S.O. 1581(E) | 118 | Sodium Chloride, Injection 0.9%: 20.15 | no. 126: Sodium chloride, Injection 0.90%: 20.15 |
| S.O. 1581(E) | 119 | Sodium Chloride, Injection 0.9%: 30.17 | no. 123: Sodium chloride, Injection 0.90%: 30.17 |
| S.O. 1581(E) | 120 | Sodium Chloride, Injection 0.9%: 27.08 | no. 125: Sodium chloride, Injection 0.90%: 27.08 |
| S.O. 1581(E) | 121 | Sodium Chloride, Injection 0.9%: 41.95 | no. 128: Sodium chloride, Injection 0.90%: 41.95 |
| S.O. 1581(E) | 122 | Sodium Chloride, Injection 0.9%: 35.71 | no. 130: Sodium chloride, Injection 0.90%: 35.71 |
| S.O. 1581(E) | 123 | Sodium nitrite, Injection 30 mg/ml: 33.12 | no. 131: Sodium nitrite, Injection 30 mg: 33.12 |
| S.O. 1581(E) | 131 | Verapamil, Injection 2.5 mg/ml: 1.50 | no. 139: Verapamil, Injection 2.5 mg: 1.50 |
| S.O. 1581(E) | 132 | Vinblastine, Injection 1mg/ml: 26.15 | no. 140: Vinblastine, Injection 1 mg: 26.15 |
| S.O. 1582(E) | 3 | Condoms, : 11.65 | no. 3: Condom, CONDOM: 11.65 |
| S.O. 1587(E) | 1 | Bare Metal Stents, : 10762.15 | no. 20: Bare Metal Stents, DEVICE --: 10762.15 |
| S.O. 1587(E) | 2 | Drug Eluting Stents (DES) including metallic DES and Bioresorbable Vascular Scaffold (BVS)/ Biodegradable Stents, : 39186.03 | no. 49: Drug Eluting Stents (DES) including metallic DES and Bioresorbable Vascular Scaffold (BVS)/ Biodegradable Stents, DEVICE --: 39186.03 |
| S.O. 1583(E) | 5 | Sodium Chloride, Injection 0.9%: 43.07 | no. 11: Sodium chloride, Injection 0.90%: 43.07 |
| S.O. 1583(E) | 6 | Sodium Chloride, Injection 0.9%: 63.59 | no. 12: Sodium chloride, Injection 0.90%: 63.59 |
| S.O. 1583(E) | 7 | Sodium Chloride, Injection 0.9%: 90.05 | no. 9: Sodium chloride, Injection 0.90%: 90.05 |
| S.O. 1583(E) | 8 | Sodium Chloride, Injection 0.9%: 100.87 | no. 10: Sodium chloride, Injection 0.90%: 100.87 |
| S.O. 1586(E) | 2 | Mannitol, Injection 20% in 100 ml pack for packages in non-glass with special features: 0.41 | no. 16: MANNITOL, INJECTION 20% in 100 ml pack: 0.41 |
| S.O. 1586(E) | 3 | Mannitol, Injection 20% in 350 ml pack for packages in non-glass with special features: 0.41 | no. 15: MANNITOL, INJECTION 20 % in 350ml pack for packages in non-glass container: 0.41 |
| S.O. 1586(E) | 4 | Dextrose (Glucose), Injection (25% w/v) in 100 ml pack for packages in non-glass with special features: 0.24 | no. 18: GLUCOSE, Injection 25% in 100 ml pack for packages in non-glass container: 0.24 |
| S.O. 1586(E) | 5 | Dextrose (Glucose), Injection (25% w/v) in 500 ml pack for packages in non-glass with special features: 0.24 | no. 14: GLUCOSE, INJECTION 25 % in 500ml pack for packages in non-glass container: 0.24 |
| S.O. 1586(E) | 6 | Ciprofloxacin, Injection 200mg/100ml in 100 ml pack for packages in non-glass with special features: 0.23 | no. 13: CIPROFLOXACIN, INJECTION 200mg/100ml in 100ml pack for packages in non-glass container: 0.23 |
