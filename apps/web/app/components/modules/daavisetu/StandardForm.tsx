"use client";

import React, { useEffect, useState } from "react";
import { useT } from "../../../i18n/useT";
import { apiErrorMessage, apiFetch } from "../../../lib/apiFetch";
import { caseAuthHeaders } from "../../../hooks/useApi";
import { StatePanel } from "../../clinical/StatePanel";
import {
  FIELD_HELP, OPTION_WORDS, OTHER_REASON, PART_HELP, REASON_WORDS, answersToSend, familyFields, othersFields,
  type Answers, type FormField, type StandardFormData,
} from "./standardForm";

interface Props {
  caseId: string;
  caseToken?: string;
  /** The sheet made last. A new one is read again, and typed answers stay. */
  sheet: unknown;
  /** Hands the file to the person, with their password if they asked for one. */
  onFile: (file: Blob, filename: string) => Promise<void>;
}

/** The family's part of the full standard form, and what the hospital has to fill in. The answers are not saved. */
export function StandardForm({ caseId, caseToken, sheet, onFile }: Props) {
  const tr = useT();
  const [form, setForm] = useState<StandardFormData | null>(null);
  const [answers, setAnswers] = useState<Answers>({});
  const [failed, setFailed] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [made, setMade] = useState(false);
  const url = `/api/v1/daavisetu/cases/${caseId}/claim/standard-form`;

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        const res = await apiFetch(url, { headers: caseAuthHeaders(caseToken) });
        if (!res.ok) throw new Error(await apiErrorMessage(res));
        const loaded = (await res.json()) as StandardFormData;
        if (cancelled) return;
        setForm(loaded);
        setError(null);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : "");
      }
    };
    void load();
    return () => {
      cancelled = true;
    };
  }, [url, caseToken, sheet]);

  const answer = (id: string, value: string) => {
    setAnswers((now) => ({ ...now, [id]: value }));
    setFailed({});
    setMade(false);
  };

  const make = async () => {
    if (!form) return;
    setBusy(true);
    setError(null);
    setFailed({});
    setMade(false);
    try {
      const res = await apiFetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...caseAuthHeaders(caseToken) },
        body: JSON.stringify({ answers: answersToSend(form, answers) }),
      });
      if (!res.ok) {
        const body = (await res.clone().json().catch(() => null)) as { detail?: { failed_fields?: { field: string; reason: string }[] } } | null;
        setFailed(Object.fromEntries((body?.detail?.failed_fields ?? []).map((f) => [f.field, f.reason])));
        throw new Error(await apiErrorMessage(res));
      }
      await onFile(await res.blob(), `cashless_form_${caseId}.pdf`);
      setMade(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "");
    } finally {
      setBusy(false);
    }
  };

  if (!form) return error === null ? <p role="status">{tr("Loading the form…")}</p> : <StatePanel kind="error">{tr("Could not load the form: {error}", { error })}</StatePanel>;

  const input = (f: FormField) => {
    const id = `ds-sf-${f.id}`;
    const shared = {
      id, className: "input-field", value: answers[f.id] ?? "", "aria-describedby": `${id}-help`, "aria-invalid": f.id in failed || undefined,
      onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => answer(f.id, e.target.value),
    };
    if (f.options.length > 0) {
      return (
        <select {...shared}>
          <option value="">{tr("Not answered")}</option>
          {f.options.map((o) => <option key={o} value={o}>{OPTION_WORDS[o] ? tr(OPTION_WORDS[o]) : o}</option>)}
        </select>
      );
    }
    return <input {...shared} type={f.kind === "date" ? "date" : "text"} maxLength={300} autoComplete="off" />;
  };

  const others = othersFields(form);
  return (
    <div className="ds-after">
      <p className="ds-hint">
        {tr("This has the fields, words and order of the request form in IRDAI circular {circular} of 27 May 2019. It is our own paper, not an IRDAI form. We have not found a statement that this version is still in force. Your hospital may use another one.", { circular: form.source.circular })}
      </p>
      {form.from_sheet === null ? (
        <p role="status">{tr("First make the information sheet above. The name, the policy number and the hospital come from it.")}</p>
      ) : (
        <>
          <p className="ds-hint">{tr("Taken from your sheet: {values}", { values: Object.values(form.from_sheet).join(" · ") })}</p>
          <h4>{tr("Your part")}</h4>
          <p className="ds-hint">{tr("Leave empty what you do not know. An empty box stays empty on the paper. Your answers are not saved: they are used for this PDF only.")}</p>
          <div className="ds-grid">
            {familyFields(form, answers).map((f) => (
              <div key={f.id} className="ds-field">
                <label className="input-label" htmlFor={`ds-sf-${f.id}`} lang="en">{f.label}</label>
                {input(f)}
                {!(answers[f.id] ?? "").trim() && (form.proposals[f.id] ?? []).map((p) => (
                  <div key={p.value} className="ds-proposals">
                    <span><strong>{p.value}</strong> <span className="ds-hint">{tr("Details you confirmed for this case")}</span></span>
                    <button type="button" className="btn btn-secondary btn-compact" aria-label={tr("Yes, use {value} for {label}", { value: p.value, label: f.label })} onClick={() => answer(f.id, p.value)}>
                      {tr("Yes, use this")}
                    </button>
                  </div>
                ))}
                <span id={`ds-sf-${f.id}-help`} className={f.id in failed ? "ds-required" : "ds-hint"}>
                  {f.id in failed ? tr(REASON_WORDS[failed[f.id]] ?? OTHER_REASON) : FIELD_HELP[f.id] && tr(FIELD_HELP[f.id])}
                </span>
              </div>
            ))}
          </div>
        </>
      )}
      <details>
        <summary>{tr("The hospital fills these ({count} boxes)", { count: others.reduce((sum, p) => sum + p.fields.length, 0) })}</summary>
        <p className="ds-hint">{tr("They are empty on the paper. We do not suggest a diagnosis, a cost or a signature.")}</p>
        {others.map((p) => (
          <div key={p.number} className="ds-answer">
            <strong lang="en">{p.heading}</strong>
            {PART_HELP[p.number] && <p className="ds-hint">{tr(PART_HELP[p.number])}</p>}
            <ul lang="en">
              {p.fields.map((f) => <li key={f.id}>{f.under ? `${form.questions[f.under]} ${f.label}` : f.label}</li>)}
            </ul>
          </div>
        ))}
      </details>
      {form.from_sheet !== null && (
        <button type="button" className="btn btn-primary" disabled={busy} onClick={() => void make()}>
          {busy ? tr("Making the form…") : tr("Download the full form (PDF)")}
        </button>
      )}
      {made && <p role="status">{tr("The form is ready. Give it to the hospital's insurance desk with your papers. Do not sign it: sign on the hospital's own form.")}</p>}
      {error !== null && <StatePanel kind="error">{tr("Could not make the form: {error}", { error })}</StatePanel>}
    </div>
  );
}
