import type { PapersCopy } from "../../public/copy/types";
import { msg } from "../../../i18n/format";
import { serverT } from "../../../i18n/server";
import { ILLUSTRATIVE_LINES, formatINR, type LineStatus } from "../../../lib/illustrativeBill";
import { Mark, type MarkName } from "../parts";

const STATUS: Record<LineStatus, string> = {
  overcharged: msg("Above reference"),
  within_benchmark: msg("Within reference"),
  bundled: msg("Usually included elsewhere"),
  not_benchmarked: msg("Not compared"),
};
const STATUS_MARK: Record<LineStatus, MarkName> = { overcharged: "up", within_benchmark: "yes", bundled: "ask", not_benchmarked: "none" };

const SCALE = Math.max(...ILLUSTRATIVE_LINES.map((l) => Math.max(l.billed, l.reference ?? 0)));
const pct = (n: number) => `${((n / SCALE) * 100).toFixed(2)}%`;

/** The made-up five-line bill, each line drawn against its real CGHS reference. */
export async function BillPaper({ copy }: { copy: PapersCopy["billnyay"] }) {
  const { tr } = await serverT();
  return (
    <div className="hp-bill">
      <p className="hp-legend">
        <span><i className="hp-swatch" aria-hidden="true" />{copy.billed}</span>
        <span><i className="hp-swatch hp-swatch-ref" aria-hidden="true" />{copy.reference}</span>
      </p>
      <ul>
        {ILLUSTRATIVE_LINES.map((l, i) => {
          const compared = l.reference !== null && l.status !== "bundled";
          return (
            <li key={l.id} className={`hp-bill-${l.status}`} style={{ "--i": i } as React.CSSProperties}>
              <span className="hp-bill-name">{tr(l.label)}</span>
              <span className="hp-bill-amount">
                {formatINR(l.billed)}
                {compared && <small> / {formatINR(l.reference ?? 0)}</small>}
              </span>
              <span className="hp-bar" aria-hidden="true">
                <i style={{ "--to": pct(l.billed) } as React.CSSProperties} />
                {compared && <b style={{ "--at": pct(l.reference ?? 0) } as React.CSSProperties} />}
              </span>
              <span className="hp-bill-status">
                <Mark name={STATUS_MARK[l.status]} />
                {tr(STATUS[l.status])}
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
