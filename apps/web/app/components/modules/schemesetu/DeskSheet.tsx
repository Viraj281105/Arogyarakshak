import React from "react";
import type { Translate } from "../../../i18n/format";
import { answerWords, QUESTION_ORDER, type Household, type HouseholdCheckResult } from "./household";
import { ASK, BECAUSE, CARRY, IN_WRITING, OUTCOME, QUESTIONS, SCHEME, STEP, WARNING } from "./words";

interface Props {
  household: Household;
  check: HouseholdCheckResult;
  /** The day of the check, already written out in the reader's language. */
  date: string;
  rulesReadOn: string;
  tr: Translate;
}

/** The page to hand over at the help desk. It has no place for a name or a number of any card on purpose. */
export function DeskSheet({ household, check, date, rulesReadOn, tr }: Props) {
  return (
    <div className="ss-sheet">
      <h1>{tr("Health scheme check: for the hospital help desk")}</h1>
      <p><strong>{tr("Date:")}</strong> {date}</p>

      <h2>{tr("What the check found")}</h2>
      <ul>
        {check.schemes.map((s) => (
          <li key={s.key}>
            <strong>{tr(SCHEME[s.key])}: {tr(OUTCOME[s.outcome].label)}</strong>
            <br />
            {tr(BECAUSE[s.because])}
            {s.warning && ` ${tr(WARNING[s.warning])}`}
            {s.step && <> {tr(STEP[s.step])}{s.step_link && ` ${s.step_link.url}`}</>}
            <br />
            <small>{tr("Source:")} {s.sources.map((source) => source.url + (source.page_warning ? ` (${tr("May be out of date")})` : "")).join(" , ")}</small>
          </li>
        ))}
      </ul>

      <h2>{tr("What the family answered")}</h2>
      <table>
        <tbody>
          {QUESTION_ORDER.map((key) => (
            <tr key={key}><th scope="row">{tr(QUESTIONS[key].short)}</th><td>{answerWords(household, key, tr)}</td></tr>
          ))}
        </tbody>
      </table>

      {check.carry.length > 0 && (
        <>
          <h2>{tr("What to carry")}</h2>
          <ul className="ss-sheet-boxes">{check.carry.map((item) => <li key={item.key}>☐ {tr(CARRY[item.key].what)}</li>)}</ul>
        </>
      )}

      <h2>{tr("Our questions")}</h2>
      <ol className="ss-sheet-questions">{check.ask_at_desk.map((key) => <li key={key}>{tr(ASK[key])}</li>)}</ol>

      <h2>{tr("If you refuse, please write down")}</h2>
      <ul>{check.if_refused.ask_in_writing.map((key) => <li key={key}>{tr(IN_WRITING[key])}</li>)}</ul>

      <p className="ss-sheet-note">
        {tr("This is not an official decision. It uses the family's own answers, which nobody has checked, and official sources, the oldest of them read on {date}.", { date: rulesReadOn })}
      </p>
    </div>
  );
}
