"use client";

import React, { useState } from "react";
import { StatusBadge } from "../ui/Badges";
import { CaseApiError, claimCase } from "../../lib/caseApi";
import { removeGuestCase, type GuestCase } from "../../lib/caseStore";
import type { DeskCopy } from "./deskCopy";
import { fillCopy, shortCaseId } from "./workspaceFormat";

/** Cases created before mandatory sign-in: their key in this tab can only claim them. */
export function OlderCases({ c, guests }: { c: DeskCopy; guests: GuestCase[] }) {
  return (
    <div className="ws-guest">
      <h3 className="ws-subtitle">{c.desk.guestTitle}</h3>
      <p className="ws-section-lede">{c.desk.guestNote}</p>
      <ul className="ws-case-list" aria-label={c.desk.guestListLabel}>
        {guests.map((g) => (
          <OlderCaseRow key={g.id} c={c} guest={g} />
        ))}
      </ul>
    </div>
  );
}

function OlderCaseRow({ c, guest }: { c: DeskCopy; guest: GuestCase }) {
  const [claiming, setClaiming] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const claim = async () => {
    setClaiming(true);
    setError(null);
    try {
      await claimCase(guest.id, guest.token);
      // The case key stops working now; the account's session opens the case from here on.
      removeGuestCase(guest.id);
      window.dispatchEvent(new Event("arogya:case-claimed"));
    } catch (err) {
      const status = err instanceof CaseApiError ? err.status : 0;
      // 404: deleted or expired. 403: the key no longer opens it.
      setError(status === 404 ? c.desk.guestGone : status === 403 ? c.desk.guestRefused : err instanceof Error ? err.message : c.desk.guestError);
    } finally {
      setClaiming(false);
    }
  };

  const id = shortCaseId(guest.id);
  return (
    <li className="ws-case-row">
      <div className="ws-case-row-main">
        <p className="ws-case-row-title">
          {fillCopy(c.desk.caseTitle, { id })} <StatusBadge tone="info">{c.desk.olderCase}</StatusBadge>
        </p>
        {error && (
          <p className="ws-error" role="alert">
            {error}
          </p>
        )}
      </div>
      <div className="ws-case-row-actions">
        <button type="button" className="btn btn-primary btn-compact" onClick={claim} disabled={claiming} aria-label={fillCopy(c.desk.claimAria, { id })}>
          {claiming ? c.desk.claiming : c.desk.claim}
        </button>
        <button type="button" className="btn btn-secondary btn-compact" onClick={() => removeGuestCase(guest.id)}>
          {c.desk.forget}
        </button>
      </div>
    </li>
  );
}
