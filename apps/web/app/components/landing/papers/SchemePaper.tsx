import type { PapersCopy } from "../../public/copy/types";
import { Flow, Mark } from "../parts";

export function SchemePaper({ copy }: { copy: PapersCopy["schemesetu"] }) {
  return (
    <>
      <ul className="hp-stage">
        <li className="hp-prop">
          <svg className="hp-house" viewBox="0 0 120 100" aria-hidden="true" focusable="false">
            <path d="M12 50L60 12l48 38M24 44v46h72V44M50 90V64h20v26" />
          </svg>
          <span className="hp-label">{copy.home}</span>
        </li>
        <li className="hp-join" aria-hidden="true"><Flow /></li>
        {copy.doors.map((d, i) => (
          <li key={d.name} className="hp-door" data-open={i === 0 || undefined}>
            <span className="hp-door-frame" aria-hidden="true"><i /></span>
            <strong>{d.name}</strong>
            <span className="hp-door-result">
              <Mark name={i === 0 ? "yes" : "ask"} />
              {d.result}
            </span>
          </li>
        ))}
      </ul>
      <p className="hp-note">{copy.ask}</p>
    </>
  );
}
