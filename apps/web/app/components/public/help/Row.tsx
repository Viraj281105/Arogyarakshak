import React from "react";

/**
 * A closed row that opens to its full text (native disclosure, no JS). The id sits on the content,
 * not on the row: browsers open a closed row when an address points inside it.
 */
export function Row({ id, title, note, mark, module, children }: {
  id: string;
  title: string;
  note?: React.ReactNode;
  mark?: React.ReactNode;
  module?: string;
  children: React.ReactNode;
}) {
  return (
    <details className="hlp-row" data-module={module}>
      <summary>
        {mark}
        <span className="hlp-row-title">
          <strong>{title}</strong>
          {note && <small>{note}</small>}
        </span>
      </summary>
      <div id={id} className="hlp-row-body">
        {children}
      </div>
    </details>
  );
}
