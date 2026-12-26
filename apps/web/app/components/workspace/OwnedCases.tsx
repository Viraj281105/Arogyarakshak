"use client";

import React, { useCallback, useEffect, useState } from "react";
import type { OwnedCaseSummary } from "../../shared/api-client";
import { LOCALE } from "../../i18n/format";
import type { Language } from "../../shared/i18n/types";
import { listOwnedCases } from "../../lib/caseApi";
import { StatusBadge } from "../ui/Badges";
import { ErrorState } from "../ui/States";
import { DaysRing } from "./DaysRing";
import { caseDays, shownCases } from "./caseDays";
import type { DeskCopy } from "./deskCopy";
import { fillCopy, formatDate, formatRupees, shortCaseId } from "./workspaceFormat";

/** The account's cases. `now` is read once per answer, so every ring is measured at the same moment. */
export interface OwnedCasesState {
  loading: boolean;
  cases: OwnedCaseSummary[];
  error: string | null;
  now: number;
}

export function useOwnedCases(): OwnedCasesState & { reload: () => void } {
  const [state, setState] = useState<OwnedCasesState>({ loading: true, cases: [], error: null, now: 0 });
  const [tick, setTick] = useState(0);
  const reload = useCallback(() => setTick((n) => n + 1), []);

  useEffect(() => {
    let cancelled = false;
    listOwnedCases()
      .then((cases) => !cancelled && setState({ loading: false, cases, error: null, now: Date.now() }))
      .catch((err: unknown) => !cancelled && setState({ loading: false, cases: [], error: err instanceof Error ? err.message : String(err), now: Date.now() }));
    return () => {
      cancelled = true;
    };
  }, [tick]);

  // A claim elsewhere on the page adds a case to the account.
  useEffect(() => {
    window.addEventListener("arogya:case-claimed", reload);
    return () => window.removeEventListener("arogya:case-claimed", reload);
  }, [reload]);

  return { ...state, reload };
}

/** One card per case: the days it has left, what was billed, and one button. */
export function OwnedCases({ c, lang, owned, onOpen }: { c: DeskCopy; lang: Language; owned: ReturnType<typeof useOwnedCases>; onOpen: (id: string) => void }) {
  const [all, setAll] = useState(false);

  if (owned.error)
    return (
      <ErrorState
        title={c.desk.casesError}
        action={
          <button type="button" className="btn btn-secondary btn-compact" onClick={owned.reload}>
            {c.desk.retry}
          </button>
        }
      >
        <p>{owned.error}</p>
      </ErrorState>
    );
  if (owned.cases.length === 0) return <p className="ws-section-lede">{c.desk.noOwnedCases}</p>;

  const shown = shownCases(owned.cases, owned.now, all);
  return (
    <>
      <ul className="ws-cards" aria-label={c.desk.ownedListLabel}>
        {shown.map((k) => (
          <CaseCard key={k.id} c={c} lang={lang} item={k} now={owned.now} onOpen={onOpen} />
        ))}
      </ul>
      {shown.length < owned.cases.length && (
        <button type="button" className="btn btn-secondary ws-show-all" onClick={() => setAll(true)}>
          {fillCopy(c.desk.showAll, { n: owned.cases.length.toLocaleString(LOCALE[lang]) })}
        </button>
      )}
    </>
  );
}

/** Every figure comes straight from the API; the billed total is labelled as read from documents. */
function CaseCard({ c, lang, item, now, onOpen }: { c: DeskCopy; lang: Language; item: OwnedCaseSummary; now: number; onOpen: (id: string) => void }) {
  const id = shortCaseId(item.id);
  const days = caseDays(item.created_at, item.expires_at, now);
  return (
    <li className="ws-card">
      {days && <DaysRing days={days} text={days.left.toLocaleString(LOCALE[lang])} label={days.left === 1 ? c.desk.dayLeft : c.desk.daysLeft} />}
      <div className="ws-card-main">
        <h3>{fillCopy(c.desk.caseTitle, { id })}</h3>
        {days?.soon && <StatusBadge tone="warning">{c.desk.endsSoon}</StatusBadge>}
        <dl className="ws-facts">
          <div className="ws-facts-wide">
            <dt>{c.desk.billedTotal}</dt>
            <dd className="code-tabular">{item.total_charged > 0 ? formatRupees(item.total_charged, lang) : c.desk.noBillLines}</dd>
          </div>
          {item.created_at && (
            <div>
              <dt>{c.desk.started}</dt>
              <dd>{formatDate(item.created_at, lang)}</dd>
            </div>
          )}
          {item.expires_at && (
            <div>
              <dt>{c.desk.expires}</dt>
              <dd>{formatDate(item.expires_at, lang)}</dd>
            </div>
          )}
        </dl>
        {!item.consent_opt_in && <p className="ws-muted">{c.desk.notShared}</p>}
      </div>
      <button type="button" className="btn btn-secondary btn-compact" onClick={() => onOpen(item.id)} aria-label={fillCopy(c.desk.openAria, { id })}>
        {c.desk.open}
      </button>
    </li>
  );
}
