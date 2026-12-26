"use client";

import React, { useState } from "react";
import { NONE_FITS } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import type { AuditResultItem } from "./types";

/** Sentences the server sends as the reason a line was not compared, marked here so they are translated. */
export const CHOICE_REASONS = [
  msg("The CGHS list has rows that may fit this line. Choose the one that matches your bill to compare it."),
  msg("You said that none of the suggested CGHS rows fits this line, so it was not compared."),
  msg("Some Hindi or Marathi words on this line are not in our list, so it was not compared."),
];

export type SaveChoice = (lineId: string, code: string | null) => Promise<void>;

/** The CGHS rows that may fit one bill line. Nothing is compared until the person picks one, and every answer can be changed. */
export function CghsRowPicker({ line, onChoose }: { line: AuditResultItem; onChoose: SaveChoice }) {
  const tr = useT();
  const [state, setState] = useState<"idle" | "saving" | "saved">("idle");
  const [error, setError] = useState<string | null>(null);
  const rows = line.candidates ?? [];
  if (rows.length === 0 || !line.line_id) return null;

  const choose = async (code: string | null) => {
    if (state === "saving" || code === (line.choice ?? null)) return;
    setState("saving");
    setError(null);
    try {
      await onChoose(line.line_id!, code);
      setState("saved");
    } catch (err) {
      setState("idle");
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const summary =
    line.choice === NONE_FITS
      ? tr("You said none of these rows fits. Change your answer")
      : line.choice
        ? tr("You chose this row. Change your answer")
        : tr("Choose the CGHS row for this line ({count} may fit)", { count: rows.length });

  return (
    <details className="bn-pick">
      <summary>{summary}</summary>
      <p>{tr("Pick the row that says the same thing as your bill. If you are not sure, leave it and ask the hospital.")}</p>
      <div role="group" aria-label={tr("CGHS rows that may fit {item}", { item: line.item_name })} className="bn-pick-rows">
        {rows.map((row) => (
          <button key={row.code} type="button" className="bn-pick-row" aria-pressed={line.choice === row.code} onClick={() => choose(row.code)}>
            <span>{row.name}</span>
            <small className="code-tabular">
              {row.code} · ₹{row.rate.toLocaleString("en-IN")} {row.unit}
            </small>
          </button>
        ))}
        <button type="button" className="bn-pick-row" aria-pressed={line.choice === NONE_FITS} onClick={() => choose(NONE_FITS)}>
          {tr("None of these fits")}
        </button>
        {line.choice && (
          <button type="button" className="bn-pick-row" onClick={() => choose(null)}>
            {tr("Remove my answer")}
          </button>
        )}
      </div>
      <p role="status">
        {state === "saving" ? tr("Saving your choice…") : state === "saved" ? tr("Your choice is saved.") : ""}
      </p>
      {error && <p role="alert" className="bm-fact-problem">{tr("Could not save your choice: {error}", { error })}</p>}
    </details>
  );
}
