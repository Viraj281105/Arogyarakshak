"use client";

import React, { useRef, useState } from "react";
import { useApi } from "../../../hooks/useApi";
import { useT } from "../../../i18n/useT";
import { clinicalRequest } from "../../../lib/clinical";
import {
  draftFromDocument, draftFromPhoto, edited, emptyLine, isBlank, lineProblem, MAX_BILL_LINES, toPayload,
  type BillCheckResult as Result, type BillLinePayload, type DraftLine, type PhotoMedicine,
} from "../../../lib/medicineBill";
import { StatePanel } from "../../clinical/StatePanel";
import type { Language } from "../../../translations";
import { BillCheckResult } from "./BillCheckResult";
import { BillLineFields } from "./BillLineFields";
import { PhotoReader } from "./PhotoReader";

interface CaseRow {
  bill_line?: BillLinePayload | null;
}
type Filled = { added: number; unsettled: number; noRoom: number };

/**
 * A whole bill at once (ADR-067). Lines are typed, or filled from the case's documents, and then
 * confirmed by the person: any change to a line clears the confirmation and the old answer.
 */
export const BillCheckPanel: React.FC<{ caseId?: string; caseToken?: string; lang: Language }> = ({ caseId, caseToken, lang }) => {
  const tr = useT();
  const api = useApi<Result>();
  const nextId = useRef(2);
  const [lines, setLines] = useState<DraftLine[]>([emptyLine(1)]);
  const [confirmed, setConfirmed] = useState(false);
  const [filled, setFilled] = useState<Filled | null>(null);
  const [filling, setFilling] = useState(false);
  const [fillError, setFillError] = useState<string | null>(null);

  const change = (update: (lines: DraftLine[]) => DraftLine[]) => {
    setLines(update);
    setConfirmed(false);
    api.reset();
  };
  const clear = () => {
    change(() => [emptyLine(nextId.current++)]);
    setFilled(null);
    setFillError(null);
  };

  const fill = async () => {
    if (!caseId) return;
    setFilling(true);
    setFillError(null);
    try {
      const rows = await clinicalRequest<CaseRow[]>(`/api/v1/dawacheck/cases/${encodeURIComponent(caseId)}/benchmark`, { caseToken });
      const read = rows.flatMap((r) => (r.bill_line ? [r.bill_line] : []));
      const typed = lines.filter((l) => !isBlank(l));
      const taken = read.slice(0, MAX_BILL_LINES - typed.length).map((l) => draftFromDocument(nextId.current++, l));
      if (taken.length > 0) change(() => [...typed, ...taken]);
      setFilled({ added: taken.length, unsettled: rows.length - read.length, noRoom: read.length - taken.length });
    } catch (err) {
      setFillError(err instanceof Error ? err.message : String(err));
    } finally {
      setFilling(false);
    }
  };

  const addFromPhoto = (read: readonly PhotoMedicine[]): number => {
    const typed = lines.filter((l) => !isBlank(l));
    const taken = read.slice(0, MAX_BILL_LINES - typed.length).map((m) => draftFromPhoto(nextId.current++, m));
    if (taken.length > 0) change(() => [...typed, ...taken]);
    return taken.length;
  };

  const used = lines.filter((l) => !isBlank(l));
  const ready = used.length > 0 && used.every((l) => !lineProblem(l));
  const busy = api.loading || filling;
  const check = () => {
    if (!ready || !confirmed || busy) return;
    setLines(used); // so the numbers in the answer are the numbers of the lines above it
    void api.execute("/api/v1/dawacheck/check-bill", { body: { lines: used.map(toPayload) } });
  };

  return (
    <>
      <section className="case-panel bn-card" aria-labelledby="dc-bill-title">
        <h3 id="dc-bill-title">{tr("Check a whole bill")}</h3>
        <p className="bn-fine">{tr("Enter each medicine as the bill and the pack print it. Leave out what you do not know: the check then says what is missing. It never takes a price from another strength or form.")}</p>
        <PhotoReader disabled={busy} onRead={addFromPhoto} />
        {caseId && (
          <div className="ds-form-actions">
            <button type="button" className="btn btn-secondary" onClick={fill} disabled={busy || filled !== null}>
              {filling ? tr("Reading your documents…") : tr("Fill in from your documents")}
            </button>
          </div>
        )}
        {fillError && <StatePanel kind="error" onRetry={fill}>{tr("Could not read the medicines of this case: {error}", { error: fillError })}</StatePanel>}
        {filled && (
          <StatePanel kind={filled.unsettled + filled.noRoom > 0 ? "warning" : "info"}>
            {tr("Lines filled in: {count}. Compare each one with your bill and correct it.", { count: filled.added })}
            {filled.unsettled > 0 && <> {tr("Medicines left out because their reading is not settled: {count}. Add them by hand from the bill.", { count: filled.unsettled })}</>}
            {filled.noRoom > 0 && <> {tr("Medicines left out because one check takes {max} lines: {count}.", { max: MAX_BILL_LINES, count: filled.noRoom })}</>}
          </StatePanel>
        )}
        <fieldset className="dc-bill-lines" disabled={busy}>
          <legend className="sr-only">{tr("Medicines on the bill")}</legend>
          <ol>
            {lines.map((line, i) => (
              <BillLineFields
                key={line.id}
                line={line}
                number={i + 1}
                onChange={(c) => change((all) => all.map((l) => (l.id === line.id ? edited(l, c) : l)))}
                onRemove={() => change((all) => (all.length > 1 ? all.filter((l) => l.id !== line.id) : [emptyLine(nextId.current++)]))}
              />
            ))}
          </ol>
          <div className="ds-form-actions">
            <button type="button" className="btn btn-secondary" disabled={lines.length >= MAX_BILL_LINES} onClick={() => change((all) => [...all, emptyLine(nextId.current++)])}>{tr("Add a medicine")}</button>
            <button type="button" className="btn btn-secondary" onClick={clear}>{tr("Clear all lines")}</button>
          </div>
          <label className="dc-confirm">
            <input type="checkbox" checked={confirmed} disabled={!ready} onChange={(e) => setConfirmed(e.target.checked)} />
            <span>{tr("I have compared these lines with my bill or pack and they are right.")}</span>
          </label>
        </fieldset>
        <div className="ds-form-actions">
          <button type="button" className="btn btn-primary" onClick={check} disabled={busy || !ready || !confirmed}>{api.loading ? tr("Checking…") : tr("Compare with the ceilings")}</button>
          {!ready && <span className="ds-hint">{tr("Enter at least one medicine, and settle the notes beside the lines.")}</span>}
        </div>
        {api.error && <StatePanel kind="error" onRetry={check}>{tr("Could not check the bill: {error}", { error: api.error })}</StatePanel>}
      </section>
      {api.data && <BillCheckResult result={api.data} lang={lang} />}
    </>
  );
};
