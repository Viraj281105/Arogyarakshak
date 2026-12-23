"use client";

import React, { useId, useState } from "react";
import {
  ACCREDITATIONS, BIG_CITIES, OTHER_PLACE, OTHER_PLACE_TIER_II, SECOND_TIER_CITIES, WARDS, cityLabel, hospitalChanges, hospitalForm, nothingSaid,
  type AuditHospital, type HospitalForm,
} from "../../../shared/api-client";
import { useT } from "../../../i18n/useT";
import { hospitalAnswerText } from "../../../lib/hospitalAnswers";

export type SaveHospital = (changes: ReturnType<typeof hospitalChanges>) => Promise<void>;

/** The options for one of the three questions. Also used where the person corrects a saved answer. */
export function HospitalOptions({ field }: { field: keyof HospitalForm }) {
  const tr = useT();
  const option = (value: string) => <option key={value} value={value}>{hospitalAnswerText(value, tr)}</option>;
  if (field !== "city") return <>{(field === "ward" ? WARDS : ACCREDITATIONS).map(option)}</>;
  return (
    <>
      <optgroup label={tr("Biggest cities (Tier I)")}>{BIG_CITIES.map(option)}</optgroup>
      <optgroup label={tr("Other listed cities (Tier II)")}>
        {[...SECOND_TIER_CITIES].map((c) => <option key={c} value={c}>{cityLabel(c)}</option>)}
      </optgroup>
      <optgroup label={tr("Not in the list")}>{[OTHER_PLACE, OTHER_PLACE_TIER_II].map(option)}</optgroup>
    </>
  );
}

/** Whose CGHS rates the bill was compared with, what was only assumed, and the three questions that settle it. */
export function HospitalDetails({ hospital, onSave }: { hospital: AuditHospital; onSave?: SaveHospital }) {
  const tr = useT();
  const id = useId();
  const [form, setForm] = useState<HospitalForm>(() => hospitalForm(hospital));
  const [state, setState] = useState<"idle" | "saving" | "saved">("idle");
  const [error, setError] = useState<string | null>(null);
  const unsaid = nothingSaid(hospital);

  const set = (field: keyof HospitalForm, value: string) => {
    setForm((f) => ({ ...f, [field]: value }));
    setState((s) => (s === "saving" ? s : "idle"));
  };
  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!onSave || state === "saving") return;
    setState("saving");
    setError(null);
    try {
      await onSave(hospitalChanges(hospital, form));
      setState("saved");
    } catch (err) {
      setState("idle");
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const question = (field: keyof HospitalForm, label: string, hint: string) => (
    <div>
      <label htmlFor={`${id}-${field}`}>{label}</label>
      <p id={`${id}-${field}-hint`}>{hint}</p>
      <select id={`${id}-${field}`} className="select-field" aria-describedby={`${id}-${field}-hint`} value={form[field]} onChange={(e) => set(field, e.target.value)}>
        <option value="">{tr("I don't know")}</option>
        <HospitalOptions field={field} />
      </select>
    </div>
  );

  return (
    <section className="bn-hospital" aria-labelledby={`${id}-title`}>
      <h4 id={`${id}-title`}>{tr("Which CGHS rates were used")}</h4>
      <ul>
        <li>
          {hospital.city
            ? tr("{city}: rates for Tier {tier} cities", { city: hospitalAnswerText(hospital.city, tr), tier: hospital.tier })
            : tr("City not given: rates for the biggest cities (Tier I) are assumed.")}
        </li>
        <li>{hospital.accreditation ? hospitalAnswerText(hospital.accreditation, tr) : tr("Accreditation not given: an NABH-accredited hospital is assumed.")}</li>
        <li>{hospital.ward ? hospitalAnswerText(hospital.ward, tr) : tr("Ward not given: a semi-private ward is assumed.")}</li>
      </ul>
      {hospital.ward === "PRIVATE" && <p>{tr("For a private ward, 5% is added to operations and other treatment packages, but not to tests or ICU.")}</p>}
      {hospital.ward === "GENERAL" && (
        <p>{tr("CGHS pays 5% less for a general ward, but not for day care or minor procedures. The list does not say which those are, so nothing was taken off.")}</p>
      )}
      {onSave && (
        <details className="bn-pick">
          <summary>{unsaid ? tr("Answer three questions to use the right rates") : tr("Change these answers")}</summary>
          <form onSubmit={submit} className="bn-hospital-form">
            {question("city", tr("Where is the hospital?"), tr("A suburb, or a town joined to a listed city, counts as that city."))}
            {question("accreditation", tr("What type of hospital is it?"), tr("Look for the NABH mark on the hospital's papers, or ask. Choose super-speciality only if the hospital confirms that CGHS lists it as one."))}
            {question("ward", tr("Which ward was it?"), tr("The ward the patient stayed in, as written on the bill."))}
            <button type="submit" className="btn btn-secondary btn-compact">{tr("Save and compare again")}</button>
            <p role="status">{state === "saving" ? tr("Saving…") : state === "saved" ? tr("Saved. The bill is compared again.") : ""}</p>
            {error && <p role="alert" className="bm-fact-problem">{tr("Could not save the hospital details: {error}", { error })}</p>}
          </form>
        </details>
      )}
    </section>
  );
}
