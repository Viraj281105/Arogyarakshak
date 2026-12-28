"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import type { HouseholdCheckResult } from "./household";
import { SourceLink } from "./SourceLink";
import { ASK, CARRY, IN_WRITING, PLACE, SCHEME } from "./words";

/** What to carry, what to ask, and what to do when refused. Only papers and places an official source names. */
export function DeskVisit({ check }: { check: HouseholdCheckResult }) {
  const tr = useT();
  const { ask_in_writing, rules_to_show, where_to_go } = check.if_refused;
  return (
    <>
      <section className="case-panel bn-card" aria-labelledby="ss-carry-title">
        <h3 id="ss-carry-title">{tr("What to carry")}</h3>
        {check.carry.length > 0 && (
          <ul className="ss-carry">
            {check.carry.map((item) => (
              <li key={item.key}>
                <strong>{tr(CARRY[item.key].what)}</strong>
                <span>{tr(CARRY[item.key].why)} <SourceLink source={item.source} /></span>
              </li>
            ))}
          </ul>
        )}
        <p className="bn-fine">{tr("This list has only papers that an official source we have read names, so it is not complete. Ask the desk what else it needs before you travel, if you can.")}</p>
        <h4 className="bm-subhead">{tr("Ask at the desk")}</h4>
        <ol className="ss-ask">{check.ask_at_desk.map((key) => <li key={key}>{tr(ASK[key])}</li>)}</ol>
      </section>

      <details className="ws-fields">
        <summary className="ws-fields-summary"><span>{tr("If the desk says no")}</span></summary>
        <p>{tr("Ask them to write down:")}</p>
        <ul className="ss-ask">{ask_in_writing.map((key) => <li key={key}>{tr(IN_WRITING[key])}</li>)}</ul>
        {rules_to_show.length > 0 && (
          <>
            <p>{tr("Show them the official source that covers you:")}</p>
            <ul className="ss-ask">{rules_to_show.map((r) => <li key={r.scheme}>{tr(SCHEME[r.scheme])}: <SourceLink source={r.source} /></li>)}</ul>
          </>
        )}
        <p>{tr("Then:")}</p>
        <ul className="ss-ask">{where_to_go.map((p) => <li key={p.key}>{tr(PLACE[p.key])}{p.link && <> <SourceLink source={p.link} /></>}</li>)}</ul>
        <p className="bn-fine">{tr("We name no complaint office here, because we have not yet read an official source for it. The desk should tell you.")}</p>
      </details>
    </>
  );
}
