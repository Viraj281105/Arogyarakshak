"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import type { Translate } from "../../../i18n/format";
import { HOSPITAL_FIELDS, type FieldState, type Proposal, type SheetField } from "./sheetFields";

interface Props {
  id: string;
  field: SheetField;
  label: string;
  placeholder?: string;
  value: string;
  state: FieldState;
  proposals: Proposal[];
  onChange: (value: string) => void;
  onLeave: (left: boolean) => void;
}

function whereFrom(tr: Translate, p: Proposal): string {
  if (p.source === "case_fact") return tr("Details you confirmed for this case");
  if (p.source === "bill_total") return tr("Total of the lines read from your bill");
  return p.document ? tr("Read from {document}", { document: p.document }) : tr("Read from your document");
}

/** One box of the sheet. What the case proposes stays beside the box until the person says yes. */
export function SheetFieldInput({ id, field, label, placeholder, value, state, proposals, onChange, onLeave }: Props) {
  const tr = useT();
  const states: Record<FieldState, string> = {
    filled: tr("filled"),
    waiting: tr("waiting for your yes"),
    missing: tr("missing"),
    left_for_hospital: tr("left for the hospital"),
  };
  const isCost = field === "estimated_cost";
  const show = (p: Proposal) => (isCost ? `₹${Number(p.value).toLocaleString("en-IN")}` : p.value);
  return (
    <div className="ds-field">
      <label className="input-label" htmlFor={id}>
        {label}
        <span className={state === "waiting" || state === "missing" ? "ds-required" : "ds-optional"}>{states[state]}</span>
      </label>
      <input
        id={id}
        type="text"
        inputMode={isCost ? "decimal" : undefined}
        className="input-field"
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
      {state === "waiting" && (
        <ul className="ds-proposals">
          {proposals.map((p) => (
            <li key={`${p.source}-${p.value}`}>
              <span><strong>{show(p)}</strong> <span className="ds-hint">{whereFrom(tr, p)}</span></span>
              <button type="button" className="btn btn-secondary btn-compact" aria-label={tr("Yes, use {value} for {label}", { value: show(p), label })} onClick={() => onChange(p.value)}>
                {tr("Yes, use this")}
              </button>
            </li>
          ))}
        </ul>
      )}
      {HOSPITAL_FIELDS.includes(field) && state !== "filled" && (
        <label className="ds-hint">
          <input type="checkbox" checked={state === "left_for_hospital"} disabled={!!value.trim()} onChange={(e) => onLeave(e.target.checked)} />{" "}
          {tr("Leave this for the hospital to fill in")}
        </label>
      )}
    </div>
  );
}
