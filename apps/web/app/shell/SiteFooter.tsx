"use client";

import React from "react";
import { FOOTER_ITEMS } from "./nav";
import { useLanguage } from "./ShellProvider";
import { shellCopy } from "./shellCopy";
import { TransitionLink } from "./TransitionLink";
import { useT } from "../i18n/useT";

/**
 * Site footer: a short strip on every page. One row of links to the public pages (Home and My cases
 * are in the header), one note on data and prices with its sources, and the legal line.
 */
export function SiteFooter() {
  const tr = useT();
  const [lang] = useLanguage();
  const copy = shellCopy[lang];
  const f = copy.footer;
  return (
    <footer className="site-footer">
      <div className="shell-container site-footer-top">
        <p className="site-footer-brand">
          <span className="ar-wordmark ar-wordmark--light" style={{ "--ar-wordmark-size": "30px" } as React.CSSProperties}>
            {/* eslint-disable-next-line @next/next/no-img-element -- static SVG, no JS in this client footer */}
            <img src="/brand/ar-emblem-primary.svg" width={30} height={30} alt="" className="ar-emblem ar-only-light" />
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src="/brand/ar-emblem-dark.svg" width={30} height={30} alt="" className="ar-emblem ar-only-dark" />
            <span className="ar-wordmark-text">
              <span className="ar-wordmark-name">{tr("Arogya")}<span className="ar-wordmark-name-b">{tr("Rakshak")}</span>
              </span>
              {lang === "en" && (
                <span className="ar-wordmark-sub" lang="hi">
                  आरोग्यरक्षक
                </span>
              )}
            </span>
          </span>
          <span className="site-chip">{f.academic}</span>
        </p>
        <nav aria-label={f.explore}>
          <ul className="site-footer-links">
            {FOOTER_ITEMS.map((item) => (
              <li key={item.key}>
                <TransitionLink href={item.href}>{copy.nav[item.key]}</TransitionLink>
              </li>
            ))}
          </ul>
        </nav>
      </div>

      <div className="shell-container site-footer-notes">
        <p>{f.statutoryNote}</p>
        <p>
          <strong>{f.sources}:</strong> {f.cghsRef} · {f.irdaiRef} · {f.nppaRef}
        </p>
      </div>

      <div className="shell-container site-footer-base">
        <p>{f.copyright}</p>
        <ul className="site-footer-badges">
          <li className="badge badge-demo">{f.notAdvice}</li>
          <li className="badge badge-human-reviewed">{f.zeroRetention}</li>
        </ul>
      </div>
    </footer>
  );
}
