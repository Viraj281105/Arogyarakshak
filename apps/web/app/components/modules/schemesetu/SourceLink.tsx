import React from "react";
import { useT } from "../../../i18n/useT";
import type { components } from "../../../shared/api-client";

export type Source = components["schemas"]["Citation"];

/** A browser opens a PDF at the page that is named in the address. */
export const atPage = ({ url, pages }: Source): string => (pages && /\.pdf$/i.test(url) ? `${url}#page=${parseInt(pages, 10)}` : url);

/** Publisher and address, not only the title: several official pages have the same title. A long order also names its page. */
export function SourceLink({ source }: { source: Source }) {
  const tr = useT();
  return (
    <>
      <a href={atPage(source)} target="_blank" rel="noopener noreferrer">
        {`${source.publisher.split(",")[0]} (${new URL(source.url).host})`}{source.pages && `, ${tr("page {pages}", { pages: source.pages })}`}
      </a>
      {source.page_warning && <> <span className="badge badge-warning">{tr("May be out of date")}</span></>}
    </>
  );
}
