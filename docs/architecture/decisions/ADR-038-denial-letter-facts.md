# ADR-038: How a rejection letter is read: facts with a quote and a state

- **Status:** Proposed (2026-12-13); becomes Accepted when the maintainer approves the week 14 to 20 December branch
- **Date:** 2026-12-13

## Context
BimaNyay needs seven facts from the insurer's rejection letter, and today the person types all of them.
Reading the letter is the biggest gap in the main flow (`docs/planning/week-2026-12-14.md`). A wrong
amount or date in an appeal letter harms the person, and the audits found earlier flows that filled in
values nobody supplied. The reader must therefore never present a guess as a fact, and the person must see
where each value came from.

## Decision
- **One shape for every fact.** `kadi.denial_letter.models.LetterFact` holds a `value` (canonical form: ISO
  date, plain-digit amount, text as written), the exact `quote` it was read from, and a `state`:
  - `found`: a value and a quote, both required;
  - `not_found`: no value, no quote; the letter does not say it, or it could not be read;
  - `unclear`: no value and at least two different `candidates` for the person to choose from.
  The model rejects any other combination, so no extractor can return a bare value.
- **The facts.** `DenialLetterFacts` has nine fields: insurer name, policy number, claim number, letter date,
  claimed, paid and denied amounts, the stated reason, and the policy clause the insurer cites. Each defaults
  to `not_found`.
- **Quotes are checked.** `quote_appears_in(quote, letter_text)` (case and whitespace insensitive) lets the
  service discard any `found` fact whose quote is not in the letter, for example a value a language model
  invented.
- **The person confirms.** Reading produces a proposal. A value reaches an appeal draft only after the person
  confirms or corrects it on a confirmation screen (week plan task 3.3). `unclear` and `not_found` are asked,
  never filled.
- **Where it lives.** Shared reading code is Kadi's (`packages/kadi/kadi/denial_letter/`), as the Kadi layer
  rule requires. Suggesting a denial category from the reason belongs to `bimanyay`, not Kadi.
- **No retention.** The objects hold short quotes and values only. The letter text, the file and the facts are
  not stored or logged; the service returns them to the person (zero document retention). A test for this is
  week plan task 2.6.

## Consequences
- Extractors (rules first, an optional model pass second) all return this one type, so they can be compared
  and scored per field (task 2.7).
- The confirmation screen can show found, unclear and missing facts without extra logic.
- Strings are canonical, not typed (no `Decimal` or `date` in the model), to keep the API contract simple;
  converters live beside the extractors and are tested there.
- A fact with no printed source line, such as one inferred from layout, cannot be `found`. This costs some
  recall and is intended.
- Accuracy on real insurer letters is unmeasured. The evaluation uses synthetic letters until consented
  letters exist (issue 186).

## Alternatives considered
- **A plain value with a confidence score.** Rejected: a score hides whether the text supports the value and
  invites thresholds nobody can justify.
- **Typed fields (`Decimal`, `date`).** Rejected for now: an unreadable amount would need an invalid typed
  value or a second field to say so.

## Amendment 2026-12-13: optional model pass (task 2.3)

`LetterFact` gains `source` (`rules` default, or `model`). `kadi.denial_letter.fill_gaps` may ask a language model to fill `insurer_name`, `stated_reason` or `clause_cited` only where the rules found nothing; it never changes a found or unclear fact. The model returns an exact quote, never a value; the value is derived from the quote in code, the quote must appear in the original letter, and a quote that fails that, contains the redaction mark or has the wrong shape for its field is dropped. The letter is masked with `redact_pii` before it is sent, so names and policy/claim numbers are never model-read and amounts and dates stay rule-only. Off by default (`DENIAL_LETTER_LLM_ENABLED`), needs `GROQ_API_KEY`, and any failure returns the rules' reading. The screen labels a model-filled value and asks for extra care. **Not yet done:** the prompt has not been run against a real model, and the pass is not scored; scoring it on the dev letters is a later step.

## Update, 2026-12-20: the reason is a choice
The reader was right about half the time when it named one reason, and a tick beside a plausible sentence is easy to give.
The response now also carries `reason_options`, up to three of the letter's own sentences, and the apps ask the person to
pick when there are two or more. Nothing is preselected. `stated_reason` stays for older clients and for the scores.
Rejected: changing `stated_reason` to `unclear` in these cases, which would have broken the comparison with past sets.
