import type { NextConfig } from "next";

// `page.dev.tsx` files (the /motion-lab and /primitives galleries) are routes only under
// `next dev`; production builds do not see them, so dev-only galleries ship no client JS
// (WS4 bundle budget).
const DEFAULT_EXTENSIONS = ["tsx", "ts", "jsx", "js"];

const PAPER_PAGES = ["billnyay", "daavisetu", "bimanyay", "schemesetu", "dawacheck"];

/**
 * Addresses that moved. The first two are Wave 3 M2 route moves: permanent (308) so bookmarks and
 * links in older docs keep working; Next passes the query string (e.g. `?tab=safety`) through.
 * The rest are the pages merged into the home page and /help (ADR-052): temporary (307) until the
 * July 2027 release, because browsers remember a permanent one.
 */
export const ROUTE_REDIRECTS = [
  { source: "/clinical-review", destination: "/review", permanent: true },
  { source: "/clinical-review/:path*", destination: "/review/:path*", permanent: true },
  { source: "/platform", destination: "/#papers", permanent: false },
  { source: "/platform/kadi", destination: "/#story", permanent: false },
  ...PAPER_PAGES.map((id) => ({ source: `/platform/${id}`, destination: `/#paper-${id}`, permanent: false })),
  { source: "/how-it-works", destination: "/#story", permanent: false },
  { source: "/security", destination: "/help#privacy", permanent: false },
  { source: "/about", destination: "/help#about", permanent: false },
];

const nextConfig: NextConfig = {
  pageExtensions:
    process.env.NODE_ENV === "development" ? ["dev.tsx", ...DEFAULT_EXTENSIONS] : DEFAULT_EXTENSIONS,
  async redirects() {
    return ROUTE_REDIRECTS.map((r) => ({ ...r }));
  },
};

export default nextConfig;
