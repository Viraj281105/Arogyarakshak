/**
 * The API origin from NEXT_PUBLIC_API_URL (inlined at build time):
 * - unset: local development, http://localhost:47101;
 * - "same-origin": "" so every request goes to the page's own site. Published images use this:
 *   the proxy (infrastructure/proxy/Caddyfile) sends /api to the API, so one image serves any domain;
 * - anything else: that URL, without a trailing slash.
 * Every request in the web client is built from API_BASE, all of them in the browser.
 */
export function resolveApiBase(value: string | undefined): string {
  const v = (value ?? "").trim();
  if (v === "") return "http://localhost:47101";
  if (v.toLowerCase() === "same-origin") return "";
  return v.replace(/\/+$/, "");
}

export const API_BASE = resolveApiBase(process.env.NEXT_PUBLIC_API_URL);

/**
 * Where a page opened at 127.0.0.1 should go when the API is on localhost, else null. The two
 * names are different sites to a browser, so sign-in and every credentialed call would fail.
 */
export function canonicalPageUrl(pageUrl: string, apiBase: string): string | null {
  if (apiBase === "") return null; // same-origin: the page and the API are one site
  const page = new URL(pageUrl);
  if (page.hostname !== "127.0.0.1" || new URL(apiBase).hostname !== "localhost") return null;
  page.hostname = "localhost";
  return page.toString();
}

// Typed through globalThis because the mobile app's type check, without DOM types, reads web modules.
const browser = (globalThis as { location?: { href: string; replace(url: string): void } }).location;
const canonical = browser && canonicalPageUrl(browser.href, API_BASE);
if (browser && canonical) browser.replace(canonical);
