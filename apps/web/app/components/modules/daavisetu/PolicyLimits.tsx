"use client";

import React, { useEffect, useRef, useState } from "react";
import { useCaseFacts } from "../../../hooks/useCaseFacts";
import { LOCALE } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import { checkPaperFile, DIFFERENCE, FIELD_LABEL, readPaper, shownValue, toPaperError, type PaperRead } from "../../../lib/casePaper";
import {
  checkCoverage, findingText, knownPlan, NOTHING_PLANNED, notOnPaper, OUTCOME, PLAN_ANSWERS, PLAN_FIELDS, PLAN_QUESTIONS, policyRows, readPlan, severalValues, TOPIC, wordsOf,
  type CoverageCheck, type PolicyRow, type TypedPlan,
} from "../../../lib/coverage";
import { LETTER_EXTENSIONS, RETRYABLE, type LetterReadError } from "../../../lib/denialLetter";
import type { ClaimFact } from "../../../shared/api-client";
import { useLanguage } from "../../../shell/ShellProvider";
import { StatePanel } from "../../clinical/StatePanel";

/** Reads the policy schedule, asks for the plan, and says what the policy may not pay (plan item P5, ADR-083). Nothing is saved. */
export function PolicyLimits({ caseId, cost }: { caseId: string; cost: string }) {
  const tr = useT();
  const facts = useCaseFacts(caseId);
  const [file, setFile] = useState<File | null>(null);
  const [reading, setReading] = useState(false);
  const [error, setError] = useState<LetterReadError | null>(null);
  const [read, setRead] = useState<PaperRead | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);
  useEffect(() => () => abortRef.current?.abort(), []);
  useEffect(() => {
    if (read) headingRef.current?.focus();
  }, [read]);

  const choose = (picked: File | null) => {
    setFile(picked);
    setRead(null);
    setError(picked && checkPaperFile(picked));
  };
  const start = async () => {
    if (!file || reading) return;
    const controller = new AbortController();
    abortRef.current = controller;
    setReading(true);
    setError(null);
    setRead(null);
    try {
      const answer = await readPaper(caseId, "policy_schedule", file, controller.signal);
      if (!controller.signal.aborted) setRead(answer);
    } catch (e) {
      if (!controller.signal.aborted) setError(toPaperError(e));
    } finally {
      if (!controller.signal.aborted) setReading(false);
    }
  };
  const canRetry = !!error && RETRYABLE.includes(error.kind);

  return (
    <>
      <div className="ds-field">
        <label className="input-label" htmlFor="ds-limits-file">{tr("Policy schedule or health card (PDF, photo or text file)")}</label>
        <input id="ds-limits-file" type="file" className="input-field" accept={LETTER_EXTENSIONS.join(",")} disabled={reading} aria-describedby="ds-limits-keep" onChange={(e) => choose(e.target.files?.[0] ?? null)} />
        <p id="ds-limits-keep" className="bn-fine">{tr("We do not keep your policy. It is read and then discarded.")}</p>
      </div>
      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={start} disabled={!file || reading || (!!error && !canRetry)}>
          {reading ? (<><span className="spinner" aria-hidden="true" />{tr("Reading your paper…")}</>) : tr("Read my policy")}
        </button>
      </div>
      <div aria-live="polite">
        {reading && <StatePanel kind="loading">{tr("Reading your paper. A long file or a photo can take a minute.")}</StatePanel>}
        {error && <StatePanel kind="error" onRetry={canRetry ? start : undefined} retryLabel={tr("Try again")}>{tr(error.message, error.vars)}</StatePanel>}
      </div>
      {read && (
        <>
          <h4 ref={headingRef} tabIndex={-1}>{tr("What we read. Check it against your paper")}</h4>
          <PolicyCheck read={read} cost={cost} facts={facts} />
        </>
      )}
    </>
  );
}

const PLAIN_LIST = { listStyle: "none", padding: 0 } as const;

/** Exported for its tests. */
export function PolicyCheck({ read, cost, facts = [] }: { read: PaperRead; cost: string; facts?: readonly ClaimFact[] }) {
  const tr = useT();
  const [lang] = useLanguage();
  const rows = policyRows(read);
  const [ticked, setTicked] = useState<readonly string[]>([]);
  // What the person types here wins over what the case holds, also when they empty a field.
  const [entered, setEntered] = useState<Partial<TypedPlan>>({ estimated_cost: cost });
  const known = knownPlan(facts);
  const typed: TypedPlan = { ...NOTHING_PLANNED, ...known, ...entered };
  const fromCase = (key: keyof TypedPlan) => known[key] !== undefined && typed[key] === known[key] && <span className="ds-optional">{tr("from your case")}</span>;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [check, setCheck] = useState<CoverageCheck | null>(null);
  // An answer about ticks or a plan that changed meanwhile is not shown.
  const asked = useRef(0);
  const resultRef = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    if (check) resultRef.current?.focus();
  }, [check]);

  if (!read.reading) return <StatePanel kind="warning">{tr("We could not read this file. Try the PDF you were sent, or a clearer photo in good light.")}</StatePanel>;

  const show = (value: string, kind: "text" | "date" | "amount") => shownValue(value, kind, LOCALE[lang]);
  const day = (iso: string) => show(iso, "date");
  const { plan, wrong } = readPlan(typed);
  const changed = () => {
    asked.current += 1;
    setCheck(null);
    setBusy(false);
    setError(null);
  };
  const tick = (id: string, on: boolean) => {
    setTicked((now) => (on ? [...now, id] : now.filter((x) => x !== id)));
    changed();
  };
  const enter = (key: keyof TypedPlan, value: string) => {
    setEntered((now) => ({ ...now, [key]: value }));
    changed();
  };
  const compare = async () => {
    const mine = ++asked.current;
    setBusy(true);
    setError(null);
    try {
      const answer = await checkCoverage({ policy: rows.filter((r) => ticked.includes(r.id)).map((r) => r.words), plan });
      if (asked.current === mine) setCheck(answer);
    } catch (e) {
      if (asked.current === mine) setError(e instanceof Error ? e.message : String(e));
    } finally {
      if (asked.current === mine) setBusy(false);
    }
  };

  const item = (row: PolicyRow) => {
    const label = row.kind === "treatment" ? row.label : tr(row.label);
    return (
      <li key={row.id} className="bm-calculation">
        <p className="bn-fine">{label}</p>
        <p><strong>{row.kind === "treatment" ? row.words.value : show(row.words.value, row.kind)}</strong></p>
        {row.words.quote !== row.words.value && <blockquote className="bm-fact-quote">{row.words.quote}</blockquote>}
        {row.words.page != null && <p className="bn-fine">{tr("Page {page} of the file", { page: row.words.page })}</p>}
        <label className="bm-fact-tick">
          <input type="checkbox" checked={ticked.includes(row.id)} onChange={(e) => tick(row.id, e.target.checked)} />
          <span>{row.kind === "treatment" ? tr("This limit is for my treatment") : tr("This is what my paper says")}<span className="sr-only"> ({label})</span></span>
        </label>
      </li>
    );
  };
  const treatments = rows.filter((r) => r.kind === "treatment");
  const values = rows.filter((r) => r.kind !== "treatment");
  const missing = notOnPaper(read);
  return (
    <>
      {read.note === "partial" && <p className="bm-fact-warn">{tr("We could read {read} of {total} pages. What we did not find may stand on a page we did not read.", { read: read.pages_read ?? 0, total: read.pages_total ?? 0 })}</p>}
      {read.note === "low_quality" && <p className="bm-fact-warn">{tr("The photo was hard to read, so some words may be wrong. Compare each word with your paper.")}</p>}
      {(read.disagreements ?? []).length > 0 && (
        <StatePanel kind="warning">
          <p>{tr("Some details do not match. We do not know which one is right:")}</p>
          <ul>
            {read.disagreements!.map((d, i) => {
              const type = read.reading!.fields.find((f) => f.name === d.field)?.kind ?? "text";
              return <li key={i}>{tr(DIFFERENCE[d.kind], { field: tr(FIELD_LABEL[d.field]), paper: shownValue(d.document_value, type, LOCALE[lang]), other: shownValue(d.other_value, type, LOCALE[lang]) })}</li>;
            })}
          </ul>
        </StatePanel>
      )}
      {severalValues(read).map((f) => (
        <p key={f.name} className="bm-fact-warn">
          {tr(FIELD_LABEL[f.name])}: {tr("The paper gives more than one: {values}", { values: (f.fact.candidates ?? []).map((v) => shownValue(v, f.kind, LOCALE[lang])).join(" / ") })}. {tr("Ask the insurer which one counts. We do not use it here.")}
        </p>
      ))}
      {missing.length > 0 && <p className="bn-fine">{tr("Not found on this paper: {names}. That does not mean that it is missing; look yourself.", { names: missing.map((f) => tr(FIELD_LABEL[f.name])).join(", ") })}</p>}
      {rows.length === 0 && <StatePanel kind="warning">{tr("We found no limits on this paper. Try the policy schedule, or read the limits in your policy yourself.")}</StatePanel>}
      {rows.length > 0 && (
        <>
          <p className="bn-fine">{tr("Tick what is right. Only ticked values are compared.")}</p>
          <ul style={PLAIN_LIST}>{values.map(item)}</ul>
          {treatments.length > 0 && (
            <>
              <h5>{tr("Limits for single treatments")}</h5>
              <ul style={PLAIN_LIST}>{treatments.map(item)}</ul>
            </>
          )}

          <h4>{tr("Your planned stay")}</h4>
          <p className="bn-fine">{tr("Fill in what you know. An empty box means that you do not know it yet. Nothing here is saved.")}</p>
          <div className="ds-grid">
            {PLAN_FIELDS.map(({ key, type, label }) => (
              <div className="ds-field" key={key}>
                <label className="input-label" htmlFor={`ds-plan-${key}`}>{tr(label)}{fromCase(key)}</label>
                <input
                  id={`ds-plan-${key}`}
                  className="input-field"
                  type={type === "date" ? "date" : "text"}
                  inputMode={type === "date" ? undefined : "decimal"}
                  value={typed[key]}
                  aria-invalid={wrong.includes(key)}
                  aria-describedby={wrong.includes(key) ? `ds-plan-${key}-wrong` : undefined}
                  onChange={(e) => enter(key, e.target.value)}
                />
                {wrong.includes(key) && <p id={`ds-plan-${key}-wrong`} className="bm-fact-warn">{type === "date" ? tr("This is not a date we can use.") : tr("Type a number, for example 5000.")}</p>}
              </div>
            ))}
            {PLAN_QUESTIONS.map(({ key, label }) => (
              <div className="ds-field" key={key}>
                <label className="input-label" htmlFor={`ds-plan-${key}`}>{tr(label)}{fromCase(key)}</label>
                <select id={`ds-plan-${key}`} className="select-field" value={typed[key]} onChange={(e) => enter(key, e.target.value)}>
                  {PLAN_ANSWERS.map(([value, name]) => <option key={value} value={value}>{tr(name)}</option>)}
                </select>
              </div>
            ))}
          </div>
          <div className="ds-form-actions">
            <button type="button" className="btn btn-primary" disabled={busy || ticked.length === 0 || wrong.length > 0} onClick={compare}>
              {busy ? tr("Comparing…") : tr("Compare with my policy")}
            </button>
            {ticked.length === 0 && <span className="ds-hint">{tr("Tick at least one value first.")}</span>}
          </div>
          {error && <StatePanel kind="error" onRetry={compare} retryLabel={tr("Try again")}>{tr(error)}</StatePanel>}
          {check && (
            <>
              <h4 ref={resultRef} tabIndex={-1}>{tr("What your policy says about this stay")}</h4>
              <Findings check={check} day={day} />
            </>
          )}
        </>
      )}
    </>
  );
}

const PANEL = { warning: "warning", check: "info", fits: "success" } as const;

/** Exported for its tests. */
export function Findings({ check, day }: { check: CoverageCheck; day: (iso: string) => string }) {
  const tr = useT();
  return (
    <>
      {(["warning", "check", "fits"] as const).map((outcome) => {
        const findings = check.findings.filter((f) => f.outcome === outcome);
        if (findings.length === 0) return null;
        return (
          <section key={outcome} aria-label={tr(OUTCOME[outcome])}>
            <StatePanel kind={PANEL[outcome]}>{tr(OUTCOME[outcome])}: {findings.length}</StatePanel>
            {findings.map((finding, i) => (
              <article key={i} className="bm-calculation">
                <h5>{tr(TOPIC[finding.topic])}</h5>
                {findingText(tr, finding, day).map((line) => <p key={line}>{line}</p>)}
                <p className="bn-fine">{tr("What your policy says")}</p>
                {wordsOf(finding).map((words, j) => (
                  <figure key={j}>
                    <blockquote className="bm-fact-quote">{words.quote}</blockquote>
                    {words.page != null && <figcaption className="bn-fine">{tr("Page {page} of the file", { page: words.page })}</figcaption>}
                  </figure>
                ))}
              </article>
            ))}
          </section>
        );
      })}
      {check.not_checked.length > 0 && (
        <p className="bm-fact-warn">{tr("Not compared, because no value was ticked for it: {names}. Look for these in your policy yourself.", { names: check.not_checked.map((t) => tr(TOPIC[t])).join(", ") })}</p>
      )}
      <p className="bn-fine">{tr("This compares your ticked values with your plan. It is not a promise that the insurer will pay. The policy wording can hold more limits than the schedule; ask the insurer in writing before you are admitted.")}</p>
    </>
  );
}
