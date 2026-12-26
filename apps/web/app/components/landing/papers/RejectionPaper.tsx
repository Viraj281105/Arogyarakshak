import type { PapersCopy } from "../../public/copy/types";
import { Flow, Mark, Paper } from "../parts";

export function RejectionPaper({ copy, letterTitle }: { copy: PapersCopy["bimanyay"]; letterTitle: string }) {
  return (
    <ul className="hp-stage">
      <li className="hp-prop">
        <Paper heading={letterTitle} marked={copy.reason} tone="rejected" />
        <span className="hp-label">{copy.reasonLabel}</span>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop hp-prop-wide">
        <span className="hp-verdict">
          <Mark name="yes" />
          {copy.rule}
        </span>
      </li>
      <li className="hp-join" aria-hidden="true"><Flow /></li>
      <li className="hp-prop">
        <span className="hp-stack" aria-hidden="true">
          <Paper tone="draft" />
          <Paper tone="draft" />
          <Paper tone="draft" />
        </span>
        <span className="hp-label">{copy.result}</span>
      </li>
    </ul>
  );
}
