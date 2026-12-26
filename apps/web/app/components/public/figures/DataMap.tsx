import { Fragment } from "react";
import type { DataMapCopy } from "../copy/types";

const ICONS: Record<DataMapCopy["steps"][number]["id"], string> = {
  device: "M7 3h10a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM11 18h2",
  memory: "M7 7h10v10H7zM10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4",
  database: "M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3",
  erased: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5",
};

/** Where a document and its details go (Server Component). Every label is real text; only the icons are drawings. */
export function DataMap({ copy }: { copy: DataMapCopy }) {
  return (
    <figure className="hlp-map" aria-label={copy.label}>
      <ol>
        {copy.steps.map((s) => (
          <Fragment key={s.id}>
            <li className="hlp-stop" data-step={s.id}>
              <svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                <path d={ICONS[s.id]} />
              </svg>
              <strong>{s.title}</strong>
              <p>{s.body}</p>
              <p className="hlp-when">{s.when}</p>
            </li>
            {s.id === "memory" && (
              <li className="hlp-side">
                <strong>{copy.side.title}</strong>
                <p>{copy.side.body}</p>
                <p className="hlp-when">{copy.side.when}</p>
              </li>
            )}
          </Fragment>
        ))}
      </ol>
    </figure>
  );
}
