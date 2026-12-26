import type { StoryCopy } from "../../public/copy/types";
import { Flow, Mark, type MarkName } from "../parts";

const OUTCOME_MARKS: readonly MarkName[] = ["yes", "ask", "none"];

/** Scene 3: facts on one side of a balance, the rules on the other, and the three possible answers. */
export function CheckScene({ copy }: { copy: StoryCopy["check"] }) {
  return (
    <ul className="hp-stage">
      <li className="hp-prop hp-prop-wide">
        <svg className="hp-scale" viewBox="0 0 320 170" aria-hidden="true" focusable="false">
          <path className="hp-scale-post" d="M160 22v128M118 152h84" />
          <g className="hp-scale-beam">
            <path d="M56 44h208" />
            <path d="M56 44l-34 62h68zM264 44l-34 62h68z" />
            <path className="hp-scale-pan" d="M18 106h76a38 22 0 0 1-76 0zM226 106h76a38 22 0 0 1-76 0z" />
            <g className="hp-scale-facts">
              <rect x="30" y="86" width="24" height="18" rx="4" />
              <rect x="58" y="86" width="24" height="18" rx="4" />
              <rect x="44" y="65" width="24" height="18" rx="4" />
            </g>
            <path className="hp-scale-book" d="M238 74c10-5 18-5 26 1 8-6 16-6 26-1v29c-10-5-18-5-26 1-8-6-16-6-26-1zM264 75v29" />
          </g>
          <circle cx="160" cy="24" r="7" />
        </svg>
        <span className="hp-pair">
          <span className="hp-label">{copy.facts}</span>
          <span className="hp-label">
            {copy.rulebook}
            <small>{copy.rule}</small>
          </span>
        </span>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop hp-prop-wide">
        <ul className="hp-outcomes">
          {copy.outcomes.map((o, i) => (
            <li key={o} data-here={i === 0 || undefined}>
              <Mark name={OUTCOME_MARKS[i]} />
              {o}
            </li>
          ))}
        </ul>
      </li>
    </ul>
  );
}
