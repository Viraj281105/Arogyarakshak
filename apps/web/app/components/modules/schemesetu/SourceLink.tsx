import React from "react";
import { useT } from "../../../i18n/useT";
import type { components } from "../../../shared/api-client";

export type Source = components["schemas"]["Citation"];

/** Publisher and address, not only the title: several official pages have the same title. A long order also names its page. */
export function SourceLink({ source }: { source: Source }) {
  const tr = useT();
  return (
    <a href={source.url} target="_blank" rel="noopener noreferrer">
      {`${source.publisher.split(",")[0]} (${new URL(source.url).host})`}{source.pages && `, ${tr("page {pages}", { pages: source.pages })}`}
    </a>
  );
}
