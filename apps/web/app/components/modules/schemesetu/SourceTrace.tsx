"use client";

import React from "react";
import { LOCALE } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import { pageWarnings, sourceSays } from "../../../shared/api-client";
import { useLanguage } from "../../../shell/ShellProvider";
import { SourceLink, type Source } from "./SourceLink";
import { PAGE_WARNING } from "./words";

function useDay(): (iso: string) => string {
  const [lang] = useLanguage();
  return (iso) => new Intl.DateTimeFormat(LOCALE[lang], { day: "numeric", month: "long", year: "numeric" }).format(new Date(`${iso}T00:00`));
}

/** Says in full when a page behind the answer changed, went away, or was not looked at for long. Never folded away. */
export function PageWarnings({ pages }: { pages: Parameters<typeof pageWarnings>[0] }) {
  const tr = useT();
  const day = useDay();
  return <>{pageWarnings(pages).map(({ warning, on }) => <p key={warning} className="bn-notice is-warning">{tr(PAGE_WARNING[warning], { date: day(on) })}</p>)}</>;
}

/** From the answer to its official source: what the page says in plain words, where it stands, and when we last looked (ADR-085). */
export function SourceTrace({ sources }: { sources: Source[] }) {
  const tr = useT();
  const day = useDay();
  const [lang] = useLanguage();
  return (
    <details className="ws-fields">
      <summary className="ws-fields-summary"><span>{tr("Where this answer comes from")}</span></summary>
      <ul className="ss-carry">
        {sources.map((source) => {
          const says = sourceSays(source, lang);
          return (
            <li key={`${source.url} ${source.pages ?? ""}`}>
              {says && <span>{says}</span>}
              <span><SourceLink source={source} /></span>
              {source.last_looked_on && <span className="bn-fine">{tr("We last looked at this page on {date}.", { date: day(source.last_looked_on) })}</span>}
            </li>
          );
        })}
      </ul>
      <p className="bn-fine">{tr("This is our summary in plain words, not a quotation. The official page decides.")}</p>
    </details>
  );
}
