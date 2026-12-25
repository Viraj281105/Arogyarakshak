"use client";

import React from "react";
import type { KindTotal, LineKind } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";

export const KIND_LABELS: Record<LineKind, string> = {
  room: msg("Room, nursing and food"),
  doctor: msg("Doctor visits"),
  treatment: msg("Operations and treatment"),
  tests: msg("Tests and scans"),
  medicines: msg("Medicines"),
  supplies: msg("Supplies and equipment"),
  implants: msg("Implants"),
  fees: msg("Registration, records and ambulance"),
  unsorted: msg("Not sorted"),
};

/** What each kind of charge adds up to. Nothing to show for a bill with one kind only. */
export function MoneyByKind({ groups }: { groups?: KindTotal[] }) {
  const tr = useT();
  if (!groups || groups.length < 2) return null;
  const most = Math.max(1, ...groups.map((g) => g.amount));
  return (
    <section className="bn-kinds" aria-labelledby="bn-kinds-title">
      <h4 id="bn-kinds-title">{tr("Where the money went")}</h4>
      <p className="bn-fine">{tr("Sorted by the words on each line, so a line can be in the wrong group. No amount is changed.")}</p>
      <ul>
        {groups.map((g) => (
          <li key={g.kind}>
            <span>{tr(KIND_LABELS[g.kind])} <span className="bn-fine">({tr("Lines: {count}", { count: g.lines })})</span></span>
            <span className="code-tabular">₹{g.amount.toLocaleString("en-IN")}</span>
            <span className="bn-kinds-bar" aria-hidden="true" style={{ width: `${((g.amount / most) * 100).toFixed(1)}%` }} />
          </li>
        ))}
      </ul>
    </section>
  );
}
