// Public-site ids and addresses. Pure data, no JSX, small on purpose: client code imports it, so it
// must not pull the page copy (copy/en.ts) into the JS bundle.
import type { Language } from "../../shared/i18n/types";
import { PUBLIC_ROUTES } from "./publicRoutes";

export { PUBLIC_ROUTES, type PublicRouteKey } from "./publicRoutes";

/** Kadi first (the shared document layer), then the five checks in MODULE_ORDER. */
export const PUBLIC_MODULE_IDS = ["kadi", "billnyay", "daavisetu", "bimanyay", "schemesetu", "dawacheck"] as const;
export type PublicModuleId = (typeof PUBLIC_MODULE_IDS)[number];

/** The closed row of one capability on /help: its limits, sources and worked example. */
export function limitsHref(id: PublicModuleId): string {
  return `${PUBLIC_ROUTES.help}#limits-${id}`;
}

/**
 * Shown on public pages when the UI language is Hindi or Marathi: the page text itself is English
 * only until a native speaker writes and reviews it. NEEDS NATIVE-SPEAKER QA (engineering-written).
 */
export const PUBLIC_LANGUAGE_NOTICE: Record<Exclude<Language, "en">, string> = {
  hi: "यह हिंदी अनुवाद मशीन से किया गया है और किसी मूल भाषी ने अभी इसकी समीक्षा नहीं की है। महत्वपूर्ण बात अंग्रेज़ी पाठ से मिलाएँ।",
  mr: "हा मराठी अनुवाद यंत्राने केला आहे आणि अद्याप मूळ भाषकाने त्याचे पुनरावलोकन केलेले नाही. महत्त्वाची गोष्ट इंग्रजी मजकुराशी ताडून पाहा.",
}
