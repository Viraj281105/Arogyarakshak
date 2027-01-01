"use client";

import React, { useState } from "react";
import dynamic from "next/dynamic";
import { Language, translations } from "../../translations";
import { useApi, caseAuthHeaders } from "../../hooks/useApi";
import { StatePanel } from "../clinical/StatePanel";
import { LazyPanel } from "../LazyPanel";
import { LazyModulePlan } from "../actions/LazyModulePlan";
import { PatientIllustration } from "../illustrations/Illustrations";
import { EvidenceBadge, StatusBadge } from "../ui/Badges";
import { useT } from "../../i18n/useT";
import { msg } from "../../i18n/format";
import { stateToKeep, withAnswer, type Household, type QuestionKey } from "./schemesetu/household";
import { STATES } from "./schemesetu/states";
import { useCaseFacts } from "../../hooks/useCaseFacts";
import { saveClaimFacts } from "../../lib/claimFactsApi";
import { factValue } from "../../shared/api-client";

const HouseholdCheck = dynamic(() => import("./schemesetu/HouseholdCheck").then((m) => m.HouseholdCheck), {
  loading: () => <LazyPanel minHeight="14rem" />,
});

const TreatmentSearch = dynamic(() => import("./schemesetu/TreatmentSearch").then((m) => m.TreatmentSearch), {
  loading: () => <LazyPanel minHeight="10rem" />,
});

// POST /api/v1/schemesetu/eligibility/reasoning -> schemesetu.reasoning_agent.EligibilityReasoning.
interface ReasoningStep {
  criterion: string;
  scheme: string;
  threshold_or_rule: string;
  applicant_value: string;
  determinative: boolean;
  /** null when the criterion cannot decide the verdict or its input is not collected. */
  satisfied: boolean | null;
}
interface EligibilityReasoningResponse {
  reasoning_trace: ReasoningStep[];
  criteria_considered: string[];
  non_determinative_factors: string[];
  criteria_not_considered: string[];
}

function stepOutcome(step: ReasoningStep): string {
  if (!step.determinative) return msg("Recorded, cannot change the result");
  if (step.satisfied === true) return "Met";
  if (step.satisfied === false) return msg("Not met");
  return msg("Not decided (input not collected)");
}

// --- API Response Type (matching backend SchemeResult schema) ---
interface SchemeSource {
  url: string;
  document: string;
  publisher: string;
  date: string | null;
  page_warning?: string | null;
}

interface SchemeResult {
  scheme_name: string;
  estimated_eligibility: "eligible" | "ineligible" | "ambiguous";
  reason: string;
  /** How to claim when eligible; how to verify when ambiguous. */
  claim_guide_steps: string[];
  criteria_evaluated: string[];
  /** Recorded but never decisive: neither scheme defines an official income ceiling. */
  non_determinative_factors: string[];
  /** Factors the engine does not check; the determination stays provisional. */
  criteria_not_evaluated: string[];
  is_provisional: boolean;
  criteria_provenance: string;
  sources: SchemeSource[];
}

// PUT /api/v1/schemesetu/cases/{case_id}/income-profile (#92)
interface IncomeProfileSaveResult {
  background_eligibility: "queued" | "not_ready" | "not_triggered";
  missing_context: string[];
  trigger: { status: "FIRE" | "NO_CHANGE" | "INSUFFICIENT_EVIDENCE"; income_role: string };
}

interface SchemeSetuViewProps {
  currentLang: Language;
  caseId?: string | null;
  caseToken?: string;
}

// What is checked, from schemesetu/thresholds.py (PIB pages read 2026-09-13, the Maharashtra orders 2026-12-29).
const SCHEMES_CHECKED = [
  {
    name: "AB PM-JAY (Ayushman Bharat)",
    where: msg("Every state that takes part"),
    basis:
      msg("Families listed under SECC-2011 or a state-verified database, ASHA / Anganwadi families, everyone aged 70 or above and, in Maharashtra, families with an Antyodaya ration card. No income ceiling."),
    decided: msg("Decided by any of these: someone aged 70 or above, an ASHA or Anganwadi worker or helper in the family, an Antyodaya ration card in Maharashtra, or what the official list says. We cannot look at the list for you."),
    source: msg("PIB, written reply in the Lok Sabha, 28 Mar 2025"),
  },
  {
    name: "MJPJAY (Mahatma Jyotirao Phule Jan Arogya Yojana)",
    where: msg("Maharashtra"),
    basis: msg("Families in Maharashtra with a ration card of any colour or a domicile certificate, with ₹5 lakh cover per family per year."),
    decided: msg("Decided by the state you live in, a ration card from Maharashtra and a few special groups. Nothing is checked against documents."),
    source: msg("Maharashtra order (GR) of 28 July 2023"),
  },
];

const ANSWERS = [
  ["unknown", msg("Not sure")],
  ["yes", msg("Yes")],
  ["no", msg("No")],
] as const;
type Answer = (typeof ANSWERS)[number][0];

/** "state_of_residence" -> "State of residence"; prose entries pass through. */
const humanize = (s: string) => (/^[a-z_]+$/.test(s) ? s.charAt(0).toUpperCase() + s.slice(1).replace(/_/g, " ") : s);

export const SchemeSetuView: React.FC<SchemeSetuViewProps> = ({ currentLang, caseId, caseToken }) => {
  const tr = useT();
  const t = translations[currentLang].modules.schemesetu;
  const api = useApi<SchemeResult[]>();
  // Empty by default: pre-filled values were submitted verbatim by users who did not
  // edit them, producing determinations about a fabricated person.
  const [income, setIncome] = useState("");
  const [state, setState] = useState("");
  // What another module was told (ADR-084). It stands in the fields below and can be changed there.
  const knownState = factValue(useCaseFacts(caseId), "home_state") ?? "";
  const [stateNotSaved, setStateNotSaved] = useState(false);
  const [category, setCategory] = useState("");
  const [medicalNeed, setMedicalNeed] = useState("");
  // "Not sure" is not sent: the rules then leave PM-JAY undecided instead of assuming "no".
  const [senior, setSenior] = useState<Answer>("unknown");
  const [healthWorker, setHealthWorker] = useState<Answer>("unknown");
  const [onList, setOnList] = useState<Answer>("unknown");
  const [rationCard, setRationCard] = useState<Answer>("unknown");
  const [antyodaya, setAntyodaya] = useState<Answer>("unknown");
  const [specialGroup, setSpecialGroup] = useState<Answer>("unknown");
  const pmjayAnswers = {
    ...(senior === "unknown" ? {} : { has_member_aged_70_or_above: senior === "yes" }),
    ...(healthWorker === "unknown" ? {} : { is_asha_or_anganwadi_family: healthWorker === "yes" }),
    // These four are always sent, so this check and the questions above it never disagree (ADR-068).
    on_pmjay_list: onList === "unknown" ? "not_sure" : onList,
    maharashtra_ration_card: rationCard === "unknown" ? "not_sure" : rationCard,
    antyodaya_ration_card: antyodaya === "unknown" ? "not_sure" : antyodaya,
    maharashtra_special_group: specialGroup === "unknown" ? "not_sure" : specialGroup,
  };
  const [hasChecked, setHasChecked] = useState(false);
  // Opt-in, unchecked by default: income is stored against a case only when the patient asks.
  const [saveToCase, setSaveToCase] = useState(false);
  const profileApi = useApi<IncomeProfileSaveResult>();
  const reasoningApi = useApi<EligibilityReasoningResponse>();

  const handleReasoning = async () => {
    if (!canCheck) return;
    await reasoningApi.execute("/api/v1/schemesetu/eligibility/reasoning", {
      body: {
        income: incomeVal,
        location_state: formState,
        ...(category ? { category } : {}),
        medical_need: medicalNeed.trim(),
        ...pmjayAnswers,
      },
    });
  };

  const household: Household = {
    location_state: state,
    has_maharashtra_ration_card: rationCard,
    has_antyodaya_ration_card: antyodaya,
    in_maharashtra_special_group: specialGroup,
    has_member_aged_70_or_above: senior,
    is_asha_or_anganwadi_family: healthWorker,
    on_pmjay_list: onList,
  };
  // The questions and the form share one set of answers. A result for the old answers goes away with them.
  const changeAnswer = (key: QuestionKey, value: string) => {
    api.reset();
    reasoningApi.reset();
    if (key === "location_state") {
      setState(value);
      setStateNotSaved(false);
      const kept = stateToKeep(value, state, knownState);
      if (caseId && kept) saveClaimFacts(caseId, [{ key: "home_state", value: kept, source: "typed" }]).catch(() => setStateNotSaved(true));
    }
    if (key === "has_maharashtra_ration_card") {
      setRationCard(value as Answer);
      setAntyodaya(withAnswer(household, key, value).has_antyodaya_ration_card);
    }
    if (key === "has_antyodaya_ration_card") setAntyodaya(value as Answer);
    if (key === "in_maharashtra_special_group") setSpecialGroup(value as Answer);
    if (key === "has_member_aged_70_or_above") setSenior(value as Answer);
    if (key === "is_asha_or_anganwadi_family") setHealthWorker(value as Answer);
    if (key === "on_pmjay_list") setOnList(value as Answer);
  };

  const incomeVal = parseFloat(income);
  const formState = state || knownState;
  const canCheck = !Number.isNaN(incomeVal) && incomeVal >= 0 && !!formState;

  const handleCheck = async () => {
    if (!canCheck) return;
    setHasChecked(true);
    await api.execute("/api/v1/schemesetu/eligibility", {
      body: {
        income: incomeVal,
        location_state: formState,
        // Neither decides eligibility; a category is sent only when the person chose one.
        ...(category ? { category } : {}),
        medical_need: medicalNeed.trim(),
        ...pmjayAnswers,
      },
    });
    if (caseId && saveToCase) {
      await profileApi.execute(`/api/v1/schemesetu/cases/${encodeURIComponent(caseId)}/income-profile`, {
        method: "PUT",
        headers: caseAuthHeaders(caseToken),
        body: { annual_income_inr: incomeVal, state: formState },
      });
    }
  };

  const results = api.data;

  return (
    <div className="module-panel">
      <header className="ws-mod-hero ws-mod-schemesetu">
        <div className="ws-mod-hero-copy">
          <p className="lp-kicker">{tr("SchemeSetu · government health schemes")}</p>
          <h2>{t.title}</h2>
          <p>{t.desc}</p>
          <div className="ws-kadi-badges">
            <StatusBadge tone="neutral">{tr("Provisional eligibility only")}</StatusBadge>
            <StatusBadge tone="neutral">{tr("Official criteria cited")}</StatusBadge>
          </div>
        </div>
        <div className="ws-mod-hero-art" aria-hidden="true">
          <PatientIllustration size={100} />
        </div>
      </header>

      <HouseholdCheck currentLang={currentLang} household={household} onAnswer={changeAnswer} knownState={knownState} onStart={() => setHasChecked(true)} />
      {stateNotSaved && <p className="bn-fine bm-fact-warn" role="status">{tr("These details could not be saved with your case. You may have to type them again next time.")}</p>}

      <TreatmentSearch currentLang={currentLang} />

      <details className="ws-fields">
        <summary className="ws-fields-summary">
          <span>{tr("Check with income, see every rule, or save to a case")}</span>
        </summary>
      <section className="case-panel bn-card" aria-labelledby="ss-form-title">
        <h3 id="ss-form-title">{tr("Your details")}</h3>
        <p className="bn-fine">{tr("Your state and the questions with “can decide” can change the result; they are the same answers as above. Income is recorded but never decides eligibility, because neither scheme sets an official income ceiling. Category and medical need are optional and not used to decide.")}</p>
        <div className="ds-grid">
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-income">
              {t.annualIncome}
              <span className="ds-required">{tr("required")}</span>
            </label>
            <input id="ss-income" type="number" inputMode="decimal" min={0} className="input-field" value={income} onChange={(e) => setIncome(e.target.value)} />
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-state">
              {t.state}
              <span className="ds-required">{tr("required")}</span>
              {knownState && formState === knownState && <span className="ds-optional">{tr("from your case")}</span>}
            </label>
            <select id="ss-state" className="select-field" value={formState} onChange={(e) => changeAnswer("location_state", e.target.value)}>
              <option value="" disabled>{tr("Choose your state or union territory")}</option>
              {STATES.map((s) => (
                <option key={s} value={s}>
                  {tr(s)}
                </option>
              ))}
            </select>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-senior">
              {tr("Is anyone in your family aged 70 or above?")}
              <span className="ds-optional">{tr("optional · can decide PM-JAY")}</span>
            </label>
            <select id="ss-senior" className="select-field" value={senior} onChange={(e) => changeAnswer("has_member_aged_70_or_above", e.target.value)}>
              {ANSWERS.map(([value, label]) => (
                <option key={value} value={value}>
                  {tr(label)}
                </option>
              ))}
            </select>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-health-worker">
              {tr("Is anyone in your family an ASHA, Anganwadi worker or helper?")}
              <span className="ds-optional">{tr("optional · can decide PM-JAY")}</span>
            </label>
            <select id="ss-health-worker" className="select-field" value={healthWorker} onChange={(e) => changeAnswer("is_asha_or_anganwadi_family", e.target.value)}>
              {ANSWERS.map(([value, label]) => (
                <option key={value} value={value}>
                  {tr(label)}
                </option>
              ))}
            </select>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-on-list">
              {tr("Is your family on the official PM-JAY list?")}
              <span className="ds-optional">{tr("optional · can decide PM-JAY")}</span>
            </label>
            <select id="ss-on-list" className="select-field" value={onList} onChange={(e) => changeAnswer("on_pmjay_list", e.target.value)}>
              {ANSWERS.map(([value, label]) => (
                <option key={value} value={value}>
                  {tr(label)}
                </option>
              ))}
            </select>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-ration-card">
              {tr("Does your family have a ration card issued by Maharashtra?")}
              <span className="ds-optional">{tr("optional · can decide MJPJAY")}</span>
            </label>
            <select id="ss-ration-card" className="select-field" value={rationCard} onChange={(e) => changeAnswer("has_maharashtra_ration_card", e.target.value)}>
              {ANSWERS.map(([value, label]) => (
                <option key={value} value={value}>
                  {tr(label)}
                </option>
              ))}
            </select>
          </div>
          {state === "Maharashtra" && rationCard === "yes" && (
            <div className="ds-field">
              <label className="input-label" htmlFor="ss-antyodaya">
                {tr("Is it an Antyodaya ration card?")}
                <span className="ds-optional">{tr("optional · can decide PM-JAY")}</span>
              </label>
              <select id="ss-antyodaya" className="select-field" value={antyodaya} onChange={(e) => changeAnswer("has_antyodaya_ration_card", e.target.value)}>
                {ANSWERS.map(([value, label]) => (
                  <option key={value} value={value}>
                    {tr(label)}
                  </option>
                ))}
              </select>
            </div>
          )}
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-special-group">
              {tr("Is someone in your family in one of these Maharashtra groups?")}
              <span className="ds-optional">{tr("optional · can decide MJPJAY")}</span>
            </label>
            <select id="ss-special-group" className="select-field" value={specialGroup} aria-describedby="ss-special-group-hint" onChange={(e) => changeAnswer("in_maharashtra_special_group", e.target.value)}>
              {ANSWERS.map(([value, label]) => (
                <option key={value} value={value}>
                  {tr(label)}
                </option>
              ))}
            </select>
            <p id="ss-special-group-hint" className="bn-fine">{tr("Someone living in an ashram school, orphanage, women's home or old-age home that the government runs or recognises; a journalist recognised by the state information office; or a construction worker registered with the state welfare board.")}</p>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-category">
              {t.socialCategory}
              <span className="ds-optional">{tr("optional · not used to decide")}</span>
            </label>
            <select id="ss-category" className="select-field" value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">{tr("Prefer not to say")}</option>
              <option value="General">{tr("General")}</option>
              <option value="OBC">{tr("OBC")}</option>
              <option value="SC">{tr("SC")}</option>
              <option value="ST">{tr("ST")}</option>
              <option value="EWS">{tr("EWS")}</option>
            </select>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="ss-need">
              {t.medicalNeed}
              <span className="ds-optional">{tr("optional · not used to decide")}</span>
            </label>
            <input id="ss-need" type="text" className="input-field" value={medicalNeed} onChange={(e) => setMedicalNeed(e.target.value)} />
          </div>
        </div>

        {caseId && (
          <label className="consent-wrapper ds-protect">
            <input type="checkbox" className="consent-checkbox" checked={saveToCase} onChange={(e) => setSaveToCase(e.target.checked)} />
            <span>{t.saveToCaseLabel}</span>
          </label>
        )}

        <div className="ds-form-actions">
          <button type="button" className="btn btn-primary" onClick={handleCheck} disabled={api.loading || !canCheck}>
            {api.loading ? (
              <>
                <span className="spinner" aria-hidden="true" />{tr("Checking eligibility…")}</>
            ) : (
              t.checkBtn
            )}
          </button>
          <button type="button" className="btn btn-secondary" onClick={handleReasoning} disabled={reasoningApi.loading || !canCheck}>
            {reasoningApi.loading ? tr("Loading rule trace…") : tr("Inspect rule reasoning")}
          </button>
          {!canCheck && <span className="ds-hint">{tr("Enter your annual income and choose your state.")}</span>}
        </div>
        {reasoningApi.error && <StatePanel kind="error">{reasoningApi.error}</StatePanel>}
        {reasoningApi.data && (
          <details className="ws-fields" open>
            <summary className="ws-fields-summary">
              <span>{tr("How each rule was applied")}</span>
              <EvidenceBadge state="rule-engine" size="sm" />
            </summary>
            {reasoningApi.data.reasoning_trace.length > 0 ? (
              <div className="ws-table-scroll" tabIndex={0} role="region" aria-label={tr("Eligibility rules applied")}>
                <table className="ws-table">
                  <thead>
                    <tr>
                      <th scope="col">{tr("Scheme")}</th>
                      <th scope="col">{tr("Criterion")}</th>
                      <th scope="col">{tr("Rule")}</th>
                      <th scope="col">{tr("Your value")}</th>
                      <th scope="col">{tr("Outcome")}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reasoningApi.data.reasoning_trace.map((st, idx) => (
                      <tr key={`${st.scheme}-${st.criterion}-${idx}`}>
                        <td>{st.scheme}</td>
                        <td>{st.criterion.replace(/_/g, " ")}</td>
                        <td>{st.threshold_or_rule}</td>
                        <td>{st.applicant_value}</td>
                        <td>{tr(stepOutcome(st))}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="ws-muted">{tr("The server returned no rule steps for these details.")}</p>
            )}
            {reasoningApi.data.criteria_not_considered.length > 0 && (
              <>
                <p className="ws-muted">
              <strong>{tr("Not checked by SchemeSetu (so this is not a full eligibility decision):")}</strong>
            </p>
                <ul className="ws-muted">
                  {reasoningApi.data.criteria_not_considered.map((c) => (
                    <li key={c}>{c}</li>
                  ))}
                </ul>
              </>
            )}
          </details>
        )}

        {api.error && (
          <StatePanel kind="error" onRetry={handleCheck}>{tr("Could not check eligibility: {error}", { error: api.error })}</StatePanel>
        )}
        {profileApi.data && (
          <StatePanel kind="success">
            {profileApi.data.background_eligibility === "queued"
              ? t.savedTriggered
              : profileApi.data.background_eligibility === "not_ready"
                ? t.savedNotReady
                : t.savedNoChange}
          </StatePanel>
        )}
        {profileApi.error && <StatePanel kind="error">{tr("Could not save the income profile: {error}", { error: profileApi.error })}</StatePanel>}
      </section>

      {/* Real Results */}
      {results && results.length > 0 && <LazyModulePlan module="schemesetu" results={results} caseId={caseId || undefined} />}
      {results && results.length > 0 && (
        <section aria-labelledby="ss-results-title" className="ss-results">
          <h3 id="ss-results-title" className="bn-lines-head">
            {t.eligibleSchemes}
          </h3>
          {results.map((scheme, idx) => {
            const isEligible = scheme.estimated_eligibility === "eligible";
            // "ambiguous" means the engine could not decide — never render it as "Not Eligible".
            const isAmbiguous = scheme.estimated_eligibility === "ambiguous";
            const tone = isEligible ? "is-eligible" : isAmbiguous ? "is-ambiguous" : "is-ineligible";
            const badgeClass = isEligible ? "badge-success" : isAmbiguous ? "badge-warning" : "badge-danger";
            const badgeText = isEligible ? t.provisionallyEligible : isAmbiguous ? t.verificationNeeded : t.notEligible;

            return (
              <article key={idx} className={`case-panel bn-card ss-scheme ${tone}`}>
                <div className="case-panel-head">
                  <h4 className="ss-scheme-name">{scheme.scheme_name}</h4>
                  <span className="bn-badges">
                    <span className={`badge ${badgeClass}`}>{badgeText}</span>
                    <span className="badge badge-demo" title={tr("How the rule behind this result is sourced")}>
                      {scheme.criteria_provenance === "OFFICIAL_SOURCE_CITED" ? tr("Official source cited") : tr("Official restatement cited")}
                    </span>
                  </span>
                </div>
                <p className="bn-summary">{scheme.reason}</p>

                <div className="ss-basis" aria-label={tr("What this result is based on")}>
                  <div className="ss-basis-col is-decided">
                    <span className="ss-basis-head">{t.criteriaEvaluated}</span>
                    {scheme.criteria_evaluated.length > 0 ? (
                      <ul>{scheme.criteria_evaluated.map((c) => <li key={c}>{humanize(c)}</li>)}</ul>
                    ) : (
                      <p>{tr("Nothing — no deciding fact is collected here.")}</p>
                    )}
                  </div>
                  <div className="ss-basis-col is-recorded">
                    <span className="ss-basis-head">{t.nonDeterminative}</span>
                    {scheme.non_determinative_factors.length > 0 ? (
                      <ul>{scheme.non_determinative_factors.map((c) => <li key={c}>{humanize(c)}</li>)}</ul>
                    ) : (
                      <p>—</p>
                    )}
                  </div>
                  <div className="ss-basis-col is-unchecked">
                    <span className="ss-basis-head">{t.criteriaNotEvaluated}</span>
                    <ul>{scheme.criteria_not_evaluated.map((c) => <li key={c}>{humanize(c)}</li>)}</ul>
                  </div>
                </div>

                {scheme.is_provisional && <p className="bn-notice is-warning">{t.provisionalNotice}</p>}

                {(isEligible || isAmbiguous) && scheme.claim_guide_steps.length > 0 && (
                  <div className="ss-steps">
                    <strong>{isEligible ? t.howToClaim : t.howToVerify}</strong>
                    <ol>
                      {scheme.claim_guide_steps.map((step, sIdx) => (
                        <li key={sIdx}>{step}</li>
                      ))}
                    </ol>
                  </div>
                )}

                {scheme.sources.length > 0 && (
                  <div className="ss-sources">
                    <strong>{t.officialSources}</strong>
                    <ul>
                      {scheme.sources.map((source) => (
                        <li key={source.url}>
                          <a href={source.url} target="_blank" rel="noopener noreferrer">
                            {source.document}
                          </a>
                          <span>{` — ${source.publisher}${source.date ? ` (${source.date})` : ""}`}</span>
                          {source.page_warning && <> <span className="badge badge-warning">{tr("May be out of date")}</span></>}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </article>
            );
          })}
        </section>
      )}

      {/* Empty Results */}
      {results && results.length === 0 && (
        <StatePanel kind="empty">{tr("No government health scheme matches found for the given criteria.")}</StatePanel>
      )}

      </details>

      {/* Before the first check: what is checked, from the cited records — not a result. */}
      {!hasChecked && (
        <section className="ss-explainer" aria-labelledby="ss-explainer-title">
          <h3 id="ss-explainer-title" className="bn-lines-head">{tr("What SchemeSetu checks")}</h3>
          <div className="ss-explainer-grid">
            {SCHEMES_CHECKED.map((s) => (
              <article key={s.name} className="case-panel bn-card">
                <div className="case-panel-head">
                  <h4 className="ss-scheme-name">{s.name}</h4>
                  <span className="badge badge-demo">{tr(s.where)}</span>
                </div>
                <p className="bn-fine">{tr(s.basis)}</p>
                <p className="ss-decided">{tr(s.decided)}</p>
                <p className="bn-fine">{tr("Source: {source}", { source: tr(s.source) })}</p>
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
