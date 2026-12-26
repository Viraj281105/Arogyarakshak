// Public-site routes (Wave 3 M3). Kept apart from the page copy so that client code can use them
// without pulling the copy into its bundle.

export const PUBLIC_ROUTES = {
  platform: "/platform",
  howItWorks: "/how-it-works",
  security: "/security",
  about: "/about",
  help: "/help",
} as const;
export type PublicRouteKey = keyof typeof PUBLIC_ROUTES;
