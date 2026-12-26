"use client";

import React, { useMemo } from "react";
import { DemoBanner, DemoPill, useDemoStatus } from "../demo/DemoBanner";
import { useHeaderSlot } from "../../shell/ShellProvider";
import { PublicLanguageNotice } from "../public/PublicLanguageNotice";

/**
 * Frame of the public landing page (`/`): the demo banner and pill, and the language notice. The
 * sections are Server Components rendered by app/page.tsx, so their content ships no client JS.
 */
export function LandingPage({ children }: { children: React.ReactNode }) {
  const demoStatus = useDemoStatus();
  useHeaderSlot(useMemo(() => <DemoPill status={demoStatus} />, [demoStatus]));
  return (
    <>
      <div className="lp-backdrop" aria-hidden="true" />
      <div className="container">
        <DemoBanner status={demoStatus} />
        <PublicLanguageNotice />
        <div className="lp">{children}</div>
      </div>
    </>
  );
}
