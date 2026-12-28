import React from "react";
import type { components } from "../../../shared/api-client";

export type Source = components["schemas"]["Citation"];

/** Publisher and address, not only the title: several official pages have the same title. */
export function SourceLink({ source }: { source: Source }) {
  return <a href={source.url} target="_blank" rel="noopener noreferrer">{`${source.publisher.split(",")[0]} (${new URL(source.url).host})`}</a>;
}
