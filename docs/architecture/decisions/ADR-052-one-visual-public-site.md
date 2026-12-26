# ADR-052: The public site becomes one visual home page and one help page

- **Status:** Accepted (2026-12-26). The maintainer approved the design and asked for each of its three steps. ADR-051 belongs to another branch.

## Context
Seven public pages repeated the same facts. The home page alone was 1,404 words and 10.8 desktop screens (17.1 on a phone), so a person with a
rejection letter had to read a lot before finding where to start. The measurements and the page-by-page verdict are in
`docs/superpowers/specs/2026-12-26-one-page-visual-site-design.md`.

## Decision
1. **Two public pages:** Home (pictures) and Help and privacy (details). My cases stays, because it is the app, not a brochure.
2. **Home shows, Help explains.** Home has four parts: a promise, one letter followed through four pictures, five papers to choose from, and the last
   questions. Anything longer than a caption goes to Help.
3. **Limits are tested** (`apps/web/tests/home_page.test.ts`): at most 350 English words before anything is opened, and 12 for a scene caption.
   Length is measured by hand: at most 4 desktop screens and 7 phone screens of 800 px.
4. **Honest statements may not be cut for brevity.** Tests hold these: the app does not decide the claim or promise a result; masked text goes to Groq in the
   United States only with consent; "rules do not cover this" and "not compared" are shown as results; each paper repeats a limit its check
   already publishes; every worked picture is labelled synthetic; every date and amount comes from a published example.
5. **No automatic play.** A picture changes only when the visitor asks. Movement is short and stops for reduced motion, in the system or in the app.
6. **Little browser code.** The pictures are server-rendered. `PictureTabs` is the only new client component.

## Order of work
| Step | What | State |
|---|---|---|
| 1 | Home, and a short footer with no repeated links | Built |
| 2 | Help and privacy in one page, a two-link header, redirects from the old addresses | Built |
| 3 | My cases: cases first, the paper picker, a ring for the days left | Built |

## Help and privacy (step 2)
- `/help` has four parts: questions, your data, limits and sources, about. Platform, How it works, Security and About are deleted.
- **What is folded and what is not.** The eight limits of the app are always in view. The full data table, the 17 controls, the "have ready" lists, each check's
  limits and sources, the evidence labels and the principles sit in closed rows. A link into a row (`/help#limits-billnyay`) opens it.
- **Nothing published may be lost.** `tests/fixtures/published_statements_2026-12-26.json` holds every limit, control, question, source and data destination as
  published before the merge. `tests/help_page.test.ts` compares the page with it word for word. When a fact changes, change the fixture in the same commit.
- **What was dropped on purpose:** the problem, step, input and output texts of the module pages, the six-step page, the account table and the shared-context
  text. The home page now tells that story, or the questions and controls already say it.
- **Old addresses redirect to the part that replaced them, temporarily (307)**, because browsers remember a permanent redirect. Make them permanent after the
  July 2027 release.

## My cases (step 3)
- **Cases come first**, one card each: the days left as a ring, the billed total, the two dates and one button. Below them, "which paper do you have?" with the same
  five pictures as Home and one upload box beside them. The grid of tools is gone.
- **The ring uses the case's own start and expiry dates**, not a fixed 90 days. Without both dates there is no ring. The number and the words carry the meaning.
- **Six cases are listed, plus every case that ends within 14 days.** A case about to be erased is never folded away.
- **No progress is shown** (read, checked, letter sent). The case list does not return it, and it must not be guessed.
- **The chosen paper does not start a check by itself.** After the upload the case overview opens, as before, because the person confirms the read details there.
  Rejection, medicine and scheme checks also offer the way that needs no file.
- The page waits for the case list before it draws, so nothing moves under the pointer. If the list fails, the error and the upload box both show.

## Consequences
- The reference counts and the language notes moved from Home to Help, so nothing published was lost.
- The Hindi and Marathi lines are machine translations that no native speaker has checked. The Hindi home page has 363 words.
- We do not know yet that people understand the pictures better than the text. That needs a test with people.
