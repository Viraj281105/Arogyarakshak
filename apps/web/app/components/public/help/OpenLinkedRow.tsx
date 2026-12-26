"use client";

import { useEffect } from "react";

/** Opens the closed row an address points into (`/help#limits-billnyay`), for browsers that do not. */
export function OpenLinkedRow() {
  useEffect(() => {
    const open = () => {
      const target = document.getElementById(window.location.hash.slice(1));
      const row = target?.closest("details");
      if (!target || !row || row.open) return;
      row.open = true;
      target.scrollIntoView();
    };
    open();
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  }, []);
  return null;
}
