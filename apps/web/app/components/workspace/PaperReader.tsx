"use client";

import React, { useEffect, useRef, useState } from "react";
import { LOCALE } from "../../i18n/format";
import { useT } from "../../i18n/useT";
import {
  canBeKept, checkPaperFile, DIFFERENCE, FIELD_LABEL, notFound, PAPER_KINDS, paperFacts, paperRows, readPaper, shownValue, toPaperError,
  type PaperKind, type PaperLine, type PaperRead, type PaperRow,
} from "../../lib/casePaper";
import { saveClaimFacts } from "../../lib/claimFactsApi";
import { LETTER_EXTENSIONS, RETRYABLE, type LetterReadError } from "../../lib/denialLetter";
import type { ClaimFactInput } from "../../shared/api-client";
import { useLanguage } from "../../shell/ShellProvider";
import { StatePanel } from "../clinical/StatePanel";

type Phase =
  | { name: "idle" }
  | { name: "reading" }
  | { name: "error"; error: LetterReadError }
  | { name: "done"; kind: PaperKind; read: PaperRead };

/** "Read one of your papers" on the case page (plan item K4, ADR-077): the paper's words beside each value, and a tick before one is kept. */
export function PaperReader({ caseId, keepsDetails, onKept }: { caseId: string; keepsDetails: boolean; onKept: () => void }) {
  const tr = useT();
  const [kind, setKind] = useState<PaperKind | "">("");
  const [file, setFile] = useState<File | null>(null);
  const [phase, setPhase] = useState<Phase>({ name: "idle" });
  const abortRef = useRef<AbortController | null>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => () => abortRef.current?.abort(), []);
  useEffect(() => {
    if (phase.name === "done") headingRef.current?.focus();
  }, [phase]);

  const reading = phase.name === "reading";
  const choose = (picked: File | null) => {
    setFile(picked);
    const problem = picked && checkPaperFile(picked);
    setPhase(problem ? { name: "error", error: problem } : { name: "idle" });
  };
  const start = async () => {
    if (!file || !kind || reading) return;
    const controller = new AbortController();
    abortRef.current = controller;
    setPhase({ name: "reading" });
    try {
      const read = await readPaper(caseId, kind, file, controller.signal);
      if (!controller.signal.aborted) setPhase({ name: "done", kind, read });
    } catch (e) {
      if (!controller.signal.aborted) setPhase({ name: "error", error: toPaperError(e) });
    }
  };

  return (
    <section className="ws-section" aria-labelledby="ws-paper-title">
      <h2 id="ws-paper-title" className="ws-section-title">{tr("Read one of your papers")}</h2>
      <p className="ws-section-lede">
        {tr("Choose a policy schedule, a discharge summary or a printed prescription. We show what we can read, with the words it came from, and you check each value. Handwriting is not read.")}
      </p>
      <div className="bm-group">
        <div className="ds-field">
          <label className="input-label" htmlFor="ws-paper-kind">{tr("Which paper is it?")}</label>
          <select
            id="ws-paper-kind"
            className="select-field"
            value={kind}
            disabled={reading}
            onChange={(e) => {
              setKind(e.target.value as PaperKind | "");
              if (phase.name === "done") setPhase({ name: "idle" });
            }}
          >
            <option value="">{tr("Choose the paper")}</option>
            {PAPER_KINDS.map((k) => <option key={k.value} value={k.value}>{tr(k.label)}</option>)}
          </select>
        </div>
        <div className="ds-field">
          <label className="input-label" htmlFor="ws-paper-file">{tr("The paper (PDF, photo or text file)")}</label>
          <input
            id="ws-paper-file"
            type="file"
            className="input-field"
            accept={LETTER_EXTENSIONS.join(",")}
            disabled={reading}
            aria-describedby="ws-paper-keep"
            onChange={(e) => choose(e.target.files?.[0] ?? null)}
          />
          <p id="ws-paper-keep" className="ws-muted">{tr("We do not keep your paper. It is read and then discarded.")}</p>
        </div>
        <div className="ds-form-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={start}
            disabled={!file || !kind || reading || (phase.name === "error" && !RETRYABLE.includes(phase.error.kind))}
          >
            {reading ? (<><span className="spinner" aria-hidden="true" />{tr("Reading your paper…")}</>) : tr("Read this paper")}
          </button>
        </div>
        <div aria-live="polite">
          {reading && <StatePanel kind="loading">{tr("Reading your paper. A long file or a photo can take a minute.")}</StatePanel>}
          {phase.name === "error" && (
            <StatePanel kind="error" onRetry={RETRYABLE.includes(phase.error.kind) && kind ? start : undefined} retryLabel={tr("Try again")}>
              {tr(phase.error.message, phase.error.vars)}
            </StatePanel>
          )}
        </div>
        {phase.name === "done" && (
          <>
            <h3 ref={headingRef} tabIndex={-1} className="ws-subtitle">{tr("What we read. Check it against your paper")}</h3>
            <PaperCheck
              kind={phase.kind}
              read={phase.read}
              keepsDetails={keepsDetails}
              onKeep={async (facts) => {
                await saveClaimFacts(caseId, facts);
                onKept();
              }}
            />
          </>
        )}
      </div>
    </section>
  );
}

interface CheckProps {
  kind: PaperKind;
  read: PaperRead;
  /** False when the case does not agree to keep details: the values are then only shown. */
  keepsDetails: boolean;
  onKeep: (facts: ClaimFactInput[]) => Promise<void>;
}

/** Exported for its tests. */
export function PaperCheck({ kind, read, keepsDetails, onKeep }: CheckProps) {
  const tr = useT();
  const [lang] = useLanguage();
  const [rows, setRows] = useState<PaperRow[]>(() => paperRows(read));
  const [saving, setSaving] = useState<"no" | "busy" | "done">("no");
  const [error, setError] = useState<string | null>(null);
  if (!read.reading) {
    return <StatePanel kind="warning">{tr("We could not read this file. Try the PDF you were sent, or a clearer photo in good light.")}</StatePanel>;
  }

  const show = (value: string, type: PaperRow["field"]["kind"]) => shownValue(value, type, LOCALE[lang]);
  const change = (name: string, next: Partial<PaperRow>) => {
    setRows((all) => all.map((row) => (row.field.name === name ? { ...row, ...next } : row)));
    setSaving("no");
  };
  const keepable = keepsDetails ? rows.filter(canBeKept) : [];
  const only = rows.filter((row) => !keepable.includes(row));
  const facts = paperFacts(kind, keepable);
  const lines = read.reading.lines ?? [];
  const missing = notFound(read).map((field) => tr(FIELD_LABEL[field.name]));
  if (kind === "policy_schedule" && lines.length === 0) missing.push(tr("Limits for single treatments"));
  const keep = async () => {
    setSaving("busy");
    setError(null);
    try {
      await onKeep(facts);
      setSaving("done");
    } catch (e) {
      setSaving("no");
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const words = (row: PaperRow) => (
    <>
      {row.field.fact.quote && row.field.fact.quote !== row.value && <blockquote className="bm-fact-quote">{row.field.fact.quote}</blockquote>}
      {row.field.page != null && <p className="ws-muted">{tr("Page {page} of the file", { page: row.field.page })}</p>}
    </>
  );
  return (
    <>
      {read.note === "partial" && (
        <p className="bm-fact-warn">{tr("We could read {read} of {total} pages. What we did not find may stand on a page we did not read.", { read: read.pages_read ?? 0, total: read.pages_total ?? 0 })}</p>
      )}
      {read.note === "low_quality" && <p className="bm-fact-warn">{tr("The photo was hard to read, so some words may be wrong. Compare each word with your paper.")}</p>}
      {(read.disagreements ?? []).length > 0 && (
        <StatePanel kind="warning">
          <p>{tr("Some details do not match. We do not know which one is right:")}</p>
          <ul>
            {read.disagreements!.map((d, i) => {
              const type = read.reading!.fields.find((f) => f.name === d.field)?.kind ?? "text";
              return <li key={i}>{tr(DIFFERENCE[d.kind], { field: tr(FIELD_LABEL[d.field]), paper: show(d.document_value, type), other: show(d.other_value, type) })}</li>;
            })}
          </ul>
        </StatePanel>
      )}
      {rows.length === 0 && lines.length === 0 && (
        <StatePanel kind="warning">{tr("We found none of the details we look for. Check that you chose the right kind of paper.")}</StatePanel>
      )}

      {keepable.length > 0 && (
        <ul className="ws-actions">
          {keepable.map((row) => {
            const label = tr(FIELD_LABEL[row.field.name]);
            const several = row.field.fact.candidates ?? [];
            return (
              <li key={row.field.name} className="ws-action">
                <div className="ws-action-main">
                  <p className="ws-muted">{label}</p>
                  {row.value && <p className="ws-action-title">{show(row.value, row.field.kind)}</p>}
                  {several.length > 0 && (
                    <div role="radiogroup" aria-label={`${label}: ${tr("The paper gives more than one. Which one is right?")}`} className="bm-fact-choices">
                      <p>{tr("The paper gives more than one. Which one is right?")}</p>
                      {several.map((value) => (
                        <label key={value} className="bm-fact-choice">
                          <input type="radio" name={`ws-paper-${row.field.name}`} checked={row.value === value} onChange={() => change(row.field.name, { value, ticked: true })} />
                          <span>{show(value, row.field.kind)}</span>
                        </label>
                      ))}
                    </div>
                  )}
                  {words(row)}
                  {several.length === 0 && (
                    <label className="bm-fact-tick">
                      <input type="checkbox" checked={row.ticked} onChange={(e) => change(row.field.name, { ticked: e.target.checked })} />
                      <span>{tr("This is what my paper says")}<span className="sr-only"> ({label})</span></span>
                    </label>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
      {keepable.length > 0 && (
        <>
          <p className="ws-muted">{tr("Only the values you tick are saved with your case. A saved value replaces the one your case had; you can change or remove it under “Your claim details”.")}</p>
          <div className="ds-form-actions">
            <button type="button" className="btn btn-primary" disabled={facts.length === 0 || saving !== "no"} onClick={keep}>
              {saving === "busy" ? tr("Saving…") : tr("Save the ticked values ({count})", { count: facts.length })}
            </button>
          </div>
          <p role="status">{saving === "done" ? tr("Saved with your case.") : ""}</p>
          {error && <p className="ws-error" role="alert">{error}</p>}
        </>
      )}

      {only.length > 0 && (
        <>
          <h4>{keepable.length > 0 ? tr("Also on the paper. This is only shown, not saved") : tr("On the paper. This is only shown, not saved")}</h4>
          <dl className="ws-facts">
            {only.map((row) => (
              <div key={row.field.name}>
                <dt>{tr(FIELD_LABEL[row.field.name])}</dt>
                <dd>
                  {row.value ? show(row.value, row.field.kind) : tr("The paper gives more than one: {values}", { values: (row.field.fact.candidates ?? []).map((v) => show(v, row.field.kind)).join(" / ") })}
                  {words(row)}
                </dd>
              </div>
            ))}
          </dl>
        </>
      )}
      <Lines kind={kind} lines={lines} more={read.reading.more_lines ?? 0} />
      {missing.length > 0 && <p className="ws-muted">{tr("Not found on this paper: {names}. That does not mean that it is missing; look yourself.", { names: missing.join(", ") })}</p>}
    </>
  );
}

/** The table's row headings are set in capitals; a medicine is shown as the paper has it. */
const AS_PRINTED = { textTransform: "none", letterSpacing: "normal" } as const;

function Lines({ kind, lines, more }: { kind: PaperKind; lines: readonly PaperLine[]; more: number }) {
  const tr = useT();
  const medicines = lines.filter((line) => line.kind === "medicine");
  const limits = lines.filter((line) => line.kind === "sub_limit");
  const unread = lines.filter((line) => line.kind === "unread");
  if (lines.length === 0) return null;
  return (
    <>
      {limits.length > 0 && (
        <>
          <h4>{tr("Limits for single treatments")}</h4>
          <ul>{limits.map((line, i) => <li key={i}>{line.name && line.limit ? `${line.name}: ${line.limit}` : line.text}</li>)}</ul>
        </>
      )}
      {medicines.length > 0 && (
        <>
          <h4>{tr("Medicines, as printed")}</h4>
          <p className="ws-muted">{tr("We only copy the paper. Ask your doctor or pharmacist what to take and how.")}</p>
          <div className="ws-table-scroll" style={{ minWidth: 0 }} tabIndex={0} role="region" aria-label={tr("Medicines, as printed")}>
            <table className="ws-table">
              <thead>
                <tr>
                  <th scope="col">{tr("Medicine")}</th>
                  <th scope="col">{tr("Strength")}</th>
                  <th scope="col">{tr("Form")}</th>
                  <th scope="col">{tr("Instruction")}</th>
                </tr>
              </thead>
              <tbody>
                {medicines.map((line, i) => (
                  <tr key={i}>
                    <th scope="row" style={AS_PRINTED}>{line.name}</th>
                    <td>{line.strength ?? "–"}</td>
                    <td>{line.form ?? "–"}</td>
                    <td>{line.dose ?? "–"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {unread.length > 0 && (
        <StatePanel kind="warning">
          <p>{tr("These lines we could not read for certain, or they are about a medicine to stop. Read them on your paper:")}</p>
          <ul>{unread.map((line, i) => <li key={i}>{line.text}</li>)}</ul>
        </StatePanel>
      )}
      {more > 0 && <p className="bm-fact-warn">{tr("{count} more lines are not shown here.", { count: more })}</p>}
      {kind === "prescription" && <p className="ws-muted">{tr("Nothing of a prescription is saved.")}</p>}
    </>
  );
}
