import type { Translate } from '../translations/tr';

// This is the web app's apps/web/app/lib/priceList.ts with only the import changed; tests/web_twins.test.ts fails if they drift apart.
/** What an answer says about the price list it was made with. */
export interface PriceListFacts {
  prices_from: string;
  latest_order?: string | null;
  reference_entry_count: number;
  reference_outdated: boolean;
}

// Midday keeps a calendar day the same day in every time zone.
const day = (iso: string, locale: string) => new Date(`${iso}T12:00:00`).toLocaleDateString(locale, { day: 'numeric', month: 'long', year: 'numeric' });

/** Shown above the prices from the day NPPA's next ceilings are due. */
export const outdatedNote = (tr: Translate): string =>
  tr('These prices are out of date: NPPA sets new ceilings every 1 April. A price called above the ceiling here may be within the new one, so check it on Pharma Sahi Daam first.');

/** Which prices were used. The dates and the count come from the server, so a new list needs no new app. */
export function priceListNote(list: PriceListFacts, tr: Translate, locale: string): string {
  return [
    tr('The list has {count} ceilings, in force from {date}.', { count: list.reference_entry_count, date: day(list.prices_from, locale) }),
    list.latest_order ? tr('Some were changed by later orders, the last of {date}.', { date: day(list.latest_order, locale) }) : '',
    tr('They do not include GST, so a price is called above only when it is more than the ceiling plus 5%. An older bill had other ceilings.'),
    tr('NPPA sets new ceilings every April. Check a price on Pharma Sahi Daam before you object to it.'),
  ]
    .filter(Boolean)
    .join(' ');
}
