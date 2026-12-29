# ADR-071: One scorecard for all modules, and a date on every reference data set

- **Status:** Accepted (2026-12-28). Plan items F4 and F2 (`docs/planning/module-depth-plan.md`, section 2).
- **Date:** 2026-12-28
- **Builds on:** ADR-024 (evaluation gate), ADR-042 (dated rules), ADR-043 (CGHS list)

## Context
The figures for each module stood on many pages, written by hand. Several readers were changed after their score, so a reader of one page
could take an old figure for the present one. Reference data had sources, but only the medicine prices had a date after which they are out of date.

## Decision
1. `python -m app.evaluation.scorecard`, run from `apps/api`, prints the scorecard and writes `docs/evaluation/scorecard.md` and `scorecard.json`. `--check` writes nothing and
   fails when the files are stale or data has expired.
2. **Coverage is counted** from the code and the data files.
3. **Nothing is scored.** Accuracy comes from the committed result files. A figure that stands only on a page is copied with its sentence, and a test looks for the sentence.
4. **Each figure carries its label in the same cell:** "unseen, scored once", "known data, not an unseen score", or "not measured". A known set cannot meet a pass mark; the code refuses it.
   Sets are never added together.
5. **"Changed since" is found out, not typed.** `scored_readers.json` holds git's file ids of a reader at the scored commit. The command compares them with the files of today. Any
   difference counts, also a comment: the label may be too strict, never too kind. Only the reader's own files are compared, not all they import.
   For the letters of the language model no commit was recorded, so there the label rests on a sentence of the page.
6. **Reference data stays where it is.** `reference_sets.py` describes each set in one format: source, place of the rows, date in force, end date, who checked it.
   No source read so far names an end date, so each set has a "look again by" date that is our own choice, with its reason:

   | Data | Date | Reason |
   |---|---|---|
   | NPPA prices, GST on medicines | 1 April 2027 | NPPA revises every 1 April |
   | CGHS lists, the team's own word lists | 1 April 2027 | One yearly day for everything |
   | IRDAI rules and complaint periods | 90 days after they were read | News of a newer circular that nobody has found (ADR-042) |
   | Scheme pages, provisions for letters | 180 days after they were read | Pages change without notice |

7. Tests fail when the committed scorecard is stale, a named file is missing, or a result file in `docs/evaluation` or a data file in `packages` is not listed.
8. **Expired data stops a release, not every pull request.** The tests only warn. `scripts/release/data-dates.mjs` reads the dates from the committed `scorecard.json` and refuses the tag.

## Consequences
- **A change to a count, a result or a scored reader needs the command run again.** When two branches both change the scorecard, do not merge the two files by hand: run the command.
- **A release can be refused on a day when nobody changed anything.** That is its purpose. Look at the source, then change the data or the date.
- An end date does not stop the app itself. Only DawaCheck warns the person today (`reference_is_outdated`).
- "Nobody yet" stands beside every set: no qualified person outside the team has checked one.
- The page shows that three of six modules have no unseen measurement, and that every figure comes from invented documents.
- F2 also asks for one loader. That is not done: each package still loads its own data.

## Alternatives
- *Move all data into one folder and format.* Large change in packages others are editing, and it adds nothing a person can see.
- *Run the scorers again for each scorecard.* A spent set would look like a new score.
- *Type "changed since" by hand.* It would be forgotten at the next change.

## In CI
The API tests already contain these checks, so nothing has to be added. The release workflow runs `node scripts/release/data-dates.mjs`.
