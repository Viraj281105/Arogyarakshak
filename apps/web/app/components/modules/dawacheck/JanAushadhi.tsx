"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import { JAN_AUSHADHI, janAushadhiText } from "../../../lib/janAushadhi";

/** Where to look for a cheaper generic. Nothing the person typed is sent with these links. */
export function JanAushadhi({ medicine }: { medicine?: string }) {
  const tr = useT();
  const text = janAushadhiText(tr, medicine);
  const link = (href: string, label: string) => (
    <a className="btn btn-secondary btn-compact" href={href} target="_blank" rel="noopener noreferrer">{label}</a>
  );
  return (
    <section className="case-panel bn-card" aria-labelledby="dc-generic-title">
      <h3 id="dc-generic-title">{text.title}</h3>
      <p>{text.what}</p>
      <p>{text.how}</p>
      <p className="bn-notice is-warning">{text.limits}</p>
      <div className="bn-actions-row">
        {link(JAN_AUSHADHI.android, tr("App for Android (new tab)"))}
        {link(JAN_AUSHADHI.iphone, tr("App for iPhone (new tab)"))}
        <a className="btn btn-secondary btn-compact" href={JAN_AUSHADHI.phone}>{tr("Call 1800-180-8080 (toll-free)")}</a>
        {link(JAN_AUSHADHI.release, tr("The government's reply (new tab)"))}
      </div>
    </section>
  );
}
