# User interview guide: rejected and part-paid health insurance claims

**Status, 2026-12-11:** ready to use, not started. This is step 3 of the December roadmap
(`docs/planning/roadmap-2026-12.md`) and stage 0 of the business strategy
(`docs/business/BUSINESS_STRATEGY_2026-11-25.md`, section 12).

**Goal:** find out what people actually did when a health insurance claim was rejected or part-paid,
what they did not know, and what help they paid for, **before** writing more code.

**Rule:** learn what happened, do not pitch. The app is not shown until the last five minutes, and
only if the person has time.

## 1. Who to interview

| Group | How many | Who qualifies |
|---|---|---|
| Policyholders | 15 to 20 | Had a health insurance claim rejected or part-paid in the last two years, as the policyholder or as the family member who handled it. Any kind of cover: individual, employer group or government scheme |
| Helpers | 3 to 5 | Claim consultants, insurance agents or brokers, consumer-organisation volunteers, hospital insurance-desk staff |

Aim for a mix: individual and group policies, cashless and reimbursement claims, at least a few
who went beyond the insurer (Bima Bharosa, Ombudsman, consumer forum), and at least a few
interviews in Hindi or Marathi.

**Do not interview** anyone under 18, anyone in the middle of a medical emergency, or anyone who
would feel unable to say no (for example a patient of a team member's family doctor).

### Screening questions (ask before booking)

1. In the last two years, was a health insurance claim for you or your family rejected, or paid
   less than you claimed?
2. Were you the person who dealt with the insurer or hospital about it?
3. Would you be willing to talk about it for about 30 minutes? You will not need any documents.

Book only if the answers to 1 and 2 are yes.

### Where to find people

Start with the team's own families, neighbours and relatives' contacts, then ask each person who
else they know (one or two referrals each). Helpers can be found through the college's alumni,
local insurance agents and consumer groups. Do not post in patient support groups without the
group admin's permission, and never contact anyone found through a public complaint or review
site.

## 2. Before each interview

- Two people from the team: one asks, one takes notes.
- In person or by phone or video. About 30 minutes; never more than 45.
- Use the person's preferred language.
- Have the consent script (`consent-script.md`) and the notes template (`notes-template.md`) ready.
- **Do not record audio.** Written notes only.
- Give each person a code (P01, P02 for policyholders; H01, H02 for helpers). The notes use the
  code, never the name.

## 3. Policyholder interview

Read the consent script first. If the person does not agree, thank them and stop.

The questions are prompts, not a script. Follow the story; skip what has already been answered.

### Warm-up (2 minutes)

- What kind of health cover did you have at the time: your own policy, through work, or a
  government scheme?
- *(Do not ask the insurer's name, policy number or diagnosis.)*

### The story (10 minutes)

- Take me back to when you first heard the claim would not be paid in full. How did you find out?
- What did the letter or message say was the reason, in your own words?
- What did you do next? And after that?
- Roughly how long did the whole thing take, from the hospital bill to the end?
- Where did it end up: paid in full, partly paid, still open, or did you give up?

### What they knew and did not know (8 minutes)

- When you read the reason, did you think it was fair? Why?
- Did you know whether the insurer was allowed to refuse for that reason? How did you find out?
- Did you know where you could complain after the insurer, for example Bima Bharosa or the
  Insurance Ombudsman? When did you learn about them?
- Did you know of any time limit for complaining?
- Which documents did you have to collect or send? Was anything asked for that you did not have?
- What was the hardest part?

### Help they looked for (5 minutes)

- Did anyone help you: the hospital desk, an agent, your HR, a consultant, a lawyer, family,
  the internet?
- What did that help cost, in money or in time off work?
- What did they do that you could not have done yourself?
- If you went to the internet or an app, what did you use, and what happened?

### Looking back (3 minutes)

- If this happened again tomorrow, what would you do differently?
- What would you have wanted someone to tell you on day one?

### Only if time allows (2 minutes)

- Describe the tool in one sentence: "We are building a tool that reads a rejection letter, checks
  the reason against the insurance regulator's rules and helps draft a complaint."
- Would that have changed anything in your case? What would have made you trust it, or not?
- Would you have paid for that? Do not suggest a price; note what they say.

### Close

- Is there anything I should have asked but did not?
- Do you know anyone else this happened to who might talk to us?
- Thank them. Remind them how to withdraw (from the consent script).

## 4. Helper interview (consultants, agents, desk staff)

Same consent script, helper version.

- What kinds of rejected or part-paid claims come to you most often?
- Walk me through the last one you handled, step by step.
- What do clients usually not know when they come to you?
- What takes you the most time? What do you check first?
- How do you decide whether a case is worth fighting?
- How do you charge for this work, roughly?
- Which forum works best for which kind of case, in your experience?
- What tools, templates or sources do you use today?
- Where does a client most often go wrong on their own?
- *(Only if time allows, describe the tool in one sentence as above.)* Where would something like
  that help you, and where would it get in your way? What would you need to see before you trusted it?

## 5. Things the interviewer must not do

- **Do not give advice on their claim.** If a person asks for help with a claim that is still open,
  say you cannot advise, and point them to the insurer's grievance officer, Bima Bharosa
  (bimabharosa.irdai.gov.in) and the Insurance Ombudsman, as listed on policyholder.gov.in.
  IRDAI has warned about a fake Bima Bharosa site (igmsirdai.online), so give the exact address.
- Do not promise that the tool will help them, or offer to run their case through it.
- Do not ask for or accept documents, photos of letters, policy numbers or claim numbers.
- Do not write down the diagnosis, treatment or hospital name. If the person mentions them, write
  only the category (for example "planned surgery", "pre-existing condition given as reason").
- Do not ask leading questions ("Wouldn't it have helped if...?"). Ask what happened.
- Stop if the person becomes distressed, and offer to end or pause.

## 6. After each interview

- Fill in the notes template within 24 hours, while you remember.
- Store notes **only** in the team's private shared folder, never in this repository, chat groups
  or personal email. This repository is public.
- If the person withdraws, delete their notes and record only "P07 withdrew" in the tracker.
- Delete everything that identifies anyone (contact list, booking messages) when the study ends,
  and no later than 31 May 2027.

## 7. Reading the results

After every 5 interviews, the team meets for 30 minutes and updates the tracker in
`notes-template.md`, section 3.

The roadmap's test, after all interviews:

- **Pass:** most policyholders describe not knowing the grounds, the documents or the deadlines,
  and these are gaps the tool covers.
- **Stop or change:** most already got this help free (from HR, a broker or the hospital) and were
  satisfied, or what they lacked is something the tool does not do.

Write the result in a short summary (counts and patterns, no stories about individuals) and decide
together whether to go on to the pilot gate (roadmap step 4).

## 8. Before starting

- Ask the project guide whether the college requires ethics approval for interviews with adults
  about their experiences. If it does, get it before the first interview.
- Viraj Jadhao holds the private notes folder and the contact list, and receives withdrawal
  requests at viraj.jadhao28@gmail.com.
- Have one native speaker check the Hindi and Marathi consent text before it is used.
