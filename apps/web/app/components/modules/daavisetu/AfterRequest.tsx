"use client";

import React, { useState } from "react";
import { useT } from "../../../i18n/useT";
import { InsurerQuestion } from "./InsurerQuestion";
import { RequestRefused } from "./RequestRefused";

/** What to do when the insurer or TPA answered the request with a question or a refusal. */
export function AfterRequest({ caseId, caseToken }: { caseId: string; caseToken?: string }) {
  const tr = useT();
  const [open, setOpen] = useState<"question" | "refused">("question");
  return (
    <>
      <div className="ds-form-actions" role="group" aria-label={tr("What did they answer?")}>
        <button type="button" className={`btn btn-compact ${open === "question" ? "btn-primary" : "btn-secondary"}`} aria-pressed={open === "question"} onClick={() => setOpen("question")}>
          {tr("They asked a question")}
        </button>
        <button type="button" className={`btn btn-compact ${open === "refused" ? "btn-primary" : "btn-secondary"}`} aria-pressed={open === "refused"} onClick={() => setOpen("refused")}>
          {tr("They refused the request")}
        </button>
      </div>
      {open === "question" ? <InsurerQuestion key={caseId} caseId={caseId} caseToken={caseToken} /> : <RequestRefused key={caseId} caseId={caseId} caseToken={caseToken} />}
    </>
  );
}
