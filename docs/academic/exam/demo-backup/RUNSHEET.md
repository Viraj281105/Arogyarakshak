# Exam-day demo run sheet (10 December 2026)

Rehearsed on 8 December 2026 on this laptop's Docker stack: two clean scripted runs (20 steps each)
of Scenarios A, D and E, then one recorded run. Synthetic data only. Scenarios B and C were checked
over HTTP by the smoke script, not walked in the browser.

Backup video: `ArogyaRakshak_demo_backup.webm` in this folder (3 min 46 s, 1280x720, no sound, opens
in Chrome or Edge). The captions and the dark "not recorded" screens were added by the recorder; they
are not part of the product.

## 1. Does demo mode need a key?

**Yes.** `docker-compose.demo.yml` refuses to start without `CLINICAL_GOVERNANCE_ADMIN_KEY`, and you
paste the same value into **Demo controls**. Make a new random one on the day. Keep it in the shell and
the clipboard only: never in `.env`, a file in the repository, a slide or chat. The commands below
never print it.

## 2. Start (20 minutes before, laptop screen NOT projected)

Start Docker Desktop. Use **Git Bash**, not PowerShell: PowerShell cannot set a variable to empty, so
it cannot switch off the Groq key that `.env` supplies.

```bash
cd /d/FinalYearProject/Arogyarakshak
export CLINICAL_GOVERNANCE_ADMIN_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(32))")
export MAIL_TRANSPORT=disabled GROQ_API_KEY=
docker compose -f docker-compose.yml -f docker-compose.observability.yml \
  -f docker-compose.stack.yml -f docker-compose.demo.yml up -d
```

No `--build`: the images are already built, and a build may need the network.

Check before touching any account. Expect `MAIL=disabled DEMO=true groq=unset`:

```bash
docker exec arogyarakshak-api-1 sh -c 'echo MAIL=$MAIL_TRANSPORT DEMO=$CLINICAL_DEMO_MODE; [ -n "$GROQ_API_KEY" ] && echo groq=set || echo groq=unset'
curl http://localhost:47101/health     # "status":"ok","groq_configured":false
```

If mail is not `disabled`, stop and run the commands again in the same window.

Reset the demo account and put its new password on the clipboard (it is not shown):

```bash
docker exec -i arogyarakshak-api-1 python - 2>/dev/null <<'EOF' | sed -n 's/^PW://p' | tr -d '\r\n' | clip
import asyncio
from app.background import get_background_session
from app.clinical.demo_account import provision_demo_account
from app.database import engine
async def main():
    async with get_background_session() as db:
        r = await provision_demo_account(db)
    await engine.dispose()
    print("PW:" + r["password"])
asyncio.run(main())
EOF
```

This makes any older `demo/.demo-credentials.json` stale.

### Prepare the browser (Chrome, always `localhost`, never `127.0.0.1`)

1. **Tab 1 (patient):** <http://localhost:47100/login>. Email `demo@arogyarakshak.in`, paste the password.
2. **Warm up OCR:** on the case desk upload `tests/e2e/fixtures/generated/appendix_bill_scan.jpg`,
   tick consent, **Read this document**. First read about 14 s, later ones about 8 s. Delete that case.
3. Back in Git Bash copy the operator key: `printf %s "$CLINICAL_GOVERNANCE_ADMIN_KEY" | clip`
4. **Tab 2 (operator):** <http://localhost:47100/app> → **Demo controls** → paste the key →
   **Reset demo** → OK. The one-time credentials appear.
   **Do not click anything else in this tab, reload it or open a case from it.** The credentials are
   lost as soon as the page changes.
5. **Tab 3 (reviewer):** <http://localhost:47100/review>.

Keep the key on hand for Tab 1: each time you load a scenario the key field is empty again. Copying a
credential in Tab 2 replaces the clipboard, so re-run the `printf ... | clip` line, or keep a Notepad
window off the projected screen with the key and close it without saving.

## 3. Click order (about 10 minutes with talking)

Software time is small: every step answered within about 3 s in rehearsal. The rest is your talking.

| # | Where | Click | Expect | Allow |
|---|---|---|---|---|
| 1 | Tab 1, `/app` | **What is simulated?**, then **Hide details** | DEMO MODE banner and the list | 1 min |
| 2 | Tab 1 | **Demo controls** → paste key → **Load Scenario A** | Case overview (not BillNyay) | 30 s |
| 3 | Tab 1 | **BillNyay** in the left menu → **Run the CGHS audit** | Billed ₹1,47,750; compared reference ₹50,050; above ₹46,750 | 1.5 min |
| 4 | Tab 1 | **Check clinical plausibility** | "Clinical review recommended" | 30 s |
| 5 | Tab 1 | Tick consent → **Request Clinical Review** → type or paste `REV-demo-cliniciana` → **Look up** → **Assign doctor: Dr. Demo Clinician A** | "waiting for them to accept". The assign boxes stay on screen; ignore them | 30 s |
| 6 | Tab 2 then 3 | Copy Clinician A **token** → paste → **Open workspace** → **Clinical statement** → conflict: *Independent* → **Accept review** → **Open shared evidence** → tick a few items → type statement and limitations → **Save draft** → wait for "Draft saved" → **Lock for finalization** → wait → tick confirmation → **Finalize and sign** | "Statement finalized" | 2 min |
| 7 | Tab 1 | **Refresh status** | Statement with **Human-authored** badge | 30 s |
| 8 | Tab 1 | **Draft an appeal letter** → **Download signed appeal PDF** | PDF with the doctor's words as an annexure. See the warning below | 30 s |
| 9 | Tab 1 | **Back to my cases** → **Demo controls** → key → **Load Scenario D** | Red **URGENT: Possible stroke warning signs (FAST)** | 45 s |
| 10 | Tab 1, optional | **BimaNyay**: policy `DEMO-POL-0042`, insurer `Demo Health Insurer`, tenure `3`, claimed and denied `250000`, diagnosis `Cerebral infarction`, any reason about non-disclosed hypertension → **Check the denial and draft appeals** | "More information needed" and Tier 1 to 3 drafts. This is correct, not a failure | 1.5 min |
| 11 | Tab 1 | **Back to my cases** → key → **Load Scenario E** → **DaaviSetu** → open **Hospital desk** → playbook ID (Tab 2, the **Copy** on the *Scenario E desk* row) and **institution credential** (Tab 2, second **Copy** on the *Scenario B desk* row) → **Check documentation readiness** | HbA1c and glucose found; renal function **not found**; items needing a doctor | 1 min |
| 12 | Tab 1 then 3 | Tick consent → **Ask a doctor to confirm** → `REV-demo-clinicianb` → **Look up** → **Assign**. Tab 3: reload, paste Clinician B token → **Confirm clinical facts** → accept → for **both** facts choose a decision, tick, **Record decision** | Two decisions recorded | 1.5 min |
| 13 | Tab 1 | Fill the two Hospital desk boxes again → **Check again** (**Check documentation readiness** after a reload) | "confirmed by a named reviewer"; renal report still not found | 30 s |
| 14 | Tab 1, optional | **Delete this case** → **Delete the case** | Case desk, case gone | 20 s |

Short on time: do 1 to 4, 9 and 11.

## 4. If a step fails: what to do and say

| Step | Do | Say |
|---|---|---|
| Stack will not start | Check Docker Desktop is running; run the `up` command again. After 2 minutes, play the video | "I will show a recording made on this laptop two days ago, on the same synthetic data." |
| Health or login fails | `docker compose -f docker-compose.yml -f docker-compose.observability.yml -f docker-compose.stack.yml -f docker-compose.demo.yml ps`; use `localhost` | "This runs locally; it is not hosted. Here is the recording." |
| DEMO banner or Demo controls disappear | Most likely the 120 requests per minute limit. **Wait 60 s, then reload.** Do not keep refreshing. If it was Tab 2, reset again (this deletes the scenario cases) | "The API limits requests per client; it will be back in a minute." |
| "Too many attempts" at sign-in | Wait 60 s (10 sign-in attempts per minute) | "Sign-in is rate limited on purpose." |
| Operator key refused or lost | Skip Demo controls. The demo account holds five ready cases, newest first: E, D, C, B, A from top to bottom. This works only if you have **not** pressed Reset | "These are the same synthetic documents, loaded earlier through the same pipeline." |
| Reviewer token "invalid" | A reset issued new ones. Copy again from Tab 2 | "Reviewer credentials are single-issue and rotate on reset." |
| Review steps go wrong (6 or 12) | Skip; show the video from 1:30 (A) or 3:10 (E) | "The point is that the software never writes the doctor's opinion." |
| Safety banner missing | Reload Tab 1 once; otherwise reset and load D again | "It is a keyword floor, not a clinical assessment." |
| Playbook rejected | Check without the two boxes: the generic checklist still works, without the HbA1c items | "Without the hospital desk's private checklist, only common documents are checked." |
| Upload or OCR slow or failing | Do not wait beyond 30 s; use a scenario case | "OCR runs on the CPU of this laptop." |

## 5. Questions the screens may raise (answer plainly)

- **Appeal letter badge "Automated check suggests revision".** "Without the language model the letter is
  a fixed template. Our own check marks it as not grounded in this case and shows that."
  Do **not** read the letter aloud: it speaks of a rejected claim and medical necessity, which does not
  fit Scenario A's bill dispute.
- **"Please confirm possible duplicates: Cholecystectomy / Appendectomy" on A's overview.** "Similar
  spelling, different operations. Nothing is merged without a person." Click **Different — keep both**
  if you click it at all.
- **Overview shows "consistent" for procedure and diagnosis, BillNyay says review recommended.** "Two
  different checks: the first only finds one procedure that fits the code; the second looks at every
  billed intervention."
- **₹46,750 and ₹78,800 on the audit page.** The first is the difference above the reference; the second
  is the full amount billed on the lines above the reference (₹1,800 + ₹12,000 + ₹65,000).
- **Footer says "CGHS OM 2024 Tariffs", the audit says 13 October 2025.** The audit uses the October 2025
  rates; the footer text is out of date.
- **"Signed" PDF.** It carries an integrity hash, not a digital signature certificate.

## 6. Afterwards

Open a fresh PowerShell window (without the variables above) and run `.\scripts\stack.ps1 up`. This
restores your normal settings from `.env`, including email if it is configured there.
