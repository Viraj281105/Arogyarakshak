"use client";

import React, { useEffect, useRef, useState } from "react";
import { useT } from "../../../i18n/useT";
import { sendPaper, toPaperError } from "../../../lib/casePaper";
import { LETTER_EXTENSIONS, RETRYABLE, type LetterReadError } from "../../../lib/denialLetter";
import { PHOTO_KINDS, PHOTO_PROBLEMS, photoMessages, type PhotoKind, type PhotoMedicine, type PhotoMessage, type PhotoRead } from "../../../lib/medicineBill";
import { StatePanel } from "../../clinical/StatePanel";

type Phase = { name: "idle" } | { name: "reading" } | { name: "error"; error: LetterReadError } | { name: "done"; messages: PhotoMessage[] };

/**
 * A photo of one strip or of a printed prescription becomes lines of the bill check (plan item M4, ADR-078). The photo is read and
 * discarded. `onRead` takes the medicines and says how many it had room for; nothing is compared until each value is ticked.
 */
export const PhotoReader: React.FC<{ disabled: boolean; onRead: (medicines: readonly PhotoMedicine[]) => number }> = ({ disabled, onRead }) => {
  const tr = useT();
  const [kind, setKind] = useState<PhotoKind>("pack");
  const [file, setFile] = useState<File | null>(null);
  const [phase, setPhase] = useState<Phase>({ name: "idle" });
  const input = useRef<HTMLInputElement>(null);
  const running = useRef<AbortController | null>(null);
  // The reading takes seconds and lines may be typed meanwhile: hand over to the panel as it is then, not as it was at the start.
  const handOver = useRef(onRead);
  useEffect(() => {
    handOver.current = onRead;
  }, [onRead]);
  useEffect(() => () => running.current?.abort(), []);

  const reading = phase.name === "reading";
  const read = async () => {
    if (!file || reading || disabled) return;
    const controller = new AbortController();
    running.current = controller;
    setPhase({ name: "reading" });
    try {
      const answer = await sendPaper<PhotoRead>("/api/v1/dawacheck/medicines/read", { kind }, file, controller.signal);
      if (controller.signal.aborted) return;
      setPhase({ name: "done", messages: photoMessages(answer, kind, handOver.current(answer.medicines ?? [])) });
      setFile(null);
      if (input.current) input.current.value = ""; // so the next strip can be chosen, and the same photo is not added twice
    } catch (e) {
      if (!controller.signal.aborted) setPhase({ name: "error", error: toPaperError(e) });
    }
  };

  return (
    <fieldset className="dc-line" disabled={disabled || reading}>
      <legend>{tr("Read from a photo")}</legend>
      <p className="bn-fine">{tr("Photograph one strip, box or bottle on the side with the ingredients and the price, or a printed prescription. Handwriting is not read. We do not keep your photo.")}</p>
      <div className="dc-line-grid">
        <div className="ds-field">
          <label className="input-label" htmlFor="dc-photo-kind">{tr("What does the photo show?")}</label>
          <select id="dc-photo-kind" className="select-field" value={kind} onChange={(e) => setKind(e.target.value as PhotoKind)}>
            {PHOTO_KINDS.map((k) => <option key={k.value} value={k.value}>{tr(k.label)}</option>)}
          </select>
        </div>
        <div className="ds-field">
          <label className="input-label" htmlFor="dc-photo-file">{tr("The photo (or a PDF or text file)")}</label>
          <input
            ref={input}
            id="dc-photo-file"
            type="file"
            className="input-field"
            accept={LETTER_EXTENSIONS.join(",")}
            onChange={(e) => {
              setFile(e.target.files?.[0] ?? null);
              setPhase({ name: "idle" });
            }}
          />
        </div>
      </div>
      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={read} disabled={!file}>{reading ? tr("Reading your photo…") : tr("Read this photo")}</button>
      </div>
      <div aria-live="polite">
        {reading && <StatePanel kind="loading">{tr("Reading your photo. This can take a minute.")}</StatePanel>}
        {phase.name === "error" && (
          <StatePanel kind="error" onRetry={RETRYABLE.includes(phase.error.kind) ? read : undefined} retryLabel={tr("Try again")}>
            {tr(PHOTO_PROBLEMS[phase.error.kind as keyof typeof PHOTO_PROBLEMS] ?? phase.error.message, phase.error.vars)}
          </StatePanel>
        )}
        {phase.name === "done" && phase.messages.map((m) => (
          <StatePanel key={m.text} kind={m.warning ? "warning" : "info"}>
            <p>{tr(m.text, m.vars)}</p>
            {m.lines && <ul>{m.lines.map((line, i) => <li key={i}>{line}</li>)}</ul>}
          </StatePanel>
        ))}
      </div>
    </fieldset>
  );
};
