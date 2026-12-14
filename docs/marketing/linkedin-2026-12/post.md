# LinkedIn post draft: five months of ArogyaRakshak (DRAFT, not posted)

Status: draft for the maintainer to edit and post personally. Nothing has been published.
Date drafted: 2026-12-12. Every number below is traced to a file in the repo (see "Fact check").

Note on the timeline: the first commit is dated 2026-07-14, so this is **five months**, not six.
The draft says "five months" on purpose.

## Images (post in this order, as a multi-image post or a PDF carousel)

1. `1-cover.png`: "Five months in. One problem, not five."
2. `2-one-focus.png`: five tools to one focus
3. `3-demo.png`: real screenshot of the demo build (synthetic bill)
4. `4-denial-check.png`: real screenshot of the denial check (synthetic case)
5. `5-ask.png`: what I need next

All 1200 x 627 px. Sources are in `src/` (HTML cards plus the two real screenshots), so they can be edited.
Screenshots show the demo build with synthetic data and say so on the image.

## Post text (about 230 words)

Five months ago I started ArogyaRakshak as a final-year engineering project: tools to help people in India understand hospital bills, insurance, schemes and medicine prices.

Here is the honest update.

What exists: a working demo in English, Hindi and Marathi, two tagged releases (v1.0.0 and v1.1.0), and a full automated test run of 2,990 tests passing in our last audit on 11 December. That audit also found real bugs, and we fixed them. One example: we were counting the Insurance Ombudsman's one-year deadline from the wrong date, which could tell someone they had more time than they did.

What I learned: our own strategy review concluded that five tools for patients is not a product. Free government services already cover much of it. The need I could not find a free answer for is what to do after a health insurance claim is rejected or part-paid. So we are narrowing to that, and adding no new features until we have talked to the people who live it.

What this is not: it is a demo on synthetic data. No real users yet. The Hindi and Marathi text is machine translated. The denial rules have not been reviewed by an insurance lawyer.

What I need:
- Had a health claim rejected or part-paid in the last two years? I would like a 20-minute chat. No health details needed.
- Claim consultant, broker or insurance lawyer? Please look over our rules.
- Native Hindi or Marathi speaker? Help me check the translations.

Comment or message me.

#HealthInsurance #India #BuildInPublic #HealthTech #FinalYearProject

## Optional additions (your call)

- Add one line naming the college and the team of five if you want to credit them:
  "Built with a team of five at PES Modern College of Engineering, Pune." (from `PROJECT_CONTEXT.md`, section 1.)
  Tag teammates only with their consent.
- Add the repository link only if the repository is public. I did not check its visibility.

## Fact check (claim, then where it comes from)

| Claim | Source |
|---|---|
| Started about five months ago | First commit 2026-07-14 (`git log --reverse`) |
| Demo in English, Hindi, Marathi | `PROJECT_CONTEXT.md` section 1 and the landing screenshot |
| Tags v1.0.0 and v1.1.0 | `git tag --list` |
| 2,990 tests passed, 9 skipped, 0 failed | `docs/evaluation/audit-2026-12-11/README.md` (whole-repo pytest on the audit baseline, 2026-12-11) |
| Audit found and fixed bugs, Ombudsman deadline example | `CHANGELOG.md`, 1.1.0 "Fixed" section (Rule 14(3)(b), Insurance Ombudsman Rules 2017) |
| Strategy review: not viable as a consumer business; free services cover much of it; the unmet need is claim rejection | `docs/planning/roadmap-2026-12.md`, "Why this plan" |
| No new features until user research | Same file, "Rule for this period" |
| Synthetic data, no real users | `CHANGELOG.md` 1.0.0 and 1.1.0 preambles; `docs/validation/pilot-plan.md` gate |
| Hindi and Marathi machine translated, unreviewed | `CHANGELOG.md` 1.1.0, "Changed" |
| Denial rules not reviewed by an insurance lawyer | Visible in the screenshot itself; `CHANGELOG.md` |

Re-check before posting: the 2,990 figure is the 11 December audit run. If you re-run the suite and the number
has changed, update it or drop the number.

## Things deliberately left out

- Accuracy or "savings" figures: every metric is measured on synthetic or team-written data.
- The product name as a brand launch: "LIC's Arogya Rakshak" exists. This is a project update, not a launch,
  and the roadmap (step 5) says to take legal advice on the name before incorporating or filing a trademark.
- Grants, the fellowship and the exam: not needed for this audience, and nothing is awarded or published yet.
