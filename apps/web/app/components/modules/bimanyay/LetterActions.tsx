"use client";

import React, { useState } from "react";
import { Language, translations } from "../../../translations";
import { useT } from "../../../i18n/useT";
import { saveBlob } from "../../../lib/download";
import { letterFile, printableLetter, printPage, type LetterStep } from "../../../lib/letterExport";

/** IRDAI's official complaint portal. Nothing from the case is sent with the link. */
const BIMA_BHAROSA_URL = "https://bimabharosa.irdai.gov.in/";

/** A letter, and the ways to take it out of the app. Nothing here sends it. */
export function LetterActions({ letter, step, currentLang }: { letter: string; step: LetterStep; currentLang: Language }) {
  const tr = useT();
  const t = translations[currentLang].modules.bimanyay;
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);
  const [printBlocked, setPrintBlocked] = useState(false);

  const handleDownload = () => {
    const { blob, filename } = letterFile(step, letter);
    saveBlob(blob, filename);
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(letter);
      setCopyFailed(false);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setCopyFailed(true);
    }
  };

  return (
    <>
      <article className="bn-letter">
        <pre tabIndex={0}>{letter}</pre>
      </article>
      <div className="bn-actions-row">
        <button type="button" className="btn btn-primary" onClick={handleDownload}>
          <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
            <path d="M12 4v11M7 10l5 5 5-5M5 20h14" />
          </svg>
          {tr("Download letter")}
        </button>
        <button type="button" className="btn btn-secondary" onClick={() => setPrintBlocked(!printPage(printableLetter(letter, currentLang)))}>{tr("Print or save as PDF")}</button>
        <button type="button" className="btn btn-secondary" onClick={() => void handleCopy()}>
          <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
            <path d="M8 8h11v12H8zM5 16V4h11" />
          </svg>
          {copied ? t.copied : t.copyDraft}
        </button>
        {step === "bimabharosa" && (
          <a className="btn btn-secondary" href={BIMA_BHAROSA_URL} target="_blank" rel="noopener noreferrer">
            {tr("Open the Bima Bharosa portal (new tab)")}
          </a>
        )}
        {printBlocked && <span className="ds-hint" role="status">{tr("The print window was blocked. Download the letter instead.")}</span>}
        {copyFailed && <span className="ds-hint">{tr("Could not copy — select the text and copy it instead.")}</span>}
      </div>
    </>
  );
}
