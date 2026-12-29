# ADR-073: The Maharashtra orders decide MJPJAY, and their list of treatments can be searched

- **Status:** Accepted (2026-12-29). Plan items S2 and S4.
- **Date:** 2026-12-29
- **Builds on:** ADR-068 (questions and desk visit), ADR-071 (dated reference data). Changes points 4, 7 and 9 of ADR-068.
- **Sources read:** Maharashtra orders of 28 July 2023 (pages 1 to 4 and 9) and 4 November 2025 (pages 1, 2 and both annexures), and the National Health
  Authority's FAQ on the card for people aged 70 (6 pages). Links and hashes: `docs/planning/official-sources-2026-12-29.md`, `data/official_downloads/README.md` and `sha256.txt` beside it.

## Context
MJPJAY rested on two district portals that restated one order differently. Nobody had read the order, so a family without a ration card was only told to
ask. A person could not see whether a treatment is in the scheme's list at all.

## Decision
1. **The order decides.** Every family in Maharashtra with a ration card is covered, whatever its colour (page 2, clause 1(6); page 3, groups A and B). The colour is not asked.
2. **No ration card is one step, not a dead end:** a domicile certificate or a certificate from the tahsildar, with a photo identity card (page 3).
3. **Special groups are a sixth question** (page 3, group C): people in recognised institutions, journalists, and construction workers registered with the state board.
4. **One of the two schemes.** A family is checked for PM-JAY first and is never in both (page 3, note 2; page 4, clause 3). A family that fits both is told so.
5. **PM-JAY counts only where the state takes part.** The FAQ (question 23) says West Bengal has not. An unknown state is then asked for.
6. **Aged 70 or above:** Aadhaar is the only paper for the card. Choosing PM-JAY over another government scheme cannot be undone; private insurance and ESIC do not matter (questions 5, 19 to 22).
7. **After a refusal** the page names 14555, the district committee and the state committee, each with its page.
8. **An app that does not ask gets no yes.** The older routes used the state alone for MJPJAY. A fact that was not asked now counts as not known, so they
   say "ambiguous" where they said "eligible". Both routes use the same rules.
9. **The list of treatments is searched, never answered from.** `POST /api/v1/schemesetu/treatment-search` returns the closest of 2,399 entries as printed, with number and
   page. The screen says that an entry is not an approval. Nothing typed is stored or logged.
10. **Reserved treatments are marked** from Annexure 2. The order counts 223. Number 21 there (one operation for piles and fistula) has no entry in Annexure 1, so it is left out, not guessed.

## How the list was checked
`scripts/import_mjpjay_treatments.py` accepts only the file with the recorded hash. All 2,399 serial numbers are in order, and the text of every procedure is on the page the entry
names. Page 93 was compared with its image by eye. The search is not scored: its everyday words were written by the team and no clinician or native speaker has reviewed them.

## Not settled
- Whether a family with a Maharashtra ration card that lives in another state is covered. The order does not say, so it stays one step.
- Amounts: the order prints none. A newer order was reported by the press in October 2026 and has not been found.
- The PM-JAY column of the order also names Antyodaya families. The app does not ask for this; the official list decides it.
- How old a certificate may be, time limits for a complaint, and the state call centre's number. See `schemesetu/source_gaps.py`.

## Alternatives
- **Say "covered" when an entry matches.** Rejected: one treatment stands in the list in several forms, and each needs approval first.
- **Show the older list of 1,356 packages with amounts.** Rejected for now: it is an archived copy that the 2025 order replaced.
- **Keep the state alone for apps that do not ask.** Rejected: it said yes to families the order wants a paper from.

## Consequences
- The phone app asks the same six questions as the web and shows the same answers. An older installed phone app still works, but says "needs verification" for MJPJAY.
- The treatment search is on the web only.
- A scheme check that waited offline in an older phone app is dropped without being sent, because it held an income and no screen shows its answer now.
- The retrieval evaluation set was labelled again, because the passages changed (`docs/evaluation/retrieval.md`).
- Hindi and Marathi wording is unreviewed. Nobody at a scheme desk has seen the page. Tested on invented households only.
