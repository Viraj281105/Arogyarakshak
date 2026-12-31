import type { Translate } from '../translations/tr';

// This is the web app's apps/web/app/lib/janAushadhi.ts with only the import changed; tests/web_twins.test.ts fails if they drift apart.
/** Their site asks for permission before anyone links to it or copies its price and shop lists (ADR-081), so these go elsewhere. */
export const JAN_AUSHADHI = {
  android: 'https://play.google.com/store/apps/details?id=in.gov.pmbjp',
  iphone: 'https://apps.apple.com/in/app/jan-aushadhi-sugam-pmbi/id1476574620',
  phone: 'tel:18001808080',
  release: 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2292338',
};

/** The ingredient of the last check; not when it was only matched by similar spelling, because that may be another medicine. */
export const searchFor = (check?: { active_ingredient: string; match_method?: string } | null) =>
  check && check.match_method !== 'fuzzy_phonetic' ? check.active_ingredient : undefined;

export const janAushadhiText = (tr: Translate, medicine?: string) => ({
  title: tr('Look for a cheaper generic'),
  what: tr('Jan Aushadhi shops sell generic medicines under a government scheme. The government says they are typically 50% to 80% cheaper than branded ones (reply in the Lok Sabha, 31 July 2026).'),
  how: `${tr('Their official app, Jan Aushadhi Sugam, shows medicines, prices and shops.')} ${
    medicine ? tr('Search for the ingredient, not the brand: {medicine}.', { medicine }) : tr('Search for the ingredient, not the brand.')
  }`,
  limits: tr('DawaCheck does not know their prices or stock, so call the shop before you go. Ask your doctor or pharmacist before you change to another product.'),
});
