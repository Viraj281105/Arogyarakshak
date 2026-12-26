import type { StoryCopy } from "../../public/copy/types";
import { Flow, Paper } from "../parts";

/** Scene 2: names covered, facts lifted out, the file gone, and the side road to Groq. */
export function ReadScene({ copy, letter }: { copy: StoryCopy["read"]; letter: { title: string; reason: string } }) {
  return (
    <>
      <ul className="hp-stage">
        <li className="hp-prop">
          <Paper heading={letter.title} marked={letter.reason} masked lines={5} />
          <span className="hp-label">{copy.masked}</span>
        </li>
        <li className="hp-join" aria-hidden="true"><Flow /></li>
        <li className="hp-prop hp-prop-wide">
          <ul className="hp-facts">
            {copy.facts.map((f, i) => (
              <li key={f} style={{ "--i": i } as React.CSSProperties}>{f}</li>
            ))}
          </ul>
        </li>
        <li className="hp-prop">
          <Paper tone="gone" lines={5} />
          <span className="hp-label">{copy.fileGone}</span>
        </li>
      </ul>
      <p className="hp-sideroad">
        <strong>{copy.groq}</strong>
        <span>{copy.groqWhen}</span>
      </p>
    </>
  );
}
