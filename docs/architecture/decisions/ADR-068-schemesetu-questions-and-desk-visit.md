# ADR-068: SchemeSetu asks the deciding facts and ends in a visit to the desk

- **Status:** Accepted (2026-12-28). Plan items S3 and S7. Points 4, 7 and 9 were changed by ADR-073, after the order itself was read. ADR-082 adds the Antyodaya card.
- **Date:** 2026-12-28
- **Builds on:** ADR-060 (ask one missing fact at a time), ADR-022 (shared code), the citations in `schemesetu/thresholds.py`

## Context
PM-JAY was "ambiguous" for most people, with three general tips and no single next step. MJPJAY was "eligible" on the state alone.
Nothing told a person what to carry, what to ask, or what to do after a refusal.

## Decision
1. **Three results.** You qualify because, you do not because, or one step can decide it. Each open result names exactly one step.
2. **PM-JAY is answered twice:** for the whole family, and for a member aged 70 or above. One answer for both hid that the second does not cover the first.
3. **The official list is asked about, not guessed.** "Not on the list" counts only when the official check or a help desk said so. Without that the
   family is never told "does not qualify". The step links to the National Health Authority's beneficiary portal.
4. **MJPJAY needs the state and the ration card.** The two cited portals restate one order differently: "all families in the state" (Jalna) and "all
   ration card holders" (Dharashiv). The order itself was not read, so the answer is certain only where both agree. The person sees that they differ.
5. **An unknown answer never counts for or against.** A result is certain only if no answer to the unknown fact could change it. A test checks this for
   all 243 households of the five facts.
6. **One set of rules.** `schemesetu/rules.py` serves the new check and the older one. The questions come from running the rules on every
   possible answer (the pattern of ADR-060; SchemeSetu does not import BimaNyay).
7. **Only sourced papers are listed to carry.** The screen says the list is not complete, and the first thing to ask the desk is what else it
   needs. `schemesetu/source_gaps.py` lists what is left out and the document that would settle it. The person never sees that list.
8. **The page to print** has the results, the answers, the questions with room to write, and the date. There is no field for a name or a number.
9. **`POST /api/v1/schemesetu/household-check`** returns keys, and the apps have the words. It stores nothing and does not take income. (Since ADR-084 the apps keep the state as a fact of the open case.) The older routes accept two
   optional answers, `on_pmjay_list` and `maharashtra_ration_card`; without them they answer as before, so the phone app keeps working.

## Contradictory answers
- An ASHA or Anganwadi family that was told it is not on the list: the cited rule covers it, so it qualifies, with a warning and a question for the desk.
- A Maharashtra ration card but a home in another state, or the reverse: one step, ask the Arogyamitra.
- A place that is not clearly one state (a village, or Aurangabad, which is also in Bihar): asked again, and decides nothing.

## Not decided here, because no official source is saved
The kind (colour) of the ration card, identity, age and address papers, proof of being a health worker, complaint offices, time limits and
helpline numbers. The portal's address comes from the project's report (reference 11); the page was not opened for this work.

## Alternatives
- **Keep MJPJAY on the state alone.** Simpler, but it promises cover to a family without a ration card that one of the two sources does not name.
- **Ask the kind of ration card.** No saved source says that it decides anything.
- **List the usual papers from general knowledge.** Useful if right, a lost day's travel if wrong.

## Consequences
- In Maharashtra the web now asks one more question before it says "you qualify". The phone app and the background check of a case still use the state alone until
  they ask it too, so they can say "eligible" where the web says "one step can decide it".
- When the order of 28 July 2023 has been read, `mjpjay_family` in `rules.py` is the only rule to change.
- Hindi and Marathi wording is unreviewed. No official or help-desk worker has seen the page. Tested on invented households only.
