# "Check what we read" screen: design sketch

**Status:** sketch for review (week plan task 2.8, 2026-12-13). Nothing here is built. Screens are built in tasks
3.2 (upload), 3.3 (this screen on web) and 3.4 (mobile). **Reads from:** `POST /api/v1/bimanyay/denial-letter/read`
(`docs/api/overview.md`), ADR-038 (`docs/architecture/decisions/ADR-038-denial-letter-facts.md`).
**Hindi and Marathi wording is not written yet.** When it is, it is machine translated and marked unreviewed, as
for every other screen.

## 1. What the screen is for

A person has just uploaded the insurer's rejection letter. The reader proposes up to nine facts. This screen is
where they check each one against their own letter, fix what is wrong and confirm. **Nothing the reader proposes
reaches an appeal letter until the person has confirmed it** (ADR-038). A wrong value that looks official is worse
than an empty box, so the screen is built to make checking easy and skipping hard.

Principles:

1. **Show the evidence.** Every proposed value sits next to the exact words of the letter it came from.
2. **Say what we could not read.** A missing or doubtful fact is shown as such, never filled in.
3. **Typing by hand always works.** Upload is optional; the existing form stays and is what this screen fills.
4. **No score, no "AI confidence".** The reader gives no confidence number and the screen shows none. It shows
   found, unclear, missing.
5. **Plain words.** "We read this from your letter", not "extracted entity".

## 2. The fields and where each goes

| Fact (API field) | Shown as | Goes to (existing form field) | Note |
|---|---|---|---|
| `insurer_name` | Insurer | insurer name | The reader does not read this yet (always missing in v1.2.0). Typed by the person. |
| `policy_number` | Policy number | policy number | |
| `claim_number` | Claim number | claim number (optional) | Often absent from a letter. Missing is normal. |
| `letter_date` | Date of this letter | "date the insurer replied" | Starts the Ombudsman one-year limit, so a wrong date moves a deadline: it gets the strongest check (section 5). |
| `claimed_amount` | Amount you claimed | claimed amount | |
| `paid_amount` | Amount the insurer paid | what the insurer paid (optional) | Confirmed like the others since 2026-12-27 (ADR-059). Before, it was only shown. |
| `denied_amount` | Amount refused | denied or deducted amount | |
| `stated_reason` | The insurer's reason | denial reason | Long text; shown in full, editable. |
| `clause_cited` | Clause the insurer cites | "points to policy terms" = yes, and the clause itself (optional) | Printed in the letter to the insurer (ADR-059). |
| `category_suggestion` | Type of denial | denial category dropdown | A suggestion, shown separately (section 4). |

### Proposed answers (ADR-059)

Below the type of denial, the screen shows answers the letter seems to give to the questions of **the type the person agreed
to**: which waiting period, which limit, its size (only once the kind is accepted), and whether the hospital keeps the missing
papers. An allegation of fraud is shown for every type. Each has the sentence it was read from and two choices, "Yes, that is
right" and "No, I will answer it myself". Neither is preselected, and "Use these in my appeal" waits until one is chosen. Only a
"yes" reaches the form. If no type was agreed to on this screen, only the fraud answer is shown; the person answers the rest in
the form.

## 3. The four states of a fact

Each field is exactly one of these. They differ by **text and shape, never by colour alone**.

| State | API | What the person sees | What they must do |
|---|---|---|---|
| **Found** | `state: found` | The value in an editable box, the quote under it ("From your letter: ..."), a "Looks right" check. | Check it, then tick "This is correct" (or edit it, which ticks it for them). |
| **Unclear** | `state: unclear` | "The letter shows more than one." The candidates as radio choices, plus "None of these, I will type it". No value is chosen for them. | Pick one or type. Cannot be confirmed until they do. |
| **The insurer's reason, several possible** | two or more `reason_options` | "Pick the reason", with up to three of the letter's sentences as radio choices, whatever `stated_reason` says. The type of denial waits for the pick and follows it; picking another reason clears an agreed type (2026-12-20). | Pick one or type. |
| **Missing** | `state: not_found` | "We could not find this in your letter." An empty box. | Type it, or leave it empty if it is optional or the letter does not say. |
| **Unreadable** | `status: unreadable` (whole letter) | A banner instead of the list: "We could not read this document." Why it may have failed, and two buttons: "Try another photo or file" and "Type the details instead". | Choose one. The form is left exactly as it was. |

A fourth overall case, `status: partly_read`, shows the normal list with a banner above: "We could only read part of
this document, so some facts may be missing." Missing rows then say "may be on a page we could not read".

### Sketch: desktop (one column of rows, evidence beside the value)

```
 Check what we read from your letter
 We read this from your letter. Check each one against the letter, and correct anything that is wrong.
 Nothing is used in your appeal until you confirm it.                       [ 6 of 9 confirmed ]

 ┌ Policy number ───────────────────────────────────────────────────────────────────────────────┐
 │  [ EGI/HLT/2024/558201        ]    From your letter:                                        │
 │  [x] This is correct               "Policy No.: EGI/HLT/2024/558201"                        │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
 ┌ Date of this letter ─────────────────────────────────────────────────────────────────────────┐
 │  [ 04 / 11 / 2026 ]  (day / month / year)   From your letter: "Date: 04 November 2026"      │
 │  [ ] This is correct            ⚠ This date sets your deadlines. Check it twice.            │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
 ┌ Amount you claimed ──────────────────────────────────────────────────────────────────────────┐
 │  The letter shows more than one:                                                             │
 │   ( ) Rs. 1,85,000   "claim of Rs. 1,85,000/- submitted"                                    │
 │   ( ) Rs. 1,58,000   "revised bill of Rs. 1,58,000"                                          │
 │   ( ) None of these, I will type it   [ ____________ ]                                      │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
 ┌ Claim number (optional) ─────────────────────────────────────────────────────────────────────┐
 │  We could not find this in your letter.   [ ______________ ]                                 │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
 ...
 ┌ Type of denial ──────────────────────────────────────────────────────────────────────────────┐
 │  We think this is: Investigation only   [ change ▾ ]                                         │
 │  Because the letter says: "hospitalisation was for investigations only"                      │
 │  [ ] I agree                                                                                 │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘

                                         [ Back ]   [ Use these in my appeal ]   (disabled until
                                                    every found / unclear row is confirmed or edited)
```

### Sketch: phone (single column, quote collapses under the value)

```
 ┌─────────────────────────────┐
 │ Check what we read          │
 │ Check each one against your │
 │ letter. Nothing is used     │
 │ until you confirm it.       │
 │ 6 of 9 confirmed            │
 ├─────────────────────────────┤
 │ Policy number               │
 │ [ EGI/HLT/2024/558201     ] │
 │ From your letter ▾          │  <- tap to open the quote
 │ [x] This is correct         │
 ├─────────────────────────────┤
 │ Amount you claimed          │
 │ The letter shows more than  │
 │ one:                        │
 │ ( ) Rs. 1,85,000            │
 │     "claim of Rs. 1,85,000" │
 │ ( ) Rs. 1,58,000            │
 │     "revised bill ..."      │
 │ ( ) None, I will type it    │
 ├─────────────────────────────┤
 │ Claim number (optional)     │
 │ We could not find this.     │
 │ [                         ] │
 ├─────────────────────────────┤
 │ [ Use these in my appeal ]  │  <- sticky bottom bar, disabled
 └─────────────────────────────┘     until rows are confirmed
```

On the phone the quote is closed by default for short values and open by default for the date and the reason, so
the two highest-stakes rows are never confirmed without the evidence on screen.

## 4. The category suggestion

`category_suggestion.state` has three values and each is a different row:

* `suggested`: "We think this is: **Investigation only**", the quote that led to it, a dropdown to change it and an
  "I agree" tick. It is a suggestion: the dropdown is a normal selection that the person may change at any time.
* `unclear`: "The letter points to more than one type" with the candidates as radio choices and "I am not sure".
  Never pre-selected.
* `none`: "We could not tell the type from the reason." The dropdown is empty. If `unsupported_kind` is set
  (for example "not medically necessary"), add: "Your insurer's reason is a type we do not check yet. Pick the
  closest, or choose 'Other' once it exists." Until a category for it ships (task 4.2), do not offer a wrong one.

## 5. Confirm rules (what "confirmed" means)

1. A row counts as confirmed only after the person ticks it **or edits its value**. Opening the screen confirms
   nothing; "Select all" does not exist.
2. A value is sent to the form and the appeal only from a confirmed row. A found row left unticked is dropped
   from the form, not silently used.
3. `unclear` rows need a choice or typed text. `not_found` rows are confirmed by being filled in, or knowingly
   left empty when optional (claim number, clause, insurer reply date).
4. **Letter date:** the tick is labelled "I checked this date against my letter" and the row carries the
   warning "This date sets your deadlines." An unreadable or unlikely date (in the future, more than a year
   old) is shown as unclear, never silently accepted. The existing timeline rules still validate it (422).
5. **Amounts:** if confirmed claimed, paid and refused amounts disagree (refused more than claimed; paid plus
   refused more than claimed) show a plain warning, not a block: "These amounts do not add up. Check them against
   your letter." The person can still continue.
6. Changing any value after confirming it clears its tick.
7. The summary count ("6 of 9 confirmed") counts rows that need action; missing optional rows are not counted.
8. Leaving the screen never stores the letter or the result (zero retention). Going back returns to the upload
   step, and a new upload starts again. Nothing is remembered between visits.

## 6. Wording (English, first draft)

| Where | Text |
|---|---|
| Title | Check what we read from your letter |
| Intro | We read this from your letter. Check each one against the letter, and correct anything that is wrong. Nothing is used in your appeal until you confirm it. |
| Found row quote label | From your letter: |
| Found tick | This is correct |
| Date tick | I checked this date against my letter |
| Date warning | This date sets your deadlines. Check it twice. |
| Unclear | The letter shows more than one. Pick the right one, or type it. |
| Missing | We could not find this in your letter. |
| Missing, optional | We could not find this in your letter. You can leave it empty. |
| Partly read | We could only read part of this document, so some facts may be missing. |
| Unreadable | We could not read this document. A clearer photo, or a text PDF, usually helps. |
| Unreadable buttons | Try another photo or file / Type the details instead |
| Busy (503) | The document reader is busy. Please try again in a moment. |
| Primary button | Use these in my appeal |
| Disabled hint | Confirm the highlighted rows to continue. |

Do not use: "extracted", "AI", "confidence", "detected", "parsed", "OCR". Do not say the reader is accurate.

## 7. Accessibility (checked later in task 3.7; screen reader is untested)

* Every row is a `fieldset` with a `legend` (the field name); inputs have visible labels, never placeholder-only.
* State is conveyed by text and an icon with a text equivalent, not colour alone. Warning rows use the existing
  evidence tokens (contrast checked in CI, `packages/design-tokens/contrast.mjs`).
* The quote is real text, in a `blockquote` with the label "From your letter", selectable and readable at 200% zoom.
  Hindi and Marathi quotes use the app's Devanagari font stack and are never truncated.
* Radio groups for the unclear rows use native radios with arrow-key navigation; "None of these" reveals its text
  box and moves focus to it.
* The confirmed count and the disabled-button hint are in an `aria-live="polite"` region; the button is
  `aria-disabled` with the hint linked by `aria-describedby`, so it stays focusable and explains itself.
* On opening, focus moves to the screen heading. After an edit, focus stays where it was.
* Tap targets are at least 44 by 44 px on the phone; the sticky bar does not cover the last row (bottom padding).
* No timeouts, no auto-advance, no content that moves while being read.

### 7.1 What task 3.7 checked (2026-12-14)

* **Web, automated:** axe-core 4 (WCAG 2.0/2.1 A and AA plus best-practice rules) run in a browser on the upload
  panel, on the check screen with found, not-found and unclear rows (radio groups), and with the "None of these"
  box open: **no violations in any of the three states.** Axe finds roughly a third of real problems; this is not a
  claim of conformance. A permanent version is in `tests/e2e/specs/denial-letter.spec.ts` (written, not run in CI yet).
* **Web, keyboard:** from the file input, Tab reaches "Read my letter" and Enter opens the check screen with focus on
  its heading; every input has a label; checkboxes and radios are native. **One gap found and fixed:** choosing "None
  of these" left focus on the radio instead of moving it into the box it reveals (this section promised that). It now
  moves; verified in the browser.
* **Mobile, by reading the code only:** every text box and switch has an `accessibilityLabel`, choices are buttons with
  `selected` state, buttons are at least 44 pt, and the check screen is announced when it opens (added). Not run.
* **Not tested:** any screen reader (NVDA, VoiceOver, TalkBack), mobile on a device, 200% zoom, Hindi/Marathi layouts,
  and the faint focus ring on text inputs (a 3 px tint plus a dark border; it was not measured against 3:1).

## 8. What this sketch does not decide

* Whether the screen is a step in the BimaNyay tab or a modal on the phone: open for task 3.3 and 3.4. This
  sketch assumes a step.
* Hindi and Marathi wording: written and flagged unreviewed during task 3.3, kept in
  `packages/i18n` and `apps/mobile/src/translations/ui.ts` like the other BimaNyay strings.
* How the screen looks with real letters: the reader has only been scored on 20 synthetic dev letters
  (`docs/evaluation/`); the share of rows that arrive "found", "unclear" and "missing" on real letters is
  unknown. The design must hold when most rows are missing, because on a poor photo they will be.
* A reviewer or practitioner has not seen this design. It is a developer's sketch.
