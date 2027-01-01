"use client";

import React, { useState } from "react";
import { useApi } from "../../../hooks/useApi";
import { LOCALE } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import type { components } from "../../../shared/api-client";
import type { Language } from "../../../translations";
import { StatePanel } from "../../clinical/StatePanel";
import { PageWarnings } from "./SourceTrace";
import "./schemesetu.css";

type Found = components["schemas"]["TreatmentSearch"];

/** The closest entries of the Maharashtra list, as printed, for the person to choose from (ADR-073). It never says that a
 *  treatment is covered. The text goes in the request body, so it stays out of addresses, and nothing is stored. */
export function TreatmentSearch({ currentLang }: { currentLang: Language }) {
  const tr = useT();
  const api = useApi<Found>();
  const [text, setText] = useState("");
  const [asked, setAsked] = useState("");
  const number = (n: number) => n.toLocaleString("en-IN");

  const look = async (event: React.FormEvent) => {
    event.preventDefault();
    const typed = text.trim();
    if (!typed) return;
    setAsked(typed);
    await api.execute("/api/v1/schemesetu/treatment-search", { body: { text: typed } });
  };

  const found = api.loading || api.error ? null : api.data;
  return (
    <section className="case-panel bn-card ss-treatments" aria-labelledby="ss-treatments-title" aria-busy={api.loading}>
      <h3 id="ss-treatments-title">{tr("Look for a treatment in the Maharashtra list")}</h3>
      <p className="bn-fine">{tr("Type a treatment in English, Hindi or Marathi. You see the closest entries as the state's order prints them. Do not type a name or a number. Nothing is stored.")}</p>
      <form onSubmit={(event) => void look(event)}>
        <label className="input-label" htmlFor="ss-treatment">{tr("Treatment, for example knee replacement")}</label>
        <div className="ds-form-actions">
          <input id="ss-treatment" type="search" className="input-field ss-treatment-text" maxLength={200} autoComplete="off" value={text} onChange={(event) => setText(event.target.value)} />
          <button type="submit" className="btn btn-primary" disabled={api.loading || !text.trim()}>{tr("Look in the list")}</button>
        </div>
      </form>
      {api.error && <StatePanel kind="error">{tr("Could not look in the list: {error}", { error: api.error })}</StatePanel>}
      <p role="status" className="ss-treatments-status">
        {api.loading ? tr("Looking…") : found && tr(found.entries.length > 0 ? "Closest entries for “{text}”" : "We found no entry for “{text}”", { text: asked })}
      </p>
      {found && (
        <>
          {found.read_as.map((r) => (
            <p key={r.typed} className="bn-fine">{tr("We looked for “{typed}” as: {searched}", { typed: r.typed, searched: r.searched.join(", ") })}</p>
          ))}
          {found.not_found.length > 0 && <p className="bn-fine">{tr("Not found in the list: {words}", { words: found.not_found.join(", ") })}</p>}
          {found.entries.length === 0 ? (
            <p>{tr("It may be in the list under another name. Try another word, or ask the Arogyamitra.")}</p>
          ) : (
            <>
              {!found.all_words && <p className="bn-fine">{tr("No entry has all your words. These have some of them.")}</p>}
              <p className="bn-notice is-warning">{tr("An entry is not an approval. The scheme must approve each treatment first, and a treatment can stand in the list in several forms. Show the number to the Arogyamitra.")}</p>
              <ul className="ss-carry">
                {found.entries.map((e) => (
                  <li key={e.number}>
                    <strong lang="en">{e.procedure}</strong>
                    {e.package !== e.procedure && <span lang="en">{e.package}</span>}
                    <span className="bn-fine">{tr("No. {number} · {speciality} · page {page}", { number: e.number, speciality: e.speciality, page: e.page })}</span>
                    {e.government_only && <span className="badge badge-warning">{tr("Only at government hospitals")}</span>}
                  </li>
                ))}
              </ul>
              {found.more > 0 && <p className="bn-fine">{tr("{count} more entries also fit. Type more of the name to see fewer.", { count: number(found.more) })}</p>}
            </>
          )}
          <PageWarnings pages={[found.searched_list]} />
          <p className="bn-fine">
            {tr("From the state's list of {count} treatments, order of {date}. It prints no amounts, and a newer order may exist.", {
              count: number(found.searched_list.count),
              date: new Intl.DateTimeFormat(LOCALE[currentLang], { day: "numeric", month: "long", year: "numeric" }).format(new Date(`${found.searched_list.order_date}T00:00`)),
            })}{" "}
            <a href={found.searched_list.link} target="_blank" rel="noopener noreferrer">{tr("Open the order (in Marathi)")}</a>
          </p>
        </>
      )}
    </section>
  );
}
