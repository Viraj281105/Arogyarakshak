"use client";

import React, { useState } from "react";
import { Language, translations } from "../../../translations";
import type { DisputeAuditResult } from "./types";
import { useT } from "../../../i18n/useT";
import { msg } from "../../../i18n/format";
import { withName, type LetterStep } from "../../../lib/letterExport";
import { LetterActions } from "./LetterActions";

type Tier = Exclude<LetterStep, "reply">;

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
  // Stays in this component: filled into the letters here, never sent.
  const [name, setName] = useState("");

  const draftFor = (tier: Tier) =>
    withName(
      tier === "gro" ? result.level_1_gro_appeal : tier === "bimabharosa" ? result.level_2_bimabharosa_text : result.level_3_ombudsman_grounds,
      name
    );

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
            onClick={() => setActiveTab(tab.id)}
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
        <LetterActions key={activeTab} letter={draftFor(activeTab)} step={activeTab} currentLang={currentLang} />
      </div>
    </section>
  );
}
