# ADR-085: Where a scheme answer comes from, and whether its official page still says so

- **Status:** Accepted (2027-01-01). Plan item S8. Takes the place of the crawler in issue 59 and of the "RAG citation UI" in issue 100.
- **Date:** 2027-01-01
- **Builds on:** ADR-068 (one answer per scheme), ADR-071 (a date on every data set).

## Context
Every SchemeSetu answer named its official sources, but the screens showed only a link. Nobody could see what the page says, or when we read it. And nothing noticed a page that
changed after the reading: a rule could be wrong for months. The date "look again by" stood only in our own scorecard.

Issue 59 asks for a crawler that loads new circulars into the database. That would let a page change an answer without a person reading it, and it would contact government sites
without a maintainer's decision (`AGENTS.md`, network boundaries).

## Decision
1. **The way from the answer to its source is on the card:** what the page says in plain words (English, Hindi, Marathi), the link with its page, and the day we last looked.
   The words are our summary and say so. A test checks that they name no figure and no scheme that the recorded statement lacks.
2. **Each cited page has a record** in `packages/schemesetu/schemesetu/data/source_pages.json`: a fingerprint from the day it was read (for a PDF the hash of the file, for a web page a short
   hash of each line of 40 characters or more, so that menus and visitor counters do not count) and the result of the last comparison. No page text is stored.
3. **A maintainer compares, by hand:** `scripts/check_scheme_pages.py`, steps in `docs/operations/scheme-pages.md`. The app, its tests and CI never contact the sites.
4. **Three warnings,** on every mention of the page: it changed, it is gone, or nobody has looked for 180 days. The full sentence stands on the card, outside the folded part. The mark goes onto the
   printed page for the help desk too, and into the older form and the treatment search.
5. **A changed page does not change the answer.** Until a person has read it nobody knows what the change means. The family is told to ask the desk.
6. **A change stands until a person reads the page again** and sets the new day in `thresholds.py`. The tool stores no new fingerprint without that day, and the old bytes coming back do not clear it.
7. **A changed page stops a release** on the day it is found: it is due at once in the scorecard, which `scripts/release/data-dates.mjs` reads.

## Consequences
- **Three of seven pages have a fingerprint** (the two Maharashtra orders and the 70+ questions and answers, from the files of 29 December 2026). The two press releases and the page of Zilla Parishad Jalna were read on
  13 September 2026 without keeping a copy. For them only the 180 days count, until someone reads them again. The address of the official list has no rule on it, so only its presence would be checked.
- From 12 March 2027 families see "nobody here has looked since 13 September 2026" unless someone looks before.
- A warning can be a false alarm: a new sentence in a side column counts as a change. It costs a maintainer one reading.
- A change that the page does not show, such as a newer order at another address, is not noticed. That still needs a person who looks for new orders.
- Phones older than this version ignore the new fields and show the links as before.

## Alternatives
- *A crawler or a nightly job.* Rejected for the reasons above.
- *Show the original clause inside the app.* The orders are Marathi scans without usable text. The link opens the PDF, at its page where the site allows it.
- *Withhold the answer when a page changed.* A moved comma would leave a family without help.
- *Only SchemeSetu for now.* IRDAI's rules have their own list of files and hashes (`data/legal_sources`). The same record could hold them later.
