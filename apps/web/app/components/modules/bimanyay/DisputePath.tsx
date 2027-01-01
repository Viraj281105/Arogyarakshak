"use client";

import React, { useId, useState } from "react";
import { Language, translations } from "../../../translations";
import { useT } from "../../../i18n/useT";
import { msg } from "../../../i18n/format";
import { useApi, caseAuthHeaders } from "../../../hooks/useApi";
import { StatePanel } from "../../clinical/StatePanel";
import { printPage, type LetterStep } from "../../../lib/letterExport";
import { disputeFacts, factValue, followUpBase, type AppealFacts, type ClaimFact, type ClaimFactInput } from "../../../shared/api-client";
import { STATES } from "../schemesetu/states";
import { LetterActions } from "./LetterActions";
import { RejectionQuestions, RejectionTypeOptions } from "./RejectionQuestions";
import { formatDate, localToday } from "./SlaTimeline";
import { decided, disputeBody, disputeGap, printableHearing, sameAnswers, startForm, type Answer, type DisputeForm, type DisputeGap, type DisputePlan, type Question } from "./dispute";

const ANSWERS: { id: Answer; label: string }[] = [
  { id: "NOTHING_YET", label: msg("No answer yet") },
  { id: "REFUSED", label: msg("It still refuses the claim") },
  { id: "PART_PAID", label: msg("It paid part of the claim") },
  { id: "ASKED_FOR_PAPERS", label: msg("It asked for papers") },
  { id: "PAID", label: msg("It paid everything") },
];

const GAP: Record<DisputeGap, string> = {
  SENT: msg("Enter the date you sent your complaint. The insurer's answer counts as an answer to it."),
  SENT_LATER: msg("The date of your complaint is in the future. Enter it once you have sent the complaint."),
  ANSWERED: msg("Enter the date you received the insurer's answer."),
  ANSWER_LATER: msg("The date of the insurer's answer is in the future. Check it."),
  ANSWER_TOO_EARLY: msg("The insurer's answer is dated before your complaint. Its first letter is not an answer to your complaint."),
  AMOUNT: msg("Enter the amount as a number, for example 125000."),
  REASON: msg("Type the insurer's new reason, in the insurer's own words."),
  FIRST_FRAUD: msg("Say whether the insurer's first letter alleged fraud too, so the letter does not call it new when it is not."),
};

const QUESTION: Record<Exclude<Question, "complaint_sent_on">, { field: "reason" | "court" | "repayment" | "state"; ask: string; options: [string, string][] }> = {
  new_reason: { field: "reason", ask: msg("Did the insurer give a new reason?"), options: [["same", msg("No, it is the same reason")], ["new", msg("Yes, a new reason")]] },
  repayment_claim_sent: { field: "repayment", ask: msg("Did you send a claim for repayment?"), options: [["yes", msg("Yes")], ["no", msg("No")]] },
  court_case: { field: "court", ask: msg("Is the same matter with a court, consumer commission or arbitrator, or was it decided there?"), options: [["yes", msg("Yes")], ["no", msg("No")]] },
  state: { field: "state", ask: msg("Which state or union territory do you live in?"), options: STATES.map((s): [string, string] => [s, s]) },
};
const LATER = ["repayment_claim_sent", "court_case", "state"] as const;

const LETTER: Record<DisputePlan["letters"] extends (infer L)[] | undefined ? (L extends { kind: infer K } ? K & string : never) : never, { title: string; step: LetterStep }> = {
  COMPLAINT: { title: msg("Your complaint to the insurer"), step: "gro" },
  BIMA_BHAROSA: { title: msg("Text for the Bima Bharosa portal"), step: "bimabharosa" },
  INSURER_REPLY: { title: msg("Your letter to the insurer"), step: "reply" },
  OMBUDSMAN_STATEMENT: { title: msg("Your statement for the Insurance Ombudsman"), step: "ombudsman" },
};

const CONDITION: Record<string, { label: string; badge: string }> = {
  met: { label: msg("Met"), badge: "badge-success" },
  not_met: { label: msg("Not met"), badge: "badge-danger" },
  unknown: { label: msg("Your answer is missing"), badge: "badge-warning" },
  note: { label: msg("Please note"), badge: "badge-info" },
};

interface Props {
  /** The facts saved with the case, with the values they replaced (ADR-041). */
  saved: ClaimFact[];
  /** The facts checked on this visit, or null when the person came back for the insurer's answer. */
  checkedNow: AppealFacts | null;
  /** The complaint date from the form above, when the person gave one. */
  sentOn: string;
  /** Keeps what was said here and is asked elsewhere too (ADR-084). Called only with facts that are new. */
  onKeep: (facts: ClaimFactInput[]) => void;
  currentLang: Language;
  caseToken?: string;
}

/** After the first complaint: one next step, its letters and papers, the Ombudsman's conditions and office, and hearing notes (ADR-076). */
export function DisputePath({ saved, checkedNow, sentOn, onKeep, currentLang, caseToken }: Props) {
  const tr = useT();
  const id = useId();
  const api = useApi<DisputePlan>();
  const [open, setOpen] = useState(false);
  const [shown, setShown] = useState<{ plan: DisputePlan; lang: Language; answers: DisputeForm } | null>(null);
  const [gap, setGap] = useState<DisputeGap | null>(null);
  const [printBlocked, setPrintBlocked] = useState(false);
  const [said, setForm] = useState<DisputeForm | null>(() => {
    const sent = sentOn > localToday() ? "" : sentOn; // the form above also takes a day still to come
    const start = followUpBase(saved, checkedNow, sent);
    return start && startForm(start.earlier, start.current, sent);
  });
  const form = said && { ...said, state: said.state || factValue(saved, "home_state") || "" };
  const base = form && followUpBase(saved, checkedNow, form.sentOn);
  if (!form || !base) return null;

  // A changed answer hides the plan, also one that arrives after the change; ticked papers only change what the letters list.
  const plan = shown?.lang === currentLang && sameAnswers(shown.answers, form) ? shown.plan : null;
  const set = <K extends keyof DisputeForm>(key: K, value: DisputeForm[K]) => {
    setForm({ ...form, [key]: value });
    setGap(null);
  };
  const again = decided(form.answer);
  const isNew = again && form.reason === "new";

  const ask = async (now: DisputeForm) => {
    const from = followUpBase(saved, checkedNow, now.sentOn);
    if (!from) return;
    const missing = disputeGap(from, now, localToday());
    setGap(missing);
    if (missing) return;
    // The plan in view stays, marked as busy, until the one for these answers is here.
    setShown((old) => old && { ...old, answers: now });
    const told = disputeFacts(saved, now, localToday());
    if (told.length > 0) onKeep(told);
    const result = await api.execute(`/api/v1/bimanyay/dispute?language=${currentLang}`, { headers: caseAuthHeaders(caseToken), body: disputeBody(from, now) });
    setShown(result && { plan: result, lang: currentLang, answers: now });
  };
  /** An answer to a question goes into the form and asks for the plan again. */
  const reply = (key: (typeof QUESTION)[keyof typeof QUESTION]["field"], value: string) => {
    const now = { ...form, [key]: value } as DisputeForm;
    setForm(now);
    void ask(now);
  };

  const field = (name: string, label: string, control: (id: string) => React.ReactNode) => (
    <div className="ds-field">
      <label className="input-label" htmlFor={`${id}-${name}`}>{label}</label>
      {control(`${id}-${name}`)}
    </div>
  );
  const day = (name: "sentOn" | "answerOn" | "letterDate" | "wantedBy", label: string) =>
    field(name, label, (fid) => <input id={fid} type="date" className="input-field" value={form[name]} onChange={(e) => set(name, e.target.value)} />);
  const yesNo = (name: "fraud" | "fraudFirst" | "clause", label: string) =>
    field(name, label, (fid) => (
      <select id={fid} className="select-field" value={form[name]} onChange={(e) => set(name, e.target.value)}>
        <option value="unknown">{tr("Not sure")}</option>
        <option value="yes">{tr("Yes")}</option>
        <option value="no">{tr("No")}</option>
      </select>
    ));
  const question = (key: keyof typeof QUESTION) => {
    const { field: name, ask: label, options } = QUESTION[key];
    return field(`ask-${key}`, tr(label), (fid) => (
      <select id={fid} className="select-field" value={form[name]} disabled={api.loading} onChange={(e) => reply(name, e.target.value)}>
        <option value="" disabled>{tr("Choose an answer")}</option>
        {options.map(([value, name]) => <option key={value} value={value}>{tr(name)}</option>)}
      </select>
    ));
  };

  const next = plan?.questions?.[0];
  const given = LATER.filter((key) => key !== next && form[QUESTION[key].field] !== "" && (key !== "repayment_claim_sent" || base.earlier.denial_category === "CASHLESS_REFUSED"));
  const papersChanged = plan !== null && plan.papers.some((p) => p.held !== form.held.includes(p.key));
  const hearing = plan?.hearing;

  return (
    <section className="case-panel bn-card" aria-labelledby={`${id}-title`}>
      <div className="case-panel-head">
        <h3 id={`${id}-title`}>{tr("After your complaint: the next step")}</h3>
      </div>
      <p className="bn-fine">{tr("Tell us what the insurer answered. You get one next step, the letter for it, the papers to attach, and what the Insurance Ombudsman needs. The day of your complaint, your state and your answer about repayment are kept with your case; the other answers are not.")}</p>
      {!open ? (
        <button type="button" className="btn btn-secondary" onClick={() => setOpen(true)} aria-expanded={false}>{tr("Show my next step")}</button>
      ) : (
        <>
          <div className="ds-grid">
            {day("sentOn", tr("Date you sent your complaint to the insurer"))}
            {field("answer", tr("What did the insurer answer?"), (fid) => (
              <select id={fid} className="select-field" value={form.answer} onChange={(e) => set("answer", e.target.value as Answer)}>
                {ANSWERS.map((a) => <option key={a.id} value={a.id}>{tr(a.label)}</option>)}
              </select>
            ))}
            {form.answer !== "NOTHING_YET" && day("answerOn", tr("Date you received the answer"))}
            {again && field("denied", tr("Amount still refused or deducted (₹)"), (fid) => (
              <input id={fid} type="text" inputMode="decimal" className="input-field" value={form.denied} onChange={(e) => set("denied", e.target.value)} />
            ))}
            {again && field("reason", tr("Did the insurer give a new reason?"), (fid) => (
              <select id={fid} className="select-field" value={form.reason} onChange={(e) => set("reason", e.target.value as DisputeForm["reason"])}>
                <option value="">{tr("Not sure")}</option>
                {QUESTION.new_reason.options.map(([value, name]) => <option key={value} value={value}>{tr(name)}</option>)}
              </select>
            ))}
            {again && day("letterDate", tr("Date on the insurer's newest letter (optional)"))}
            {form.answer === "ASKED_FOR_PAPERS" && day("wantedBy", tr("Date by which it wants them (optional)"))}
          </div>
          {form.answer === "ASKED_FOR_PAPERS" && field("papers", tr("Papers it asked for, one on each line"), (fid) => (
            <textarea id={fid} className="textarea-field" rows={3} value={form.papers} onChange={(e) => set("papers", e.target.value)} />
          ))}
          {isNew && (
            <>
              {field("text", tr("The new reason, in the insurer's own words"), (fid) => (
                <textarea id={fid} className="textarea-field" rows={3} value={form.reasonText} onChange={(e) => set("reasonText", e.target.value)} />
              ))}
              <div className="ds-grid">
                {field("category", translations[currentLang].modules.bimanyay.denialCategory, (fid) => (
                  <select id={fid} className="select-field" value={form.category} onChange={(e) => set("category", e.target.value)}>
                    <RejectionTypeOptions />
                  </select>
                ))}
                {yesNo("fraud", tr("Does the newest letter allege fraud?"))}
                {yesNo("clause", tr("Does it point to specific policy terms?"))}
                {base.fromSaved && form.fraud === "yes" && yesNo("fraudFirst", tr("Did the insurer's first letter allege fraud too?"))}
              </div>
              <RejectionQuestions idPrefix={`${id}-type`} type={form.category} answers={form.rejection} onChange={(rejection) => set("rejection", rejection)} />
            </>
          )}
          <div className="ds-form-actions">
            <button type="button" className="btn btn-primary" onClick={() => void ask(form)} disabled={api.loading}>
              {api.loading ? tr("Working it out…") : tr("Show the next step")}
            </button>
          </div>
          {gap && <StatePanel kind="warning">{tr(GAP[gap])}</StatePanel>}
        </>
      )}
      {api.error && <StatePanel kind="error">{tr("Could not work out the next step: {error}", { error: api.error })}</StatePanel>}
      {open && plan && (
        <div className="bm-draft" aria-live="polite" aria-busy={api.loading}>
          <div className="bn-notice is-guidance">
            <h4>{tr("Next step: {step}", { step: plan.step.title })}</h4>
            <p>{plan.step.why}</p>
            {plan.step.on && plan.step.on_means && <p><strong>{plan.step.on_means}: <time dateTime={plan.step.on}>{formatDate(plan.step.on, currentLang)}</time></strong></p>}
          </div>

          {plan.new_reason && (
            <>
              <h4 className="bm-subhead">{tr("Two reasons, kept apart")}</h4>
              <p>{tr("First letter: {reason}", { reason: plan.new_reason.first })}</p>
              <p>{tr("Newest letter: {reason}", { reason: plan.new_reason.now })}</p>
              {(plan.new_reason.looks_like ?? []).length > 0 && <p className="bn-fine">{tr("The new words read like: {types}. Check the type you chose.", { types: (plan.new_reason.looks_like ?? []).join(", ") })}</p>}
            </>
          )}
          {next === "complaint_sent_on" && <p>{tr("Once the complaint is sent, enter its date above and come back here.")}</p>}
          {next && next !== "complaint_sent_on" && question(next)}
          {given.length > 0 && <div className="ds-grid">{given.map((key) => <React.Fragment key={key}>{question(key)}</React.Fragment>)}</div>}

          {plan.papers.length > 0 && (
            <>
              <h4 className="bm-subhead">{tr("Papers for this step, in this order")}</h4>
              <p className="bn-fine">{tr("Tick what you have. Only ticked papers are named as enclosed in a letter.")}</p>
              <ul className="bm-violations">
                {plan.papers.map((p) => (
                  <li key={p.key} className="bm-violation">
                    <label>
                      <input
                        type="checkbox"
                        className="consent-checkbox"
                        checked={form.held.includes(p.key)}
                        onChange={(e) => set("held", e.target.checked ? [...form.held, p.key] : form.held.filter((key) => key !== p.key))}
                      />{" "}
                      {p.what}
                    </label>
                    {!form.held.includes(p.key) && <p className="bn-fine">{tr("Who can give you this: {who}", { who: p.from_whom })}. {p.how_to_get}</p>}
                  </li>
                ))}
              </ul>
              {papersChanged && (
                <div className="ds-form-actions">
                  <button type="button" className="btn btn-secondary" disabled={api.loading} onClick={() => void ask(form)}>{tr("Update the letters with these papers")}</button>
                </div>
              )}
            </>
          )}

          {(plan.changes ?? []).length > 0 && (
            <>
              <h4 className="bm-subhead">{tr("What changed since your first appeal")}</h4>
              <ul>{(plan.changes ?? []).map((c) => <li key={c}>{c}</li>)}</ul>
            </>
          )}
          {(plan.no_longer_relied_on ?? []).length > 0 && (
            <>
              <h4 className="bm-subhead">{tr("Points from your first appeal that the letter drops")}</h4>
              <p className="bn-fine">{tr("The facts you now have do not support these, so the letter does not repeat them.")}</p>
              <ul>{(plan.no_longer_relied_on ?? []).map((c) => <li key={c}>{c}</li>)}</ul>
            </>
          )}

          {(plan.letters ?? []).map((letter) => (
            <React.Fragment key={letter.kind}>
              <h4 className="bm-subhead">{tr(LETTER[letter.kind].title)}</h4>
              <LetterActions letter={letter.text} step={LETTER[letter.kind].step} currentLang={currentLang} />
            </React.Fragment>
          ))}
          {(plan.letters ?? []).length > 0 && <p className="bn-fine">{tr("Fill in the parts in square brackets yourself.")} {tr("Drafted by software from what you entered. Review and edit before sending; this is not legal advice.")}</p>}

          <h4 className="bm-subhead">{tr("Can the Insurance Ombudsman take the case?")}</h4>
          <p>{plan.ombudsman.summary}</p>
          <ul className="bm-violations">
            {plan.ombudsman.conditions.map((c) => (
              <li key={c.key} className="bm-violation">
                <p><span className={`badge ${CONDITION[c.state].badge}`}>{tr(CONDITION[c.state].label)}</span> {c.text}</p>
                <p className="bn-fine">{tr("Rule {rule}", { rule: c.rule })}</p>
              </li>
            ))}
          </ul>
          {plan.ombudsman.safer_note && <p className="bn-notice is-warning">{plan.ombudsman.safer_note}</p>}
          <p className="bn-fine">{plan.ombudsman.source}</p>

          {form.state && (
            <>
              <h4 className="bm-subhead">{tr("The Ombudsman's office")}</h4>
              <p>{plan.office.text}</p>
              <ul className="bm-violations">
                {(plan.office.offices ?? []).map((o) => (
                  <li key={o.centre} className="bm-violation">
                    <p><strong>{o.centre}</strong></p>
                    {o.part_of_state && <p lang="en">{o.part_of_state}</p>}
                    <p lang="en">{o.address}</p>
                    <p><span className="code-tabular">{o.phone}</span> · <a href={`mailto:${o.email}`}>{o.email}</a></p>
                    {o.area_list_url && <p><a href={o.area_list_url} target="_blank" rel="noopener noreferrer">{tr("Official list of wards and areas (new tab)")}</a></p>}
                  </li>
                ))}
              </ul>
              <p className="bn-fine">
                {tr("Copied from the Council for Insurance Ombudsmen's page on {date}. Offices move, so check the page before you send anything.", { date: formatDate(plan.office.read_on, currentLang) })}{" "}
                <a href={plan.office.official_page} target="_blank" rel="noopener noreferrer">{tr("Open the official list (new tab)")}</a>
              </p>
            </>
          )}

          {hearing && (
            <details className="bm-groups">
              <summary>{tr("Prepare for the hearing")}</summary>
              <p className="bn-fine">{hearing.about}</p>
              {hearing.sections.map((s) => (
                <React.Fragment key={s.heading}>
                  <h4 className="bm-subhead">{s.heading}</h4>
                  {s.lines.map((line) => <p key={line}>{line}</p>)}
                </React.Fragment>
              ))}
              <p className="bn-fine">{hearing.footer}</p>
              <div className="ds-form-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setPrintBlocked(!printPage(printableHearing(hearing, currentLang)))}>{tr("Print my hearing page")}</button>
                {printBlocked && <span className="ds-hint" role="status">{tr("The print window was blocked. Allow pop-ups for this page and try again.")}</span>}
              </div>
            </details>
          )}
        </div>
      )}
    </section>
  );
}
