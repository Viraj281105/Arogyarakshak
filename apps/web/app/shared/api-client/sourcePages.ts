// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

// What the server knows about the official pages behind an answer (plan item S8, ADR-085).
type Page = Partial<Pick<components["schemas"]["Citation"], "page_warning" | "last_looked_on" | "in_our_words">>;
export type PageWarning = NonNullable<Page["page_warning"]>;

const WORST_FIRST: readonly string[] = ["CHANGED", "GONE", "LONG_AGO"];

/** Each warning once, with the earliest day it holds for. A warning newer than this app stays in the list, at its end. */
export function pageWarnings(pages: readonly (Page | null | undefined)[]): { warning: PageWarning; on: string }[] {
  const found = new Map<PageWarning, string>();
  for (const page of pages) {
    if (!page?.page_warning) continue;
    const on = page.last_looked_on ?? "", before = found.get(page.page_warning);
    if (before === undefined || on < before) found.set(page.page_warning, on);
  }
  const place = (warning: string) => (WORST_FIRST.indexOf(warning) + WORST_FIRST.length + 1) % (WORST_FIRST.length + 1);
  return [...found].map(([warning, on]) => ({ warning, on })).sort((a, b) => place(a.warning) - place(b.warning));
}

/** What the source says, in plain words: our summary, in the reader's language where there is one. */
export const sourceSays = (page: Page, lang: string): string | null => page.in_our_words?.[lang] ?? page.in_our_words?.en ?? null;
