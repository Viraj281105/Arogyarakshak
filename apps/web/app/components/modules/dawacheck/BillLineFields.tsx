"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import { asksPackSize, CONTENT_UNITS, isBlank, lineProblem, PRODUCTS, UNIT_LABEL, UNITS, type DraftLine } from "../../../lib/medicineBill";

/** One medicine of the bill. Every field can be corrected, including those filled in from a document. */
export const BillLineFields: React.FC<{
  line: DraftLine;
  number: number;
  onChange: (change: Partial<DraftLine>) => void;
  onRemove: () => void;
}> = ({ line, number, onChange, onRemove }) => {
  const tr = useT();
  const id = (field: string) => `dc-line-${line.id}-${field}`;
  const problem = isBlank(line) ? null : lineProblem(line);
  const field = (key: "name" | "strength" | "quantity" | "packSize" | "amount", label: string, placeholder: string, inputMode: "text" | "decimal", maxLength: number) => (
    <div className={`ds-field dc-line-${key}`}>
      <label className="input-label" htmlFor={id(key)}>{label}</label>
      <input
        id={id(key)}
        type="text"
        inputMode={inputMode}
        maxLength={maxLength}
        autoComplete="off"
        className="input-field"
        placeholder={placeholder}
        value={line[key]}
        onChange={(e) => onChange({ [key]: e.target.value })}
      />
    </div>
  );

  return (
    <li>
      <fieldset className="dc-line">
        <legend>{tr("Medicine {number}", { number })}</legend>
        <div className="dc-line-grid">
          {field("name", tr("Name on the bill"), "", "text", 200)}
          {field("strength", tr("Strength on the pack"), "500 mg", "text", 120)}
          <div className="ds-field dc-line-product">
            <label className="input-label" htmlFor={id("product")}>{tr("Kind of medicine")}</label>
            <select id={id("product")} className="select-field" value={line.product} onChange={(e) => onChange({ product: e.target.value })}>
              <option value="">{tr("Choose…")}</option>
              {PRODUCTS.map((p) => <option key={p.value} value={p.value}>{tr(p.label)}</option>)}
            </select>
          </div>
          {field("quantity", tr("Quantity bought"), "10", "decimal", 10)}
          <div className="ds-field">
            <label className="input-label" htmlFor={id("unit")}>{tr("Quantity is in")}</label>
            <select id={id("unit")} className="select-field" value={line.quantityUnit} onChange={(e) => onChange({ quantityUnit: e.target.value as DraftLine["quantityUnit"] })}>
              <option value="">{tr("Choose…")}</option>
              {UNITS.map((u) => <option key={u} value={u}>{tr(UNIT_LABEL[u])}</option>)}
            </select>
          </div>
          {asksPackSize(line.quantityUnit) && (
            <>
              {field("packSize", tr("One {unit} holds", { unit: tr(UNIT_LABEL[line.quantityUnit as keyof typeof UNIT_LABEL]) }), "10", "decimal", 10)}
              <div className="ds-field">
                <label className="input-label" htmlFor={id("packUnit")}>{tr("Contents are in")}</label>
                <select id={id("packUnit")} className="select-field" value={line.packUnit} onChange={(e) => onChange({ packUnit: e.target.value as DraftLine["packUnit"] })}>
                  <option value="">{tr("Choose…")}</option>
                  {CONTENT_UNITS.map((u) => <option key={u} value={u}>{tr(UNIT_LABEL[u])}</option>)}
                </select>
              </div>
            </>
          )}
          {field("amount", tr("Amount paid for this line (₹)"), "", "decimal", 11)}
        </div>
        <div className="ds-form-actions">
          <button type="button" className="btn btn-secondary btn-compact" onClick={onRemove} aria-label={tr("Remove medicine {number}", { number })}>{tr("Remove")}</button>
          {problem && <span className="ds-hint" role="status">{tr(problem)}</span>}
        </div>
      </fieldset>
    </li>
  );
};
