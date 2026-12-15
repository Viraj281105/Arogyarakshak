"use client";

import React, { useEffect, useRef, useState } from "react";
import { StatePanel } from "../../clinical/StatePanel";
import { useT } from "../../../i18n/useT";
import {
  LETTER_EXTENSIONS,
  RETRYABLE,
  type LetterReadError,
  checkLetterFile,
  readDenialLetterPatiently,
  toLetterError,
  type DenialLetterRead,
} from "../../../lib/denialLetter";

const FACT_COUNT = 9;

type Phase = { name: "idle" } | { name: "reading" } | { name: "error"; error: LetterReadError } | { name: "done"; result: DenialLetterRead };

interface LetterUploadProps {
  /** Called with what was read. The values are proposals: nothing is applied to the form from here. */
  onRead: (result: DenialLetterRead | null) => void;
}

/** Optional first step of the BimaNyay form: upload the insurer's rejection letter to see what can be read from it.
 *  Typing the details by hand always works; this never blocks or fills the form on its own. */
export const LetterUpload: React.FC<LetterUploadProps> = ({ onRead }) => {
  const tr = useT();
  const inputRef = useRef<HTMLInputElement>(null);
  const [phase, setPhase] = useState<Phase>({ name: "idle" });
  const [file, setFile] = useState<File | null>(null);
  // Set while the reader is busy and we are waiting to try again by ourselves.
  const [waiting, setWaiting] = useState<{ seconds: number; attempt: number; attempts: number } | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  // Leaving the page ends any wait and sends nothing more.
  useEffect(() => () => abortRef.current?.abort(), []);

  const reading = phase.name === "reading";
  // A bad file must be replaced; a busy server or a dropped connection can simply be tried again.
  const canRead = !!file && !reading && phase.name !== "done" && (phase.name !== "error" || RETRYABLE.includes(phase.error.kind));

  const choose = (picked: File | null) => {
    setFile(picked);
    onRead(null);
    if (!picked) return setPhase({ name: "idle" });
    const problem = checkLetterFile(picked);
    setPhase(problem ? { name: "error", error: problem } : { name: "idle" });
  };

  const read = async () => {
    if (!file || reading) return;
    setPhase({ name: "reading" });
    setWaiting(null);
    const controller = new AbortController();
    abortRef.current = controller;
    try {
      const result = await readDenialLetterPatiently(file, {
        signal: controller.signal,
        onWait: (seconds, attempt, attempts) => setWaiting({ seconds, attempt, attempts }),
      });
      setPhase({ name: "done", result });
      onRead(result);
    } catch (e) {
      if ((e as Error)?.name === "AbortError") return; // the page was left: nothing to show
      setPhase({ name: "error", error: toLetterError(e) });
    } finally {
      setWaiting(null);
    }
  };

  const reset = () => {
    setFile(null);
    setPhase({ name: "idle" });
    onRead(null);
    if (inputRef.current) inputRef.current.value = "";
    inputRef.current?.focus();
  };

  const found = phase.name === "done" ? Object.values(phase.result.facts).filter((f) => f.state === "found").length : 0;

  return (
    <section className="bm-group bm-letter" aria-labelledby="bm-letter-title">
      <h4 id="bm-letter-title" className="bm-letter-title">{tr("Start from your rejection letter (optional)")}</h4>
      <p className="bn-fine">
        {tr("Upload the insurer's letter and we will show what we can read from it. You check every value before it is used. Or skip this and type the details below; that always works.")}
      </p>

      <div className="ds-field">
        <label className="input-label" htmlFor="bm-letter-file">{tr("Rejection letter (PDF, photo or text file)")}</label>
        <input
          id="bm-letter-file"
          ref={inputRef}
          type="file"
          className="input-field"
          accept={LETTER_EXTENSIONS.join(",")}
          disabled={reading}
          aria-describedby="bm-letter-keep"
          onChange={(e) => choose(e.target.files?.[0] ?? null)}
        />
        <p id="bm-letter-keep" className="bn-fine">{tr("We do not keep your letter. It is read and then discarded.")}</p>
      </div>

      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={read} disabled={!canRead}>
          {reading ? (<><span className="spinner" aria-hidden="true" />{tr("Reading your letter…")}</>) : tr("Read my letter")}
        </button>
        {phase.name === "done" && (
          <button type="button" className="btn btn-ghost" onClick={reset}>{tr("Choose a different letter")}</button>
        )}
      </div>

      <div aria-live="polite">
        {reading && (
          <StatePanel kind="loading">
            {waiting
              ? tr("The letter reader is busy with another letter. Trying again in {seconds} seconds (attempt {attempt} of {attempts}).", waiting)
              : tr("Reading your letter. A photo can take a few seconds.")}
          </StatePanel>
        )}
        {phase.name === "error" && (
          <StatePanel kind="error" onRetry={RETRYABLE.includes(phase.error.kind) ? read : undefined}>
            {tr(phase.error.message, phase.error.vars)}
            {phase.error.kind === "busy" && phase.error.retryAfter ? ` ${tr("Try again in about {seconds} seconds.", { seconds: phase.error.retryAfter })}` : ""}
          </StatePanel>
        )}
        {phase.name === "done" && phase.result.status === "unreadable" && (
          <StatePanel kind="warning">{tr("We could not read text from this document. A clearer photo or a text PDF usually helps.")} {tr("You can type the details below instead.")}</StatePanel>
        )}
        {phase.name === "done" && phase.result.status !== "unreadable" && (
          <StatePanel kind="success">
            {tr("We read {found} of {total} facts from your letter.", { found, total: FACT_COUNT })}{" "}
            {phase.result.status === "partly_read" ? `${tr("We could only read part of this document, so some facts may be missing.")} ` : ""}
            {tr("Nothing has been filled in for you. Check each one below.")}
          </StatePanel>
        )}
      </div>
    </section>
  );
};
