import type { PapersCopy } from "../../public/copy/types";
import { Flow, Mark, Paper, type MarkName } from "../parts";

/** Marks for the four rows of the made-up case, in the order of copy.rows. */
const ROW_MARKS: readonly MarkName[] = ["yes", "yes", "no", "ask"];

export function AdmissionPaper({ copy }: { copy: PapersCopy["daavisetu"] }) {
  return (
    <ul className="hp-stage">
      <li className="hp-prop hp-prop-wide">
        <ul className="hp-checklist">
          {copy.rows.map((r, i) => (
            <li key={r.label}>
              <Mark name={ROW_MARKS[i]} />
              <span>{r.label}</span>
              <strong>{r.status}</strong>
            </li>
          ))}
        </ul>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop">
        <Paper tone="draft" lines={5} />
        <span className="hp-label">{copy.sheet}</span>
      </li>
    </ul>
  );
}
