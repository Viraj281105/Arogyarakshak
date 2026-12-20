"use client";

import React, { useState } from "react";
import { Language, translations } from "../../../translations";
import type { DisputeAuditResult } from "./types";
import { useT } from "../../../i18n/useT";
import { msg } from "../../../i18n/format";
import { saveBlob } from "../../../lib/download";
import { letterFile, printableLetter, withName, type LetterStep as Tier } from "../../../lib/letterExport";

/** IRDAI's official complaint portal. Nothing from the case is sent with the link. */
const BIMA_BHAROSA_URL = "https://bimabharosa.irdai.gov.in/";

const WHO: Record<Tier, string> = {
  gro: msg("Send first, to the insurer's Grievance Redressal Officer."),
  bimabharosa: msg("If the insurer does not resolve it, register this on IRDAI's Bima Bharosa portal."),
  ombudsman: msg("If it is still unresolved, use this statement for the Insurance Ombudsman complaint."),
};

/** The three statutory appeal drafts (insurer GRO, Bima Bharosa, Ombudsman) with copy, download and print. */
export function AppealDrafts({ result, currentLang }: { result: DisputeAuditResult; currentLang: Language }) {
  const tr = useT();
  const t = translations[currentLang].modules.bimanyay;
  const [activeTab, setActiveTab] = useState<Tier>("gro");
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);
  const [printBlocked, setPrintBlocked] = useState(false);
  // Stays in this component: filled into the letters here, never sent.
  const [name, setName] = useState("");

  const draftFor = (tier: Tier) =>
    withName(
      tier === "gro" ? result.level_1_gro_appeal : tier === "bimabharosa" ? result.level_2_bimabharosa_text : result.level_3_ombudsman_grounds,
      name
    );

  const handleDownload = () => {
    const { blob, filename } = letterFile(activeTab, draftFor(activeTab));
    saveBlob(blob, filename);
  };

  const handlePrint = () => {
    const page = window.open("", "_blank");
    setPrintBlocked(!page);
    if (!page) return;
    page.opener = null;
    page.document.write(printableLetter(draftFor(activeTab), currentLang));
    page.document.close();
    page.focus();
    page.print();
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(draftFor(activeTab));
      setCopyFailed(false);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setCopyFailed(true);
    }
  };

  const tabs: { id: Tier; label: string }[] = [
    { id: "gro", label: t.groTab },
    { id: "bimabharosa", label: t.bimaBharosaTab },
    { id: "ombudsman", label: t.ombudsmanTab },
  ];

  return (
    <section className="case-panel bn-card" aria-labelledby="bm-drafts-title">
      <div className="case-panel-head">
        <h3 id="bm-drafts-title">{tr("Appeal drafts, one per escalation step")}</h3>
      </div>
      <p className="bn-fine">{tr("Drafted by software from what you entered. Review and edit before sending; this is not legal advice.")}</p>

      <div className="ds-field">
        <label className="ds-label" htmlFor="bm-letter-name">{tr("Your name, as on the policy (optional)")}</label>
        <input id="bm-letter-name" className="input-field" autoComplete="name" maxLength={120} value={name} onChange={(e) => setName(e.target.value)} aria-describedby="bm-letter-name-hint" />
        <span id="bm-letter-name-hint" className="ds-hint">{tr("It is put in the letters on this device only. It is not sent or saved.")}</span>
      </div>

      <div className="bm-tiers" role="tablist" aria-label={tr("Escalation step")}>
        {tabs.map((tab, i) => (
          <button
            key={tab.id}
            id={`bm-tab-${tab.id}`}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.id}
            aria-controls="bm-draft-panel"
            className={`bm-tier ${activeTab === tab.id ? "is-active" : ""}`}
            onClick={() => {
              setActiveTab(tab.id);
              setCopied(false);
            }}
          >
            <span className="bm-tier-num" aria-hidden="true">
              {i + 1}
            </span>
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      <div id="bm-draft-panel" role="tabpanel" aria-labelledby={`bm-tab-${activeTab}`} className="bm-draft">
        <p className="bm-draft-who">{tr(WHO[activeTab])}</p>
        <article className="bn-letter">
          <pre tabIndex={0}>{draftFor(activeTab)}</pre>
        </article>
        <div className="bn-actions-row">
          <button type="button" className="btn btn-primary" onClick={handleDownload}>
            <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
              <path d="M12 4v11M7 10l5 5 5-5M5 20h14" />
            </svg>
            {tr("Download letter")}
          </button>
          <button type="button" className="btn btn-secondary" onClick={handlePrint}>{tr("Print or save as PDF")}</button>
          <button type="button" className="btn btn-secondary" onClick={() => void handleCopy()}>
            <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
              <path d="M8 8h11v12H8zM5 16V4h11" />
            </svg>
            {copied ? t.copied : t.copyDraft}
          </button>
          {activeTab === "bimabharosa" && (
            <a className="btn btn-secondary" href={BIMA_BHAROSA_URL} target="_blank" rel="noopener noreferrer">
              {tr("Open the Bima Bharosa portal (new tab)")}
            </a>
          )}
          {printBlocked && <span className="ds-hint" role="status">{tr("The print window was blocked. Download the letter instead.")}</span>}
          {copyFailed && <span className="ds-hint">{tr("Could not copy — select the text and copy it instead.")}</span>}
        </div>
      </div>
    </section>
  );
}
