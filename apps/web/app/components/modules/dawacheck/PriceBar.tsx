"use client";

import React from "react";
import type { PriceCheck, PriceCheckView } from "../../../lib/dawacheck";
import { useT } from "../../../i18n/useT";

const rupees = (n: number) => `₹${n.toFixed(2)}`;

/**
 * Per-unit price against the NPPA ceiling, on one scale. Draws only what the server
 * compared: without a per-unit price (CANNOT_COMPARE) only the ceiling is shown.
 */
export const PriceBar: React.FC<{ check: PriceCheck; view: PriceCheckView }> = ({ check, view }) => {
  const tr = useT();
  const unit = check.unit_label || tr("unit");
  const ceiling = check.nppa_ceiling_price;
  // The line a price must cross to be flagged: the ceiling plus GST.
  const allowed = check.max_price_with_gst ?? ceiling;
  const billed = view.verdict === "cannot_compare" ? null : (check.billed_unit_price ?? null);
  const scale = Math.max(allowed, billed ?? 0) * 1.15 || 1;
  const pct = (n: number) => `${((n / scale) * 100).toFixed(2)}%`;
  const over = billed !== null && billed > allowed;

  return (
    <figure className="dc-bar">
      <div
        className={`lp-bar dc-track ${billed === null ? "lp-bar-not_benchmarked" : over ? "lp-bar-overcharged" : "lp-bar-within_benchmark"}`}
        role="img"
        aria-label={
          billed === null
            ? tr("Not compared. NPPA ceiling {ceiling} per {unit}.", { ceiling: rupees(ceiling), unit })
            : tr("Paid {billed} per {unit}; NPPA ceiling {ceiling} per {unit}.", { billed: rupees(billed), ceiling: rupees(ceiling), unit })
        }
      >
        {billed !== null && <span className="lp-bar-base" style={{ width: pct(over ? allowed : billed) }} />}
        {over && billed !== null && <span className="lp-bar-excess" style={{ left: pct(allowed), width: pct(billed - allowed) }} />}
        <span className="lp-bar-ref" style={{ left: pct(allowed) }} />
      </div>
      <figcaption className="dc-bar-legend">
        <span>
          {billed === null ? tr("Paid per {unit}: not established", { unit }) : <>{tr("Paid per {unit}:", { unit })} <strong className="code-tabular">{rupees(billed)}</strong></>}
        </span>
        <span>
          <i className="lp-swatch lp-swatch-ref" aria-hidden="true" /> {tr("NPPA ceiling:")} <strong className="code-tabular">{rupees(ceiling)}</strong>
        </span>
      </figcaption>
    </figure>
  );
};
