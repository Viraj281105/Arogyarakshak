"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useT } from "../../../i18n/useT";
import { apiErrorMessage, apiFetch } from "../../../lib/apiFetch";
import { caseAuthHeaders } from "../../../hooks/useApi";
import { useCaseFacts } from "../../../hooks/useCaseFacts";
import { refusalFromFacts } from "../../../shared/api-client";
import { moduleHref } from "../../../shell/nav";
import { StatePanel } from "../../clinical/StatePanel";

/** Carries the confirmed details of a refused request to BimaNyay, and opens it. */
export function RequestRefused({ caseId, caseToken }: { caseId: string; caseToken?: string }) {
  const tr = useT();
  const router = useRouter();
  // A letter confirmed for this case is not typed again. What the person types here wins, also when they empty a field.
  const known = refusalFromFacts(useCaseFacts(caseId));
  const [typed, setTyped] = useState<typeof known>({});
  const { insurer = "", reason = "", date = "" } = { ...known, ...typed };
  const set = (key: keyof typeof known) => (e: { target: { value: string } }) => setTyped((now) => ({ ...now, [key]: e.target.value }));
  const fromCase = (key: keyof typeof known, value: string) => known[key] === value && <span className="ds-optional">{tr("from your case")}</span>;
  const [whole, setWhole] = useState<"yes" | "no" | "unsure">("unsure");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const open = async () => {
    setBusy(true);
    setError(null);
    try {
      const res = await apiFetch(`/api/v1/daavisetu/cases/${caseId}/claim/refused`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...caseAuthHeaders(caseToken) },
        body: JSON.stringify({
          insurer_name: insurer.trim() || null,
          reason: reason.trim() || null,
          letter_date: date || null,
          whole_amount_refused: whole === "unsure" ? null : whole === "yes",
        }),
      });
      if (!res.ok) throw new Error(await apiErrorMessage(res));
      router.push(moduleHref("bimanyay"));
    } catch (e) {
      setError(e instanceof Error ? e.message : "");
      setBusy(false);
    }
  };

  return (
    <div className="ds-after">
      <p className="ds-hint">{tr("Type only what the refusal says. Leave the rest empty; BimaNyay asks for what is missing.")}</p>
      <div className="ds-grid">
        <div className="ds-field">
          <label className="input-label" htmlFor="ds-ref-insurer">{tr("Insurance company")}{fromCase("insurer", insurer)}</label>
          <input id="ds-ref-insurer" className="input-field" maxLength={300} value={insurer} onChange={set("insurer")} />
        </div>
        <div className="ds-field">
          <label className="input-label" htmlFor="ds-ref-date">{tr("Date of the refusal")}{fromCase("date", date)}</label>
          <input id="ds-ref-date" type="date" className="input-field" value={date} onChange={set("date")} />
        </div>
      </div>
      <label className="input-label" htmlFor="ds-ref-reason">{tr("Reason they gave, in their words")}{fromCase("reason", reason)}</label>
      <textarea id="ds-ref-reason" className="textarea-field" rows={3} maxLength={4000} value={reason} onChange={set("reason")} />
      <label className="input-label" htmlFor="ds-ref-whole">{tr("Did they refuse the whole amount?")}</label>
      <select id="ds-ref-whole" className="input-field" value={whole} onChange={(e) => setWhole(e.target.value as typeof whole)}>
        <option value="unsure">{tr("Not sure")}</option>
        <option value="yes">{tr("Yes")}</option>
        <option value="no">{tr("No")}</option>
      </select>
      <button type="button" className="btn btn-primary" disabled={busy} onClick={() => void open()}>
        {busy ? tr("Opening BimaNyay…") : tr("Check this refusal in BimaNyay")}
      </button>
      <p className="ds-hint">{tr("The details you confirmed on the sheet go with it, so you do not type them again.")}</p>
      {error && <StatePanel kind="error">{tr("Could not open BimaNyay with this case: {error}", { error })}</StatePanel>}
    </div>
  );
}
