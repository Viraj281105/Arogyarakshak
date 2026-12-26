# ADR-052: The public site becomes one visual home page and one help page

- **Status:** Accepted (2026-12-26). The maintainer approved the design and asked for its first step, the home page. ADR-051 belongs to another branch.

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
| 2 | Help and privacy in one page, a two-link header, redirects from the old addresses | Not started |
| 3 | My cases: cases first, the paper picker, a 90-day ring | Not started |

Until step 2, Platform, How it works, Security, About and Help stay as they are and "Limits and sources" links to the Platform pages.

## Consequences
- The reference counts and the language notes moved from Home to Help, so nothing published was lost.
- The Hindi and Marathi lines are machine translations that no native speaker has checked. The Hindi page has 363 words.
- We do not know yet that people understand the pictures better than the text. That needs a test with people.
