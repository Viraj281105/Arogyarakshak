"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import { asksPackSize, CONTENT_UNITS, isBlank, lineProblem, PHOTO_RIGHT, PRODUCTS, settled, UNIT_LABEL, UNITS, type DraftLine, type PhotoField } from "../../../lib/medicineBill";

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
        aria-describedby={line.photo?.[key as PhotoField] ? id(`${key}-photo`) : undefined}
        onChange={(e) => onChange({ [key]: e.target.value })}
      />
    </div>
  );
  // Read from a photo: the words stand beside the value, and each value gets its own tick (ADR-078).
  const fromPhoto = (["name", "strength", "amount"] as const).flatMap((key) => (line.photo?.[key] ? [{ key, ...line.photo[key] }] : []));
  const LABEL: Record<PhotoField, string> = { name: tr("Name on the bill"), strength: tr("Strength on the pack"), amount: tr("Amount paid for this line (₹)") };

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
        {fromPhoto.length > 0 && (
          <ul className="dc-photo" aria-label={tr("Read from your photo")}>
            {fromPhoto.map(({ key, words, choices, right }) => (
              <li key={key} id={id(`${key}-photo`)}>
                <p className="ds-hint">{LABEL[key]}</p>
                {words && !(key === "strength" && words === line.photo?.name?.words) && <blockquote className="bm-fact-quote">{words}</blockquote>}
                {key === "amount" && <p className="bn-fine">{tr("The pack prints the highest price allowed (MRP). If you paid another amount, write that amount instead.")}</p>}
                {choices.length > 0 ? (
                  <div role="group" aria-label={`${LABEL[key]}: ${tr("The photo gives more than one. Which one is right?")}`}>
                    <p>{tr("The photo gives more than one. Which one is right?")}</p>
                    <div className="ds-form-actions">
                      {choices.map((value) => (
                        <button key={value} type="button" className="btn btn-secondary btn-compact" onClick={() => onChange({ [key]: value })}>{key === "amount" ? `₹${value}` : value}</button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <label className="bm-fact-tick">
                    <input type="checkbox" checked={right} onChange={(e) => onChange(settled(line, key, e.target.checked))} />
                    <span>{tr(PHOTO_RIGHT[key])}: <strong>{key === "amount" ? `₹${line.amount}` : line[key]}</strong></span>
                  </label>
                )}
              </li>
            ))}
          </ul>
        )}
        <div className="ds-form-actions">
          <button type="button" className="btn btn-secondary btn-compact" onClick={onRemove} aria-label={tr("Remove medicine {number}", { number })}>{tr("Remove")}</button>
          {problem && <span className="ds-hint" role="status">{tr(problem)}</span>}
        </div>
      </fieldset>
    </li>
  );
};
