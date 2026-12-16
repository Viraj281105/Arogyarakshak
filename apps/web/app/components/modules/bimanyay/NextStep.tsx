"use client";

import React from "react";
import type { Language } from "../../../shared/i18n/types";
import { useT } from "../../../i18n/useT";
import type { GrievanceTrackerResponse } from "./types";
import { formatDate, localToday } from "./SlaTimeline";
import { nextStep } from "./nextStepLogic";

/** "What to do today": one next step and its date, from the deadlines already calculated (task 5.6). */
export function NextStep({ timeline, currentLang }: { timeline: GrievanceTrackerResponse | null; currentLang: Language }) {
  const tr = useT();
  const step = timeline ? nextStep(timeline.timeline_events, localToday()) : null;
  if (!step) return null;

  const what =
    step.kind === "APPEAL_TO_INSURER"
      ? tr("Send your appeal to the insurer's grievance officer, with the insurer's letter and your documents.")
      : step.kind === "BIMA_BHAROSA"
        ? tr("The insurer's reply window has ended. If you have no answer, or you are not satisfied with it, you can complain on the Bima Bharosa portal.")
        : step.kind === "OMBUDSMAN"
          ? tr("The Bima Bharosa window has ended. If it is still not settled, you can complain to the Insurance Ombudsman.")
          : tr("The one-year limit, counted from the dates you entered, has passed. Check it against your own records. An Insurance Ombudsman's office or a legal aid centre can tell you whether anything can still be done.");
  const d = step.daysLeft;
  const when =
    d > 1 ? tr("in {days} days", { days: d }) : d === 1 ? tr("in 1 day") : d === 0 ? tr("today") : d === -1 ? tr("1 day ago") : tr("{days} days ago", { days: -d });
  const date = formatDate(step.date, currentLang);

  return (
    <section className={`case-panel bn-card bm-next-step${step.kind === "LIMIT_PASSED" ? " is-overdue" : ""}`} aria-labelledby="bm-next-step-title">
      <div className="case-panel-head">
        <h3 id="bm-next-step-title">{tr("What to do today")}</h3>
      </div>
      <p>{what}</p>
      <p className="bn-fine">
        {step.kind === "LIMIT_PASSED" ? tr("The limit ended on {date}", { date }) : tr("Do this by {date}", { date })} ({when}).{" "}
        {tr("These dates are counted from the dates you entered. Check them against your own records.")}
      </p>
    </section>
  );
}
