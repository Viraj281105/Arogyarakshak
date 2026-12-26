# One visual home page: design and plan

**Date:** 2026-12-26. **Status:** approved. Steps 1 (Home) and 2 (Help and privacy) are built, see ADR-052; step 3 (My cases) is not started.
**Scope:** `apps/web` public pages, header, footer and the case desk. No change to checks, rules or letters.

## 1. The request

Are Platform, How it works, Security, Help and My cases needed? If not, merge them, keep complexity off
the landing page, avoid moving between pages and long scrolling, and tell the story with pictures
instead of text.

## 2. What is there today (measured 2026-12-26 on the running site)

One "screen" is 800 px high. Words are those visible inside the page body.

| Page | Desktop screens (1280 px) | Phone screens (390 px) | Words | Figures |
|---|---|---|---|---|
| Home | 10.8 | 17.1 | 1,404 | 8 |
| Platform | 9.0 | 14.5 | 1,207 | 0 |
| Platform / BillNyay (one of six detail pages) | 7.9 | 12.8 | 1,114 | 1 |
| How it works | 5.3 | 8.1 | 579 | 0 |
| Security | 6.6 | 11.3 | 1,058 | 0 |
| Help (answers closed) | 6.0 | 8.8 | 459 | 0 |
| About | 5.6 | 8.9 | 715 | 0 |

"Figures" counts `<figure>` and `role="img"`; small icons are not counted.

Problems found while reading the code:

1. **The same story is told three times**: four steps on Home (`CaseJourney`), six steps on Home
   (`LandingSteps`), six steps again on How it works.
2. **The six capabilities are listed four times**: a tab panel on Home, two grids on Platform, and the
   guides on Help.
3. **The footer repeats four links** (Platform, How it works, Security, Help), because `SiteFooter.tsx`
   prints both `NAV_ITEMS` and `PUBLIC_FOOTER_LINKS`.
4. **The hero picture does not match its headline.** The words are about a rejected claim; the picture is
   a hospital bill.
5. **Security mixes two readers.** A family wants "what happens to my file?"; a reviewer wants
   "scrypt, N = 2^15". Both get the same 17 cards.

## 3. Verdict for each page

| Page | Needed as a page? | What happens |
|---|---|---|
| Platform | No | Becomes the "Which paper do you have?" picker on Home |
| Platform detail pages (6) | No | Essentials open inside the picker; limits and sources move to Help and privacy |
| How it works | No | Becomes the four-scene story on Home |
| Security | Not on its own | The data journey is drawn into the story; full detail moves to Help and privacy |
| Help | Yes, one support page | Becomes **Help and privacy**, which also takes Security and About |
| About | Not on its own | Becomes the last part of Help and privacy |
| My cases | **Yes** | It is the product, not an explanation: private, behind sign-in. It stays, and gets simpler |

```mermaid
flowchart LR
  subgraph now[Today: 12 public pages]
    H0[Home]; P[Platform]; PM[6 detail pages]; W[How it works]; S[Security]; A[About]; HP[Help]
  end
  subgraph next[Proposed: 2 public pages]
    H1[Home]; K[Help and privacy]
  end
  C[My cases, signed in]
  P --> H1
  PM --> H1
  W --> H1
  H0 --> H1
  S --> K
  A --> K
  HP --> K
  H1 --> C
```

The header goes from five links to two, **My cases** and **Help and privacy**, plus the existing language,
account and theme controls. The logo is the way home.

## 4. Approaches

| | Approach | For | Against |
|---|---|---|---|
| **A** | **A picture you step through.** One fixed frame; four buttons change the scene. A second frame does the same for the five papers. **Recommended.** | Least scrolling; works on a phone and by keyboard; reuses the tab pattern already in `ModuleOverview.tsx` | Four scenes and five small diagrams must be drawn |
| B | Scroll-driven film: the picture is pinned and scrolling plays it | Most cinematic | Adds scrolling, which is the complaint; awkward on phones and with reduced motion |
| C | Put the existing pages into tabs on Home | Quickest | The same text in a smaller box |

Two pages rather than one: the privacy detail needs its own address, because people link to it, print it
and check it before they upload. Hiding about 1,000 words of it in a pop-up over Home would make it harder
to find, not simpler.

## 5. The rule that keeps it simple

| Layer | What the person does | What they get | Limit |
|---|---|---|---|
| Glance | Looks | A picture and one line | 12 words a scene |
| Tap | Chooses a scene or a paper | A small diagram with labels | 40 words a panel |
| Read | Opens "Limits and sources" | Full text on Help and privacy | No limit |

Targets for Home, enforced by tests: **at most 350 visible words** (now 1,404), **4 desktop screens** (now
10.8) and **7 phone screens** (now 17.1).

## 6. Home, screen by screen

### Screen 1: the promise
- Headline, one sentence and one main button: "Upload your rejection letter". All kept from today.
- The secondary button becomes "I have a different paper" and moves to screen 3.
- **New picture:** a rejection letter, with the insurer's reason highlighted, turning into a drafted appeal
  letter with a calendar mark.
- Three icon labels of at most four words: File not kept. You consent first. Every finding explained.

### Screen 2: follow one letter
One frame and four buttons. A thin strip under the picture always shows **what is kept at this moment**, so
the privacy story is told by the same picture.

| Scene | Picture | "Kept" strip | Replaces |
|---|---|---|---|
| 1 Upload | A phone photographs the letter; the consent box is ticked | Case record, your choice | Stage 1, consent cards |
| 2 Read | Names covered by bars, facts lifted out as chips, the file dissolves. A dashed side path to "Groq, United States" is labelled "only with your consent, if AI reading is on" | Masked details. **Not the file** | Stage 2, Kadi, privacy cards |
| 3 Check | Chips land on a scale opposite a rule book. Three outcomes: ground found, need more facts, cannot check | Results | Stages 3 and 4, evidence section |
| 4 Act | A draft with an edit pencil, three stepping stones (insurer, Bima Bharosa, Ombudsman) and dates. A 90-day dial with a delete button | Drafts, until you delete or 90 days | Stages 5 and 6, control section |

It does not play by itself. The person taps a scene or "Next". Reduced motion shows the same scenes with no
movement.

### Screen 3: which paper do you have?
Five picture tiles named by the paper, not by the module. The rejection letter is first and largest, which
follows the roadmap decision to lead with claim rejection.

| Tile | Small diagram | Opens |
|---|---|---|
| Rejection letter | Letter → IRDAI rules → appeal and dates | BimaNyay |
| Hospital bill | Five made-up bill lines as bars against CGHS rates (today's worked example, kept) | BillNyay |
| Planned admission | Estimate and policy → checklist → pre-authorisation sheet | DaaviSetu |
| Prescription or medicine | Price paid as a bar against the NPPA ceiling | DawaCheck |
| No insurance | State and age → two scheme doors | SchemeSetu |

Each open tile has three parts: the diagram, one honest limit in a line, and two links ("Check mine",
"Limits and sources"). Figures come only from the existing made-up examples in `copy/modules.ts` and
`illustrativeBill.ts`, and stay labelled "Synthetic example".

### Screen 4: last doubts
Four closed questions (the ones used now), the main button again, and a link to Help and privacy.

### Leaves Home
Reference counts, languages, the eight evidence labels, the "six steps" strip and the reviewer note. All
move to Help and privacy. The reviewer link moves to the footer.

## 7. Help and privacy (`/help`)

A search box, then four sections with a jump bar. Each section opens with a picture; the text sits below it
in closed rows.

| Section | Picture | Text kept below |
|---|---|---|
| Ask (`#ask`) | None; search comes first | All 19 questions and the six "have ready" guides |
| Your data (`#privacy`) | Data map: your device → server memory → database → deleted; side path to Groq; time on each arrow | The nine-row data table; all eight limits, **visible, not collapsed**; 17 technical controls in one closed "For technical reviewers" table |
| Limits and sources (`#sources`) | Coverage bars (today's `ReferenceCoverage`) | Each check's limits, reference data and dates; the evidence label key |
| About (`#about`) | None | Why it exists, what it is not, licence, reviewer workspace |

## 8. My cases (`/app`)

- **Your cases come first** when you have any. Today they are below the upload box and the tool grid.
- **Upload becomes the paper picker** from Home, so the same five pictures work in both places and the
  "Standalone and case tools" grid goes.
- **Each case is a card with a ring** showing how much of its 90 days is left, from the start and expiry
  dates the API already returns, with the billed total and one "Open" button.
- **Not included:** a progress track (read → checked → letter → reply). The case list does not return that
  today, so it needs a small API change. It must not be faked in the interface.

## 9. Old addresses

Nobody should meet a dead link. Redirects go next to the existing ones in `next.config.ts`; the installed
Next.js supports `#` in a redirect target (checked in its source). Use temporary redirects until the
release, because browsers remember permanent ones.

| Old | New |
|---|---|
| `/platform` | `/#papers` |
| `/platform/billnyay`, `/daavisetu`, `/bimanyay`, `/schemesetu`, `/dawacheck` | `/#paper-<id>`, which opens that tile |
| `/platform/kadi`, `/how-it-works` | `/#story` |
| `/security` | `/help#privacy` |
| `/about` | `/help#about` |

## 10. What must not get lost

1. The Groq transfer to the United States is visible in scene 2, not only in Help.
2. "It checks and drafts; it does not decide your claim or promise any result" stays in the hero.
3. "Not compared" stays an equal outcome in every picture.
4. Made-up examples stay labelled, and the Hindi and Marathi machine-translation notice stays.
5. Every limitation published today stays published. A test compares the lists before and after.

**Not goals:** new checks, a new colour system, new fonts, video, auto-playing motion, phone app changes.

## 11. How it is built

| Part | Work |
|---|---|
| `components/landing/PictureTabs.tsx` | `ModuleOverview` made general: buttons, arrow keys, opens from the address `#`. The only new browser code |
| `components/landing/scenes/` | Four server-drawn scenes. Labels are real page text, so they translate and can be read aloud |
| `components/landing/papers/` | Five small diagrams, shared with My cases |
| `components/landing/LetterHero.tsx` | New hero picture; the bill picture moves to the bill tile |
| `components/public/figures/` | Data map; coverage bars moved from the landing folder |
| `copy/en.ts`, `copy/types.ts` | New `story` and `papers` text; `platform`, `howItWorks` and `security` text moved or cut |
| `publicRoutes.ts`, `nav.ts`, `shellCopy.ts`, `commands.ts`, `SiteFooter.tsx` | Two links; repeated footer list removed |
| `next.config.ts` | Redirects |
| `CaseDesk.tsx`, `deskCopy.ts`, `workspace.css` | Section 8 |
| `i18n/locales/hi.ts`, `mr.ts` | New lines, still marked as unreviewed machine translation |

**Budgets that already exist and still apply:** 170 KB of first-load JavaScript per route, main content
drawn within 2.0 s, layout shift under 0.1.

**Accessibility:** each scene has a text equivalent, buttons are at least 44 px, colour is never the only
signal, and everything works by keyboard and without motion.

## 12. Order of work

Three pull requests, so each can be checked and undone alone. Use a new worktree cut from `main`: the
current checkout holds unfinished bill-reading work.

```mermaid
flowchart LR
  M[Agree the look] --> P1[PR 1: Home] --> P2[PR 2: Help, header, redirects] --> P3[PR 3: My cases]
```

**PR 1, Home**
1. Write the failing tests: word limit, screen limit, required honest statements, one story only.
2. Build `PictureTabs`, then the four scenes, then the five paper diagrams.
3. Draw the new hero; remove the ten old sections.
4. Add Hindi and Marathi lines. The old pages still work at this point.

**PR 2, Help and privacy**
1. Write the failing tests: every current limit, question and control is still present; every old address lands.
2. Build the data map and the four sections.
3. Cut the header to two links, fix the footer, update the command palette.
4. Add the redirects, then delete the old pages and unused text and styles.

**PR 3, My cases**
1. Put cases first, reuse the paper picker, add the days-left ring.
2. Check signed in with no case, one case, several cases and an expiring case.

**Before each is called done:** lint, web tests, production build, JavaScript budget, Lighthouse, the
browser tests at desktop and phone sizes, the accessibility scan, light and dark, all three languages, and
a look at the running page.

**Tests that must change, because they pin the old pages:** `public_site.test.ts`, `shell.test.ts`,
`primitives.test.ts` and `tests/e2e/specs/public.spec.ts` (the only browser spec that names an old address).
`code_splitting.test.ts`, `i18n.test.ts` and `tokens_adoption.test.ts` also mention the old parts, so check them.

**Documents:** new ADR-052 (public site is two pages; replaces that part of
`docs/design/wave3-ux-architecture.md`), `docs/transformation/PAGE_INVENTORY.md`, `apps/web/README.md`,
`CHANGELOG.md`, `PROJECT_CONTEXT.md`.

## 13. Is it better? How we will know

- The measured targets in section 5 pass.
- **Five-person check.** Show Home for one minute to people who have not seen it, then ask: What does it do?
  What happens to your file? What would you press? The aim is four of five right on each. Record the misses.
  This can join the interviews already planned in the roadmap, and it is evidence for the report.

## 14. Risks

| Risk | Answer |
|---|---|
| Pictures hide an important caveat | Section 10, with tests |
| Pictures mean different things to different people | Every picture has a short label; five-person check |
| Fewer pages for search engines to find | Accepted: the site is not public yet, and all text stays in the page source |
| Hindi and Marathi labels are longer | Check both at 390 px before each merge |
| Clash with the bill-reading branch | Separate worktree; that branch has no changes in `apps/web` now |

## 15. Decisions to approve

1. **Two public pages:** Home, and Help and privacy.
2. **Approach A:** a picture you step through.
3. **My cases stays** and becomes simpler.
4. **Papers, not module names,** lead the picker; names such as BillNyay appear as small labels.
