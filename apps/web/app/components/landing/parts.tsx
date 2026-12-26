import React from "react";

// Drawing pieces shared by the home page pictures. Server Components: plain markup, no client JS.
// Everything that carries meaning is real text beside the drawing; the drawings are hidden from
// assistive technology.

/** A sheet of paper: a heading, an optional marked line, and drawn lines of "writing". */
export function Paper({ heading, marked, masked, tone = "plain", lines = 4, className = "" }: {
  heading?: string;
  marked?: string;
  /** Cover the first lines with bars, as the redaction does. */
  masked?: boolean;
  tone?: "plain" | "rejected" | "draft" | "gone";
  lines?: number;
  className?: string;
}) {
  return (
    <div className={`hp-paper hp-paper-${tone} ${className}`.trim()}>
      {heading && <strong className="hp-paper-heading">{heading}</strong>}
      {Array.from({ length: 2 }, (_, i) => (
        <i key={`a${i}`} className={masked ? "hp-line hp-line-masked" : "hp-line"} aria-hidden="true" />
      ))}
      {marked && <span className="hp-marked">{marked}</span>}
      {Array.from({ length: Math.max(0, lines - 2) }, (_, i) => (
        <i key={`b${i}`} className="hp-line" aria-hidden="true" />
      ))}
    </div>
  );
}

/** The arrow between two parts of a picture; it points down when the picture stacks on a phone. */
export function Flow() {
  return (
    <svg className="hp-flow" width="40" height="24" viewBox="0 0 40 24" aria-hidden="true" focusable="false">
      <path d="M2 12h33M27 4l8 8-8 8" />
    </svg>
  );
}

const MARKS = {
  yes: "M5 12.5l4.2 4.2L19 7",
  no: "M6 6l12 12M18 6L6 18",
  ask: "M9 9a3 3 0 1 1 4.6 2.5c-1 .7-1.6 1.3-1.6 2.5M12 18h.01",
  none: "M6 12h12",
  up: "M12 19V5M6 11l6-6 6 6",
} as const;
export type MarkName = keyof typeof MARKS;

/** A round mark. Always beside words, so its colour and shape are never the only signal. */
export function Mark({ name }: { name: MarkName }) {
  return (
    <span className={`hp-mark hp-mark-${name}`} aria-hidden="true">
      <svg width="16" height="16" viewBox="0 0 24 24" focusable="false">
        <path d={MARKS[name]} />
      </svg>
    </span>
  );
}

export function SyntheticPill({ children }: { children: React.ReactNode }) {
  return <span className="hp-pill">{children}</span>;
}
