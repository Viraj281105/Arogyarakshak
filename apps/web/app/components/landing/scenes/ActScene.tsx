import type { StoryCopy } from "../../public/copy/types";
import { Flow, Paper } from "../parts";

/** Scene 4: the draft, three stepping stones with their dates, and the 90-day ring. */
export function ActScene({ copy }: { copy: StoryCopy["act"] }) {
  return (
    <ul className="hp-stage">
      <li className="hp-prop">
        <Paper heading={copy.draft} tone="draft" lines={5} />
        <span className="hp-label">{copy.draftNote}</span>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop hp-prop-wide">
        <ol className="hp-stones">
          {copy.steps.map((s, i) => (
            <li key={s.who} style={{ "--i": i } as React.CSSProperties}>
              <b aria-hidden="true">{i + 1}</b>
              <strong>{s.who}</strong>
              <span>{s.by}</span>
            </li>
          ))}
        </ol>
      </li>
      <li className="hp-prop">
        <span className="hp-dial">
          <svg viewBox="0 0 100 100" aria-hidden="true" focusable="false">
            <circle cx="50" cy="50" r="42" />
            <circle className="hp-dial-left" cx="50" cy="50" r="42" pathLength={100} />
          </svg>
          <strong>{copy.dial}</strong>
        </span>
        <span className="hp-label">{copy.dialNote}</span>
      </li>
    </ul>
  );
}
