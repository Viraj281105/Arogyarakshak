# ADR-081: Jan Aushadhi: the app points to the official app, and holds no prices or shops

- **Status:** Accepted (2026-12-31)
- **Date:** 2026-12-31
- **Builds on:** ADR-072 (price list), ADR-071 (dated reference data)
- **Issue:** 74

## Context
Plan item M6 asked for a link to Jan Aushadhi, and for its price list and a shop finder only from an official source. Read on 31 December 2026 on janaushadhi.gov.in:
- **Copyright policy:** material may be reproduced after permission by email. The product list (2,453 products, no date) and the list of about 22,300 shops fall under it. The shop list also holds owners' names.
- **Hyperlink policy:** "Prior permission is required before hyperlinks are directed" to the site. Our notes of 29 December had taken a link to be free.
- data.gov.in was searched once and showed only counts of shops by state and year.

At the same time the app said more than it knew. For the 11 products with a brand name in our list the phone showed "Low-Cost Generic Substitute Available", without any list of what the shops have.

## Decision
1. **A card for every medicine, not for 11.** "Look for a cheaper generic" stands on the DawaCheck screen, web and phone, before and after a check, also for a medicine that is not in the list. After a single check it names the ingredient to search for.
2. **It opens places that need no permission:** the government's app Jan Aushadhi Sugam in the two app stores, the toll-free number 1800-180-8080 printed on the official site, and the government's press release. Nothing the person typed is sent along.
3. **No link to janaushadhi.gov.in** until permission is given. A test fails on one, on web and phone.
4. **The saving is quoted, dated and general:** "typically 50% to 80% cheaper than branded ones", a written reply in the Lok Sabha of 31 July 2026 (PIB release 2292338). No saving is worked out for a medicine.
5. **Nothing is called available.** `generic_substitute_available` is always false, which also takes the claim away from phones that are already installed. The field stays for them. `generic_substitute_store_info` says where to ask.

## Alternatives
- **Copy the lists now and ask later.** Against their terms, and the price list has no date.
- **Link to their site anyway.** Common on the web, but the policy is explicit and the app store serves people as well.
- **Work out a saving from their price.** Needs the list, and a match of strength and form that a pharmacist should confirm.

## Consequences
- The request for permission is drafted in `docs/operations/jan-aushadhi-permission.md`. Only the owner can send it.
- With permission: a dated copy of the prices next to our ceilings; shops by PIN code without the owners' names.
- The official app has 3.2 stars, and reviewers report wrong stock. The card therefore says to call the shop first.
- The new Hindi and Marathi sentences are unreviewed.
