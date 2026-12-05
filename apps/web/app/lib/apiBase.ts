/**
 * The API origin, inlined at build time from NEXT_PUBLIC_API_URL. The single definition
 * every request in the web client uses (it was previously repeated in four places).
 */
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:47101";

/**
 * Where a page opened at 127.0.0.1 should go when the API is on localhost, else null. The two
 * names are different sites to a browser, so sign-in and every credentialed call would fail.
 */
export function canonicalPageUrl(pageUrl: string, apiBase: string): string | null {
  const page = new URL(pageUrl);
  if (page.hostname !== "127.0.0.1" || new URL(apiBase).hostname !== "localhost") return null;
  page.hostname = "localhost";
  return page.toString();
}

// Typed through globalThis because the mobile app's type check, without DOM types, reads web modules.
const browser = (globalThis as { location?: { href: string; replace(url: string): void } }).location;
const canonical = browser && canonicalPageUrl(browser.href, API_BASE);
if (browser && canonical) browser.replace(canonical);
