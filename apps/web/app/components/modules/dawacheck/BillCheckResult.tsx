"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import { TONE_CLASS } from "../../../lib/labels";
import { reasonText, rupeeText, saltNote, unitLabel, type BillCheckResult as Result } from "../../../lib/medicineBill";

/** The total, the lines it is the sum of, and beside it every line that was left out and why. */
export const BillCheckResult: React.FC<{ result: Result }> = ({ result }) => {
  const tr = useT();
  const compared = result.lines.filter((l) => l.status !== "NOT_COMPARED");
  const left = result.lines.filter((l) => l.status === "NOT_COMPARED");

  return (
    <section className="case-panel bn-card" aria-labelledby="dc-bill-result-title">
      <h3 id="dc-bill-result-title">{tr("What the check found")}</h3>
      <dl className="ds-summary" role="status">
        <div>
          <dt>{tr("Paid above the ceilings, in total")}</dt>
          <dd>{compared.length > 0 ? rupeeText(result.total_above) : tr("No line could be compared")}</dd>
        </div>
        <div>
          <dt>{tr("Lines not compared")}</dt>
          <dd>{tr("{count} of {total}", { count: result.lines_not_compared, total: result.lines.length })}</dd>
        </div>
      </dl>
      {compared.length > 0 && left.length > 0 && <p className="bn-notice is-warning">{tr("The total leaves out the lines that were not compared. It says nothing about them.")}</p>}

      {compared.length > 0 && (
        <div className="table-wrapper" tabIndex={0} role="region" aria-label={tr("Lines compared with their ceiling")}>
          <table className="dc-bill-table">
            <thead>
              <tr>
                <th scope="col">{tr("Medicine")}</th>
                <th scope="col">{tr("You paid")}</th>
                <th scope="col">{tr("Ceiling, before tax")}</th>
                <th scope="col">{tr("Ceiling plus 5% for tax")}</th>
                <th scope="col">{tr("Above by")}</th>
              </tr>
            </thead>
            <tbody>
              {compared.map((l) => (
                <tr key={l.line}>
                  <th scope="row">
                    <span className="dc-med-name">{l.line}. {l.name}</span>
                    {l.listed_as && <span className="bn-fine">{tr("Listed as: {row}", { row: `${l.listed_as.name}, ${l.listed_as.strength}, ${l.listed_as.form}` })}</span>}
                    {l.salt_in_name && <span className="bn-fine">{saltNote(l, tr)}</span>}
                    {l.notification && <span className="bn-fine">{l.notification}</span>}
                    {l.special_pack_order && (
                      <span className="bn-fine">{tr("Some packs of this medicine with special features, for example a dual chamber bag, have a higher ceiling of their own ({order}). It is not used here, so check the pack.", { order: l.special_pack_order })}</span>
                    )}
                    <span className={TONE_CLASS[l.status === "ABOVE" ? "danger" : "success"]}>{l.status === "ABOVE" ? tr("Above ceiling") : tr("At or under the ceiling")}</span>
                  </th>
                  <td>{rupeeText(l.amount_paid)}</td>
                  <td>
                    {rupeeText(l.ceiling_for_line)}
                    <span className="bn-fine">{tr("{units} × {price} per {unit}", { units: l.units ?? "", price: rupeeText(l.ceiling_per_unit), unit: unitLabel(l.ceiling_unit, tr) })}</span>
                  </td>
                  <td>{rupeeText(l.allowed_with_tax)}</td>
                  <td>{rupeeText(l.above_by)}</td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr>
                <th scope="row" colSpan={4}>{tr("Total above, the sum of the lines shown")}</th>
                <td>{rupeeText(result.total_above)}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      )}

      {left.length > 0 && (
        <>
          <h4>{tr("Not compared, and what would settle it")}</h4>
          <ul className="dc-meds">
            {left.map((l) => (
              <li key={l.line} className="dc-med is-blocked">
                <strong className="dc-med-name">{l.line}. {l.name}</strong>
                <span className="dc-med-reason">{reasonText(l, tr)}</span>
                {l.salt_in_name && <span className="bn-fine">{saltNote(l, tr)}</span>}
                {(l.official_rows ?? []).length > 0 && (
                  <div className="bn-fine">
                    {tr("In the list:")}
                    <ul>
                      {(l.official_rows ?? []).map((r) => <li key={`${r.name}|${r.strength}|${r.form}|${r.unit}`}>{[r.name, r.strength, r.form, r.unit].filter(Boolean).join(", ")}</li>)}
                    </ul>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </>
      )}

      {result.reference_outdated && <p className="bn-notice is-warning">{tr("The price list used here is out of date. NPPA has probably published newer ceilings.")}</p>}
      <p className="bn-fine">{tr("The list has {count} ceilings: those effective 1 April 2026, a few of them changed by later orders up to 2 November 2026. An older bill had other ceilings. They do not include tax, so a line is called above only when it is more than the ceiling plus 5%.", { count: result.reference_entry_count })}</p>
      <p className="bn-fine">{tr("Above the ceiling is a difference in price, not a finding of wrongdoing. Check the price on Pharma Sahi Daam and ask the seller to explain it first.")}</p>
    </section>
  );
};
