// Pure helpers of PictureTabs (tests/home_page.test.ts).

/** The tab an address hash names (`#paper-billnyay` → its index), or -1. */
export function indexFromHash(hash: string, prefix: string, ids: readonly string[]): number {
  const start = `#${prefix}-`;
  return hash.startsWith(start) ? ids.indexOf(hash.slice(start.length)) : -1;
}

/** The tab a key moves to (arrows wrap, Home and End jump), or null for any other key. */
export function nextTabIndex(key: string, current: number, count: number): number | null {
  switch (key) {
    case "ArrowRight":
    case "ArrowDown":
      return (current + 1) % count;
    case "ArrowLeft":
    case "ArrowUp":
      return (current - 1 + count) % count;
    case "Home":
      return 0;
    case "End":
      return count - 1;
    default:
      return null;
  }
}
