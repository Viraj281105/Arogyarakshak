# ADR-041: One shared claim record per case

- **Status:** Accepted and built (2026-12-20). The maintainer approved option B with all three recommended answers.
- **Date:** 2026-12-20

## Context
Checked in the code and by a test run on 2026-12-20:

- **The details do not come back.** BimaNyay's form lives only in the browser. After a refresh, or when the insurer's
  14 days are up, the person starts from an empty form. The follow-up letter needs the earlier facts and the new ones, so
  it works only in the same sitting.
- **They are stored anyway, where the person cannot see them.** Each BimaNyay check adds a row with the policy number,
  insurer, amounts, diagnosis and the insurer's reason word for word. Three checks made three rows. The claim pack reuses the
  newest drafted letter, but no route gives the facts back to the form.
- **The same details are asked for twice.** DaaviSetu and BimaNyay both ask for the policy number. BimaNyay also asks
  for the diagnosis, even when the case already has it.
- **Confirmation is lost.** The person ticks each value read from the letter, but nothing records what was confirmed,
  when, or which document it came from.

So the main gain is not less typing between modules, which is two fields. It is being able to come back to a dispute, and
giving later work (the settlement explainer, rules with dates) one set of confirmed facts to read.

## Options

| | What it does | For | Against |
|---|---|---|---|
| **A. Remember in the browser** | Keep the form in the tab | No server change | Gone on another device or when the tab closes; the server cannot use it |
| **B. Shared record, values only** | A table of confirmed facts for each case | Comes back anywhere; one copy; can be seen and corrected | Cannot show why a value is there |
| **C. B, plus a quote for every fact** | Also stores the line each value came from | Best evidence trail | Every quote can carry a name or an illness; much more personal text is kept |
| **D. Read BimaNyay's existing rows** | Prefill from the latest check | Smallest change | Other modules would read BimaNyay's table, which the import rules forbid; confirmation is still lost |

## Recommendation: B, with two quotes
Store confirmed values. Keep the letter's own words only for **the insurer's reason and the cited clause**, because there the
words are the fact. The reason is already stored that way today. For every other fact, store which document it came from
("Document 2 (.pdf)"), not the sentence.

**Correction:** B1 was first described to the maintainer as storing more than today because of these quotes. For the reason
that is not so. What is new is the cited clause, the paid amount, and a record of what was confirmed.

### What is stored
Table `kadi_case_facts`, one row for each fact: key, value, where it came from (typed, or a document label), the quote
(reason and clause only), when it was confirmed, and when it was replaced.

Facts in the first version: insurer, policy number, claim number, letter date, claimed, paid and refused amounts, stated reason,
cited clause, rejection type, diagnosis, hospital, sum insured, **years the policy has been held**.

The last one was added while building, not in the approved list. An appeal cannot be rebuilt without it, so a follow-up days
later would have meant typing it again. BimaNyay already stored it in its own row; here the person can see and remove it.

**Not stored here:** the patient's name, any unconfirmed value, and the letter itself. DaaviSetu still stores the name on its own
form, as today.

### Rules
1. A value enters only when the person confirms or types it. Nothing the software reads is saved on its own.
2. Modules show it as "from your case" and it stays editable. A value sent with a request always wins.
3. The person can see every fact on the case page, correct it or remove it.
4. Consent and ownership are checked as for other case data. Everything goes when the case is deleted or expires.
5. Without a case, nothing goes into this record. BimaNyay still works stand-alone, and still saves its own row to the account
   as it does today.
6. Modules read it through one Kadi service, never each other's tables.

### Consequences
- BimaNyay keeps one row for each case instead of one for each check, so fewer copies of health details are stored. The claim
  pack and the clinical review page already use only the newest row; tests must show both still work.
- The record joins a policy number and a diagnosis in one place. They already sit together in BimaNyay's rows, but a leak of this
  table would be as serious. It is not encrypted separately from the rest of the database.
- The consent text should name the policy number and illness among the details kept.
- **Limit:** a case is deleted 90 days after it is created (`CASE_TTL_DAYS`), and these facts go with it. That covers the
  insurer's reply, but a dispute that reaches the Ombudsman can outlast it. This ADR does not change the 90 days; the case page
  should show the date clearly. Keeping disputes longer is a separate privacy decision.
- Legal question unchanged: DPDP rule 8(3) may require some data to be kept for a year. A lawyer has to answer it.

## Building it

| Step | Work | Done when | Size |
|---|---|---|---|
| 1 | Table, migration, service, routes to read, save and remove; deletion and expiry | Tests show another account is refused and nothing survives deletion | M |
| 2 | Web: BimaNyay and DaaviSetu save and prefill; list on the case page | Refreshing, or using another device, brings the confirmed facts back | M |
| 3 | The follow-up letter starts from the saved facts; one BimaNyay row per case | A follow-up can be written days later without retyping | S |
| 4 | The same on the phone | Same tests pass | S to M |

Each step can be merged alone. Step 1 has no visible effect. If time is short, stop after step 3.

**Left for later:** policy start date instead of "years held" (with the dated rules, B2), and reading policy documents (B7).

## As built
- Rules: `packages/kadi/kadi/claim_facts.py` and `packages/api-client/src/claimFacts.ts` (shared by web and phone).
  Service: `app/services/claim_facts.py`. Routes: `GET`, `PUT` and `DELETE /api/v1/kadi/cases/{id}/facts`. Migration `0007_case_facts`.
- A source is `typed` or `insurer_letter` (since ADR-077 also `policy_schedule` and `discharge_summary`). BimaNyay reads the letter without adding it to the case, so there is no document number to give.
- Names found in the reason, the clause and the diagnosis are masked before saving, so a filled-in reason can show
  `[REDACTED]`; the form says so. Masking finds most names, not every one.
- Emptying the claim number or the letter date, or answering "No" about policy terms, removes the saved fact at the next check.
- A fact keeps its 20 newest earlier values. Removing a fact removes those too.
- **Which facts did the first appeal use?** If a fact changed on a later day, the follow-up asks when the first appeal was sent and
  uses the values held at the end of that day. A correction made the same day counts as a typing mistake.
- **Whether fraud was alleged is not stored.** When it matters, the follow-up asks whether the first letter said so too, so the letter
  cannot call an old allegation new.
- The amount paid and the sum insured are accepted by the API but no screen saves them yet: the amount paid is shown without a tick,
  so the person has not confirmed it, and no form asks for the sum insured.
- The phone shows and removes facts on the BimaNyay screen; correcting one is done in the form.

## Decisions taken
All three recommendations were approved on 2026-12-20.
1. **Which quotes to keep.** Recommended: the reason and the clause only. The alternative is all of them (option C).
2. **Keep a value after it is corrected?** Recommended: yes, until the case is deleted, because the follow-up letter compares
   old and new. The alternative is to overwrite it, and then follow-ups work only in one sitting.
3. **Turn it on by default for a case with consent?** Recommended: yes, with the list visible on the case page. The alternative
   is to ask "save these to my case?" each time, which is safer but easy to miss.

**Addition, 2026-12-23:** four more facts hold the answers about a waiting period or missing papers: `waiting_period_kind`,
`treatment_after_accident`, `condition_declared` and `missing_papers_from_hospital` (ADR-045).

**Addition, 2026-12-24:** four more facts hold the answers about a policy limit or a refused cashless request: `policy_limit_kind`,
`policy_limit_value`, `limit_is_only_reason` and `repayment_claim_sent` (ADR-046). ADR-077 adds `admission_date`, `discharge_date`, `policy_start` and `policy_end`.

**Addition, 2026-12-23:** three more facts say which CGHS rates apply: `hospital_city`, `hospital_accreditation` and `ward_type` (ADR-044).

**Addition, 2027-01-01:** two more facts are asked by several modules: `complaint_sent_on` and `home_state` (ADR-084).
