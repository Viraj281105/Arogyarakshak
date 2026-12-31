# ADR-083: Coverage warnings before admission quote the person's own policy

- **Status:** Accepted (2026-12-31). Plan item P5.
- **Date:** 2026-12-31
- **Builds on:** ADR-077 (reading the policy schedule), ADR-059 and ADR-069 (nothing unconfirmed is used), ADR-045 (waiting periods).

## Context
A family often learns at discharge that the room was above the policy's limit, or that a waiting period still ran. The schedule says so beforehand, in words such as "2% of the sum insured,
maximum Rs. 5,000 per day". The reader of ADR-077 finds those words, but nothing compared them with the planned stay.

## Decision
1. **Two steps.** The schedule is read by the existing papers route. The person ticks the values that are right and types what they plan. Only that goes to
   `POST /daavisetu/coverage/check`. Nothing is saved on the way.
2. **A finding without the policy's words cannot be made.** The type demands at least one quote, and a printed limit must stand in its quote.
3. **Words become figures in Kadi (`printed_limits.py`), by rules.** Words that can mean two things are "not understood", never a likely figure. A number that is left over is one of them.
4. **Three outcomes:** a warning, "still to check", and "nothing stands out". The app never says "covered" or "will be paid", and names every topic that was not compared.
5. **Waiting periods count from the first policy** without a gap: the date on the paper, else the person's answer. If neither is known, only the latest possible start is, so the app may say
   "over" but never "still runs".
6. **IRDAI's standard wording of 2019** leaves accidents out of the 30-day wait and the one for listed diseases, but not out of the one for earlier illnesses. After an accident the first two are
   "check your policy", not a warning.
7. **Longer than 36 months:** the 2024 regulations (Schedule III, clauses 1.7 and 7) allow no longer wait. For a policy that began on or after 1 October 2024, a printed 48 months becomes a
   question to the insurer once 36 months are over.
8. **No figure for the co-payment** when the estimate is above what is left of the sum insured. The order of the two cuts matters then, and policies differ on it.
9. **Several values for one field:** none is used; the app says to ask the insurer.

## Alternatives
- **Read and compare in one step.** Quicker, but a misread limit would become a warning, or hide one.
- **Let the language model read the limits.** It can turn unclear words into a confident figure.
- **Look up the treatment in the policy's list of diseases.** Left out: the list is in the policy wording, not the schedule. The person is asked instead.

## Consequences
- The policy wording can hold limits that the schedule does not. The app says so each time.
- A bonus or a second policy is mentioned, not calculated.
- **Not measured on unseen papers, and not tried on a real policy.** No billing desk or lawyer has reviewed it. The Hindi and Marathi sentences are unreviewed.
- To stay within the phone's size limit, the build also leaves out Expo's old file functions, which only throw (ADR-070, `docs/development/performance-budgets.md`).
