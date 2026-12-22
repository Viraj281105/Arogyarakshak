"use client";

import React, { useId, useRef, useState } from "react";
import { readCount } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import type { AuditResultItem } from "./types";

/** One whole question per unit, because the word order and gender differ between the languages. */
export const COUNT_QUESTIONS: Record<string, string> = {
  day: msg("How many days does this line cover?"),
  visit: msg("How many visits does this line cover?"),
  session: msg("How many sessions does this line cover?"),
  shift: msg("How many shifts does this line cover?"),
  bottle: msg("How many bottles does this line cover?"),
  hour: msg("How many hours does this line cover?"),
  unit: msg("How many units does this line cover?"),
  eye: msg("How many eyes does this line cover?"),
  tooth: msg("How many teeth does this line cover?"),
  quadrant: msg("How many quadrants does this line cover?"),
  arch: msg("How many arches does this line cover?"),
  site: msg("How many sites does this line cover?"),
  fraction: msg("How many fractions does this line cover?"),
};

export type SaveCount = (lineId: string, count: number | null) => Promise<void>;

/** Asks how many visits, days or eyes a line covers when its rate needs that and the bill does not say. */
export function LineCountForm({ line, onCount }: { line: AuditResultItem; onCount: SaveCount }) {
  const tr = useT();
  const id = useId();
  const box = useRef<HTMLInputElement>(null);
  const answer = line.count?.answer ?? null;
  const [text, setText] = useState(answer === null ? "" : String(answer));
  const [state, setState] = useState<"idle" | "saving" | "saved" | "removed">("idle");
  const [error, setError] = useState<string | null>(null);
  if (!line.count || !line.line_id) return null;
  const { unit, most } = line.count;

  const save = async (count: number | null) => {
    if (state === "saving") return;
    setState("saving");
    setError(null);
    try {
      await onCount(line.line_id!, count);
      setText(count === null ? "" : String(count));
      setState(count === null ? "removed" : "saved");
      // The remove button is gone now, so keyboard focus would be lost with it.
      if (count === null) box.current?.focus();
    } catch (err) {
      setState("idle");
      setError(tr("Could not save the number: {error}", { error: err instanceof Error ? err.message : String(err) }));
    }
  };

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    const count = readCount(text, most);
    if (count === null) {
      setState("idle");
      setError(tr("Enter a whole number from 1 to {most}.", { most }));
    } else {
      save(count);
    }
  };

  return (
    <form className="bn-count" onSubmit={submit} noValidate>
      <label htmlFor={id}>{tr(COUNT_QUESTIONS[unit] ?? COUNT_QUESTIONS.unit)}</label>
      <p id={`${id}-hint`}>
        {answer === null
          ? tr("Use the dates and details on your bill. If you are not sure, leave it and ask the hospital.")
          : tr("You gave this number. It is not stated on the bill.")}
      </p>
      <div className="bn-count-row">
        <input
          id={id}
          ref={box}
          type="text"
          inputMode="numeric"
          autoComplete="off"
          maxLength={4}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            setState((s) => (s === "saving" ? s : "idle"));
          }}
          aria-describedby={error ? `${id}-hint ${id}-error` : `${id}-hint`}
          aria-invalid={error ? true : undefined}
        />
        <button type="submit" className="btn btn-secondary btn-compact">{tr("Save the number")}</button>
        {answer !== null && (
          <button type="button" className="btn btn-secondary btn-compact" onClick={() => save(null)}>{tr("Remove the number")}</button>
        )}
      </div>
      <p role="status">
        {state === "saving" ? tr("Saving the number…") : state === "saved" ? tr("The number is saved.") : state === "removed" ? tr("The number is removed.") : ""}
      </p>
      {error && <p id={`${id}-error`} role="alert" className="bm-fact-problem">{error}</p>}
    </form>
  );
}
