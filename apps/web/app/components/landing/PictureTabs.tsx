"use client";

import React, { useEffect, useRef, useState } from "react";
import { indexFromHash, nextTabIndex } from "./tabState";

/**
 * A picture you step through: a row of tabs and one panel each (roving tabindex, arrow keys).
 * Labels and panels are rendered on the server and passed in as nodes, so the pictures and their
 * text ship no client JS. An address hash (`#paper-billnyay`) opens its tab: each tab button
 * carries that id, so the browser scrolls to it by itself.
 */
export function PictureTabs({
  prefix,
  ids,
  labels,
  panels,
  label,
  className,
  next,
  aside,
}: {
  prefix: string;
  ids: readonly string[];
  labels: readonly React.ReactNode[];
  panels: readonly React.ReactNode[];
  label: string;
  className: string;
  /** Label of a "next" button, shown on every panel but the last. */
  next?: string;
  /** What goes with the open tab but is not part of its picture (My cases: the upload box). */
  aside?: (id: string) => React.ReactNode;
}) {
  const [active, setActive] = useState(0);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);

  useEffect(() => {
    const open = () => {
      const i = indexFromHash(window.location.hash, prefix, ids);
      if (i >= 0) setActive(i);
    };
    const frame = requestAnimationFrame(open);
    window.addEventListener("hashchange", open);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("hashchange", open);
    };
  }, [prefix, ids]);

  const focusTab = (i: number) => {
    setActive(i);
    tabs.current[i]?.focus({ preventScroll: true });
  };

  const onKeyDown = (e: React.KeyboardEvent, i: number) => {
    const to = nextTabIndex(e.key, i, ids.length);
    if (to === null) return;
    e.preventDefault();
    focusTab(to);
  };

  return (
    <div className={`hp-tabs ${className}`}>
      <div className="hp-tablist" role="tablist" aria-label={label}>
        {ids.map((id, i) => (
          <button
            key={id}
            ref={(el) => {
              tabs.current[i] = el;
            }}
            type="button"
            role="tab"
            id={`${prefix}-${id}`}
            aria-selected={active === i}
            aria-controls={`${prefix}-panel-${id}`}
            tabIndex={active === i ? 0 : -1}
            className="hp-tab"
            data-module={id}
            data-done={i < active || undefined}
            onClick={() => setActive(i)}
            onKeyDown={(e) => onKeyDown(e, i)}
          >
            {labels[i]}
          </button>
        ))}
      </div>
      {aside && <div className="hp-aside">{aside(ids[active])}</div>}
      {ids.map((id, i) => (
        <div key={id} role="tabpanel" id={`${prefix}-panel-${id}`} aria-labelledby={`${prefix}-${id}`} hidden={active !== i} tabIndex={0} className="hp-panel" data-module={id}>
          {panels[i]}
          {next && i < ids.length - 1 && (
            <button type="button" className="btn btn-ghost hp-next" onClick={() => focusTab(i + 1)}>
              {next}
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
