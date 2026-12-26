import type { StoryCopy } from "../../public/copy/types";
import { Flow, Mark, Paper } from "../parts";

/** Scene 1: consent first, then a phone held over the letter. */
export function UploadScene({ copy, letter }: { copy: StoryCopy["upload"]; letter: { title: string; reason: string } }) {
  return (
    <ul className="hp-stage">
      <li className="hp-consent">
        <span className="hp-tick">
          <Mark name="yes" />
          <strong>{copy.consent}</strong>
        </span>
        <span className="hp-note">{copy.note}</span>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop">
        <div className="hp-phone">
          <Paper heading={letter.title} marked={letter.reason} tone="rejected" lines={5} />
          <i className="hp-shutter" aria-hidden="true" />
        </div>
        <span className="hp-label">{copy.photo}</span>
      </li>
    </ul>
  );
}
