# ADR-054: The bill result starts with what to ask, and the person picks what goes in the letter

- **Status:** Accepted (2026-12-26). Step B7 of `docs/planning/module-depth-plan.md`, issues 98 and 99.

## Context
The result of a bill audit had grown to five parts: totals, a chart, every line, an operation with its package, and the checks without a rate. The biggest item could be
in any of them, and a new user had to compare the parts. The letter to the hospital took every point the app had found. A person who knew the answer to one of
them could not leave it out, and could not ask about a line that had no rate.

## Decision
1. **One list, made by the server** (`billnyay/question_list.py`, `questions` in the audit response). It holds lines above the CGHS rate, lines CGHS counts in another
   charge, findings of the bill checks, operations above their package rate, and lines that were compared with nothing. The biggest amount comes first.
   An operation that is asked about with its package is not listed a second time as a line.
2. **A line without a rate is never suggested.** It has a plain question and an empty tick box. Only the person knows whether they can tell what it was for.
3. **Lines are shown in three groups:** above the rate or counted in another charge; compared and not above; not compared. No group is called "fair" or "correct".
4. **The letter holds only the ticked points.** `POST /billnyay/cases/{id}/appeal` takes an optional body `{"include": [ids]}`. The server builds the list again and
   accepts only ids on it. If one is gone it answers 409 and stores nothing: a point is never left out without a word. Without the body the route works as before.
5. **This letter uses no language model.** Its amounts come from the audit, and the judge step checks it like the other letters.
6. **A letter never outlives its audit.** A changed tick, a new audit, or an answer about a line removes it from the screen, also when the answer
   is saved while the letter is being written.
7. **Ids come from the content** (line id, kind of finding, document and total), so ticks survive a new audit when the point is still the same.

The screen keeps saying that CGHS rates do not cap what a private hospital may charge, and that a question is not proof of a mistake. There is no migration and no new
dependency.

## Consequences
- The letter without a model now holds the same points as the list with nothing changed.
- **A case still keeps one BillNyay letter.** Writing the letter to the hospital replaces a stored appeal against the insurer, and the claim pack then holds the
  letter to the hospital. This was already so for the letter without a model. Keeping both needs a migration and is open.
- The amounts in the list must not be added up: one line can be in two points, for example as part of a package and as a repeated line. The app shows no such sum.
- Points already chosen are kept on the device's screen only. They are not stored, so leaving the page resets them.

## Alternatives rejected
- **A chat with the judge agent (issue 98).** A chat can invent a figure or a rule. One checked question for each point does the same job.
- **A new chart (issue 99).** A bar beside each point answers "which is biggest" where the question is asked. The chart of the whole bill stays below it.
- **Building the list in the web and phone apps.** Two copies could differ, and the server would have to trust the text it is sent.
