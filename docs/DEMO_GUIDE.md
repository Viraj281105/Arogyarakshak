# Demo guide

For showing the product with **synthetic data only**. Never run demo mode on a server that holds a
real person's documents. A scripted judge walkthrough is in [JUDGE_DEMO.md](JUDGE_DEMO.md).

## The demo account

| | |
|---|---|
| Name | Aarav Sharma (invented person) |
| Email | `demo@arogyarakshak.in` (identifier only; no mail is sent to it) |
| Password | Generated on your machine each time you run the script. Not stored in the repository. |
| Data | Five synthetic cases from `demo/documents/`, with a few tracked actions marked `DEMO:` |

The account exists only when `CLINICAL_DEMO_MODE=true`. That setting is refused with
`APP_ENV=production`; outside demo mode the address cannot sign in or keep a session, and nobody can
register it.

## Set up

All commands from the repository root. Start PostgreSQL and the API with demo mode on:

```powershell
$env:CLINICAL_DEMO_MODE="true"; docker-compose up --build
```

Running the API without Docker (set `DATABASE_URL` to your local database first):

```powershell
$env:CLINICAL_DEMO_MODE="true"; $env:PYTHONPATH="apps/api"; cd apps/api; uvicorn app.main:app --port 47101
```

Create or reset the account, from a second terminal with the same `DATABASE_URL`:

```powershell
$env:CLINICAL_DEMO_MODE="true"; python scripts/demo_account.py --save
```

The password is printed once and, with `--save`, written to `demo/.demo-credentials.json`
(git-ignored). Delete that file after the demonstration. Each run rotates the password, erases the
demo account's cases and loads them again.

Start the web app:

```powershell
npm --prefix apps/web run dev
```

Open `http://localhost:47100/login`. Use `localhost` for both web and API: `127.0.0.1` is a
different site to the sign-in cookie. Over plain HTTP, Chrome accepts the Secure cookie on
`localhost`; if your browser does not, set `SESSION_COOKIE_SECURE=false` for local use only.

## A claim-rejection walk (about five minutes)

The flow the project leads with. Synthetic letter: `demo/documents/D_insurance_denial_letter.txt`. Do not use a real letter on a demo machine.

1. Sign in, open **BimaNyay** (`/app/case/bimanyay`). Choose *Read my letter* and pick the synthetic letter. Say that the file is read and discarded.
2. **Check what we read.** The reader finds the policy number (`DEMO-POL-0042`), the claim number (`DEMO-D-7788`) and the stated reason, each with the words it came from. It does **not** find the insurer's name, the letter date, the amounts or the clause: those show "not found" and you type them. Tick or correct each row, then *Use these*. Point out that nothing was filled in for you.
3. Fill what is still blank with invented values (insurer name, tenure, claimed and denied amounts, diagnosis, the date you sent your complaint). Choose *Does the letter allege fraud?* and *Does it point to specific policy terms?* as the letter says (it names an exclusion clause but no clause number). Press *Check the denial and draft appeals*.
4. Read the result. Say what each outcome means, that "no ground found" is never "the decision is right", and that a clause the app cannot read is never answered "no ground". Show the **documents that may help** list and who can supply each.
5. Show **What to do today** (one step and its date) and the deadlines. Add a reply date to show the one-year limit counting from it. Switch to हिंदी and say the text is machine-written.
6. Press *Add deadlines to my calendar*: the file has generic titles and no health or insurer detail.
7. Open **The insurer replied? Write a follow-up**. Choose "gave a different reason", change the reason to one alleging fraud and say *yes* to fraud. Show the letter dropping the moratorium point instead of repeating it.
8. On a phone build (not the web demo): *Remind me before each deadline*, and **Your progress** to record that you sent the appeal.

What this demo does **not** show: a reminder arriving on a real phone (checked by hand only), a scanned photo read by OCR (needs the OCR engine), and anything on a held-out letter.

## A ten-minute walk

1. **Public site.** The promise, how it works, privacy. Switch to हिंदी or मराठी and say that these
   are machine translations awaiting review.
2. **Sign-in is required.** Open `/app/case` signed out and show the redirect.
3. **Case desk.** The five synthetic cases.
4. **Bill audit (case A).** Findings by group, why each matters, the reference row behind a figure,
   the draft clarification request.
5. **Track it.** Show the recorded response and say it is the person's own record.
6. **Documentation readiness (case B or E).** Missing items; it ends at "package ready" and submits
   nothing.
7. **Uncertain handwriting (case C)** and **safety escalation (case D).** Reviewer work is at
   `/review`.
8. **Delete** a case and show that everything derived from it is gone.

## Say plainly

- Reference data is a small curated subset (selected CGHS rows of October 2025, 11 NPPA formulations at the April 2026 ceilings).
- Without a Groq key, extraction uses local rules and appeal letters come from a template.
- Nothing is sent to a hospital or insurer. No outcome is predicted.
- Email delivery is off unless Gmail is configured.

## Check the demo before presenting

The API needs `CLINICAL_DEMO_MODE=true` and a `CLINICAL_GOVERNANCE_ADMIN_KEY`; pass the same key
to the script. It calls the demo reset, so run it **before** creating the demo account.

```powershell
python scripts/demo_runtime_smoke.py --api http://localhost:47101 --admin-key $env:CLINICAL_GOVERNANCE_ADMIN_KEY
```

## Clean up

Delete `demo/.demo-credentials.json`, set `CLINICAL_DEMO_MODE=false`, and drop the demo database.
