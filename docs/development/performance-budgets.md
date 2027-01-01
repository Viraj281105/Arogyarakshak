# Performance budgets (WS0)

Budgets are enforced in CI (`.github/workflows/ci.yml`). Baseline measurements and the commands used to take them
are in [`performance-baseline.md`](performance-baseline.md).

| Surface | Metric | Budget | Enforced by |
|---|---|---|---|
| Web (`apps/web`) | Initial JS per route, gzip, excluding `noModule` polyfills (Wave 3 B1) | **170 KB**, with a ratchet for known violations (below) | `scripts/build-checks/web-bundle-budget.mjs`, `web-ci` job |
| Web `/` (mobile profile, 4x CPU, slow 4G) | Largest Contentful Paint | **2000 ms** (error; the spec target). Warning at 1500 ms | Lighthouse CI, `apps/web/lighthouserc.json` |
| Web `/` | Cumulative Layout Shift | **0.1** (error) | Lighthouse CI |
| Mobile (`apps/mobile`) | Android Hermes `.hbc` bundle | **2,300,000 B**, exported with `--source-maps` (old measure: 2,750,000 until 2026-12-25, 2,700,000 until 2026-12-16, 2,600,000 until 2026-12-14) | `scripts/build-checks/mobile-bundle-budget.mjs`, `mobile-ci` job |

## Web initial JS: 170 KB budget and the KNOWN_VIOLATIONS ratchet

Every route was already over 170 KB when the budget was introduced (WS0 baseline), so a flat 170 KB gate would
fail from day one. The check instead works as a ratchet over `KNOWN_VIOLATIONS` (`{ route: ceilingKB }`):

- A route not in the map fails if it is over 170 KB (170 passes, 171 fails).
- A route in the map fails if it is over its ceiling (it cannot grow).
- Ceilings have under 1 KB of headroom and were measured on Windows. If the first Linux CI build differs slightly, record the Linux measurement as the new ceiling here and in `KNOWN_VIOLATIONS`; that is a re-baseline, not a widening.
- A route in the map that is now at or under 170 KB fails with "remove it from KNOWN_VIOLATIONS", so fixes stick.
- A route in the map that no longer exists in the build fails.
- A missing `.next` build, or a route without a client reference manifest, throws instead of passing.

### Wave 3 M2 (2026-11-23): what is measured changed, and the workspace moved to `/app`

**Metric change (decision B1).** Until WS4 the measure summed every `<script src>` in the prerendered HTML,
including the polyfill chunk (`build-manifest.json` `polyfillFiles`, 38.70 KB gzip). Next renders that chunk as
`<script noModule>`, so every browser Next 16 supports (all module-capable) skips it; counting it made the
170 KB budget unreachable (the React/Next floor alone was 167.09 KB). `scripts/measure-baseline.mjs` now excludes the
polyfill files and **throws** if any prerendered page (nested pages included) loads one of them without `noModule`,
so the exclusion can never hide JS that is really downloaded. `--include-nomodule` (CLI) or
`{ includeNoModule: true }` still gives the old number for comparison. Nothing about the shipped JS changed with
the metric; only what is counted. The framework floor under the new measure is about 128.4 KB (React/Next runtime),
so a route has about 41 KB of its own client code before it hits 170 KB.

Fresh builds on Windows, Node 24.19.0, gzip KB. "Old measure" includes the `noModule` polyfills:

| Route | WS4 final, old measure | Same build, new measure | Wave 3 M2 final, new measure | M2 final, old measure | Ceiling |
|---|---|---|---|---|---|
| `/` (landing) | 222.26 | 183.56 | **162.23** | 200.93 | none (under 170; was 223, then 184) |
| `/app` (workspace, was on `/`) | — | — | **182.84** | 221.53 | **183** (the `/` entry moved here: 184 → 183) |
| `/review` (was `/clinical-review`) | 190.32 | 151.62 | **154.05** | 192.75 | none (was 191) |
| `/_not-found` | 179.84 | 141.14 | **143.57** | 182.26 | none (was 180) |
| `/_global-error` | 171.94 | 133.24 | **133.24** | 171.94 | none (was 172) |

What moved the numbers within M2 (new measure):
- `lucide-react` icon map in the shell (drawer + module tabs): +1.86 KB on every shell route (lucide runtime and
  five icons). Grouping all 29 icons in one module cost +3.9 KB because the shell then bundled every icon, so the
  map is split into `shell/icons/{moduleIcons,actionIcons,evidenceIcons}.ts`.
- Ctrl/Cmd+K launcher in the root layout: about +0.6 KB per route. The palette itself is a separate chunk fetched
  with a plain `import()` on first use (with `next/dynamic` the launcher cost +2.2 KB).
- `/` no longer ships `HomeWorkspace` (upload, case desk, module tabs): 183.56 → 162.23. `/app` carries it:
  182.84, under the ceiling it had as `/`.
- Component primitives (`components/ui`) are not imported by any production route yet; their CSS (`ui.css`) is
  global but ships no JS. The dev gallery `/primitives` is a `page.dev.tsx` route and is not built for production.

The ratchet itself is unchanged: ceilings only go down, entries under 170 KB must be deleted, and the `/` → `/app`
entry is a rename of the same workspace code with a lower ceiling, not a new allowance.

### WS4 (2026-11-18, old measure)

Ceilings are the measured gzip size rounded up to the next whole KB. WS4 (web shell, 2026-11-18, fresh builds on
Windows, Node 24.19.0) ratcheted them down:

| Route | WS0 measured (2026-11-15) | WS4 start (a3fffaa) | WS4 final | Ceiling |
|---|---|---|---|---|
| `/` | 254.76 | 254.24 | 222.26 | 223 (was 255) |
| `/clinical-review` | 202.39 | 201.87 | 190.32 | 191 (was 203) |
| `/motion-lab` | 230.70 | 230.63 | not built for production | removed (was 231) |
| `/_not-found` | 183.31 | 182.79 | 179.84 | 180 (was 184) |
| `/_global-error` | 174.57 | 174.57 | 171.94 | 172 (was 175) |

What changed (details in `docs/superpowers/specs/2026-11-18-ws4-web-shell-design.md`):

- Code splitting with `next/dynamic` for what is not on screen at first paint: the four inactive module views, the
  case desk (shown once a case exists), demo controls (demo mode only) and the three reviewer-workspace tabs (after
  sign-in), each with a sized `aria-busy` placeholder. BillNyay, the default tab, stays static.
- The static landing sections (hero, journey, reference coverage) are Server Components rendered by `app/page.tsx`
  and passed into the client `HomeWorkspace` as slots: their content ships no JS at all (moving them into a
  `next/dynamic` chunk would only have shifted the same bytes to hydration time).
- `/motion-lab` is a `page.dev.tsx` file; `next.config.ts` adds that page extension only under `next dev`.
- The 404/error pages use a plain anchor instead of `next/link` (Turbopack duplicated Link into the error,
  not-found and global-error entry chunks that every route loads).
- The app shell (header, drawer, footer on every route) costs about 6.2 KB gzip (layout chunk 3.43 KB before the
  shell, 9.67 KB after); it avoids the page dictionary and the shared i18n dictionary (tests enforce this).

### Where the bytes are (WS4 final build, gzip KB)

| Route | Polyfills (`noModule`) | React + Next runtime | Layout chunk (Next layout router + shell) | Error / global-error boundaries | Route chunks (app + libraries) | Total |
|---|---|---|---|---|---|---|
| `/` | 38.70 | 128.39 | 9.67 | 3.08 | 42.42 | 222.26 |
| `/clinical-review` | 38.70 | 128.39 | 9.67 | 3.08 | 10.49 | 190.32 |
| `/_not-found` | 38.70 | 128.39 | 9.67 | 3.08 | — | 179.84 |
| `/_global-error` | 38.70 | 128.39 | — | 4.85 (its own chunk) | — | 171.94 |

- Polyfills and the React/Next runtime are the same 167.09 KB for every route. On this measurement a route meets
  170 KB only with about 3 KB of its own client code; `/` carries about 55 KB above that floor (layout/shell 9.67,
  boundaries 3.08, route chunks 42.42) and `/clinical-review` about 23 KB.
- The 38.70 KB polyfill chunk is loaded with `noModule`, so module-capable browsers do not download it. In the
  Browser pane `/` fetched 10 scripts totalling 186.1 KB compressed (earlier WS4 build at 224.85 KB measured), i.e.
  the measured value minus the polyfills; no split chunk loaded at first paint. (WS4 kept counting polyfills;
  Wave 3 M2 stopped, see above.)
- The largest pieces left in the `/` route chunks: the full trilingual page dictionary (`translations.ts` including
  the shared i18n strings, ~11.2 KB), the read-aloud copy for three languages (`listenCopy.ts`, ~5.9 KB), the upload
  form + BillNyay view (~12.7 KB) and the explanation strings (~2.4 KB). Loading the hi/mr dictionaries only when
  chosen is the next lever (page-content work, Wave 3).

(WS4-era note, superseded by Wave 3 M2:) `/_not-found` had 0.16 KB of headroom and `/clinical-review` 0.68 KB. `/app` now
has 0.16 KB under 183; if the first Linux CI build measures slightly higher, record the Linux value as a re-baseline
(as for `/` in WS0), not a widening.

### Removing a KNOWN_VIOLATIONS entry

1. Reduce the route's size to 170 KB or less and rebuild (`cd apps/web && npm run build`).
2. Run `npm run check:web-budget`. It reports "remove it from KNOWN_VIOLATIONS" for the fixed route.
3. Delete that route's line from `KNOWN_VIOLATIONS` in `scripts/build-checks/web-bundle-budget.mjs`. Never raise a ceiling to make
   CI pass; lower it when a route shrinks but is still over budget.

## Lighthouse CI (LCP, CLS)

`apps/web/lighthouserc.json` lets `lhci` start `next start` (port 3123), runs 3 times against `http://localhost:3123/` (no
external URLs), mobile form factor with the same throttling as the baseline (simulated, 4x CPU slowdown, RTT 150 ms,
1638.4 Kbps), performance category only. Aggregation is the median.

- `cumulative-layout-shift` above 0.1: error.
- `largest-contentful-paint` above 2000 ms: error (the spec target). Above 1500 ms: warning.

The 2000 ms budget is the spec target, not a loosened number. The figures in `performance-baseline.md` (LCP about 2.3 s)
came from the Lighthouse 12.8.2 CLI; this gate ran `@lhci/cli` 0.16.1, which bundles Lighthouse 13.6, and on the same
machine it measured much lower (LCP 0.92-0.94 s on 2026-11-15, for the same profile). Since 2026-12-16 the gate runs
`@lhci/cli` 0.17.0 (Lighthouse 13.8.0); those figures have not been re-measured with it. The discrepancy between the two
tools is unexplained. If CI on a GitHub runner measures LCP above 2000 ms, investigate before loosening anything; any
loosening must be recorded here with the measured value and the reason.

**Node requirement:** `@lhci/cli` and its Lighthouse declare `engines.node >= 22.19`, so the Lighthouse step in `web-ci`
runs under Node 22 (a separate `actions/setup-node` step plus a root `npm ci` on Node 22). The rest of `web-ci` and
`foundation-checks` stay on Node 20; `foundation-checks` prints EBADENGINE warnings for `@lhci/cli`, which are accepted.
Run Lighthouse locally with Node 22.19 or newer.

`@lhci/cli` is a pinned root devDependency.

### CLS: fixed in WS4 (was 0.0964)

Before (lhci, 3 runs, 2026-11-18, unchanged WS0 build): CLS 0.0964 each run, one shift on `ul.lp-assurances`, cause
"Web font loaded". After (same config, 3 runs, final WS4 build): **CLS 0** each run, LCP 1058–1063 ms (it was
905–909 ms before the latin-ext fix below: the Inter and Fraunces latin-ext files, which carry the ₹ sign, are now
downloaded instead of ₹ being drawn by a local fallback font).

Fix: `apps/web/app/fonts.ts` loads Fraunces, Plus Jakarta Sans and Inter with `next/font/local` from the woff2 files
`@fontsource-variable/*` already installs (no network). Each is one CSS family with two faces: latin (preloaded, with
next/font's metric-matched local fallback, `adjustFontFallback` Times New Roman / Arial) and latin-ext (same family
name, loaded on demand, no fallback). The token font stacks (`packages/design-tokens/tokens.json`) start with
`var(--font-face-display|headline|sans, '<Fontsource family>')`; the Fontsource imports remain for the other subsets
and JetBrains Mono, and the Devanagari fallbacks are unchanged.

Why latin-ext is in the same family: next/font's generated `<family> Fallback` face (`src: local(Arial)` /
`local(Times New Roman)`) has no `unicode-range`, so any glyph not in the first family (₹, ā, š) was drawn by that
size-adjusted fallback before the Fontsource family later in the stack could supply it. Measured in the browser
("₹ ā š" ×10 at 32 px): before, the role stack widths (sans 562.3, headline 551.3, display 546.0 px) differed from the
explicit Fontsource families (539.9, 574.7, 505.2 px); after, they are identical.

Other CLS measurements (WS4, headless Chrome driven over CDP with trusted input, viewport 375/768/1024/1280 px):
- `/` and `/clinical-review` load: CLS 0, no layout-shift entries.
- Switching to Hindi or Marathi: CLS 0 (the only shifts are the switch's own reflow, flagged `hadRecentInput`).
- Demo mode (demo-status response faked as `demo_mode: true`): first measured with the DemoBanner in flow above the
  page content, it shifted the page when the response arrived: CLS 0.17 (375), 0.11 (768), 0.08 (1024), 0.07 (1280)
  on `/`, similar on `/clinical-review`. Fix (shell chrome, `shell/shell.css`): the banner is a fixed strip at the
  bottom of the viewport (same content and "What is simulated?" panel, max 70vh, scrolls), and the footer gets extra
  bottom padding only while a banner exists (`body:has(.demo-banner)`), so non-demo deployments reserve nothing.
  After: **CLS 0 with no layout-shift entries** on `/` and `/clinical-review` at 375, 768, 1024 and 1280 px; the
  header demo pill is also out of flow (no shift, no overlap).

Not verified: the GitHub `ubuntu-latest` runner. There `local(Arial)` / `local(Times New Roman)` may not resolve
(Liberation fonts may or may not be aliased), so the adjusted fallback may not apply; the preload still makes a
pre-paint swap likely. Read the first CI value; do not loosen the 0.1 limit.

## Mobile bundle: 2,300,000 B

**Ruling 2026-12-25 (what is measured changed; limit lowered from 2,750,000 B, maintainer's decision).** The check used to export without a
source map. Hermes then keeps debug data inside the bundle, which a release build leaves out: React Native's Gradle plugin compiles with
`-O -output-source-map` (`ReactExtension.kt`, `hermesFlags`). The check now exports with `--source-maps` and refuses an export without one.
Nothing in the app changed, only what is counted.

| Same source, 2026-12-25 | Size |
|---|---|
| Old check (`expo export`) | 2,746,851 B |
| New check (`expo export --source-maps`) | 2,260,384 B |
| `expo export:embed`, then `hermesc` with the Gradle plugin's flags | 2,260,384 B |
| The same without `-output-source-map` | 2,746,806 B |

The last two rows have the same number of functions (9,696) and strings (13,787), so no code or text is missing from the smaller file. No APK was built
(there is no Android SDK on the build machine), so this rests on the plugin's defaults. The new limit of 2,300,000 B leaves 39,616 B, about 1.8%. Under
the old measure 3,149 B were left. **The sizes below use the old measure; do not compare them with the new limit.**

**Trim 2027-01-01 (budget unchanged, ADR-084).** Reusing the facts of a case took the bundle to 2,303,908 B, 3,908 B over. `leave-out-parts.js` now also drops the receiving half of `expo-sharing`
and, from React Navigation, the drawer menu, navigation described as one fixed object, and `useScrollToTop`. Nothing in the bundle asked for them (checked against every file in the source map),
and the build stops if code does later. The bundle is 2,290,636 B, so **9,364 B are left** (5,344 B after S8 on the same day).

**Trim 2026-12-31 (budget unchanged, ADR-083).** The coverage warnings took the bundle to 2,306,116 B, 6,116 B over. `leave-out-parts.js` now also drops `legacyWarnings` of
`expo-file-system`: 16 functions that only throw, which no code here calls (`expo-file-system/legacy` stays). With some shared code and shorter wording the bundle is 2,298,944 B,
so **1,056 B are left**. The next phone screen needs a trim first.

**Trim 2026-12-28 (budget unchanged, ADR-070).** 10,512 B were left, too little for the next phone screens. The bundle went from 2,289,488 B to
**2,073,460 B**: 216,028 B smaller, 226,540 B under the budget. Offline `expo export` in Docker, as in CI. `expo export:embed` followed by `hermesc` with the
Gradle plugin's flags gave the same size as the export (both 2,073,352 B, before a last speed-up of the unpacking that added 108 B).

| Step, 2026-12-28 | Size | Saved |
|---|---|---|
| Before | 2,289,488 B | |
| Hindi and Marathi wording compressed | 2,210,696 B | 78,792 B |
| Unused parts of React Native left out as well | 2,073,352 B | 137,344 B |
| Unpacking made faster (as committed) | 2,073,460 B | -108 B |

1. **Wording.** `apps/mobile/scripts/pack-translations.js` (a Babel step, `babel.config.js`) compresses the Hindi and Marathi of `src/translations/ui.ts`,
   `src/translations/strings.ts` and `src/shared/i18n/common.ts`. `src/translations/packed.ts` unpacks it the first time a text is shown in Hindi or
   Marathi; an English reader never unpacks it. It replaces the one-byte packing of 2026-12-27. The sources are unchanged and readable. New wording costs
   about 0.4 bytes a character, plus its English sentence.
2. **Unused parts.** `apps/mobile/scripts/leave-out-parts.js` (a Babel step too) removes 36 getters of `react-native`, 4 of `@react-native/virtualized-lists`
   and 2 of `Animated` that nothing in the bundle asks for, such as `FlatList`, `SectionList` and `KeyboardAvoidingView`. The list is in that file. Code that
   asks for one stops the build with the name; delete it from the list to use it. `FlatList` needs two names
   deleted (`FlatList` of `react-native`, `VirtualizedList` of `@react-native/virtualized-lists`) and brings back 50,724 B.

After a change to either script, start Metro once with `--clear`: it keeps files it has already built.
**Checked:** `tests/packedText.test.ts` builds the real files and compares every text with the source; `tests/leave_out_parts.test.ts` checks the list. The release
bundle was also built with and without the two steps and run in Node against a stand-in for the native side, in all three languages: five modules, scan and home
screens, 38 buttons pressed, the same texts each time. No server answered there, so screens that need results from one were not reached. **Not checked:** a real phone, and Hermes itself. Unpacking took about 21 ms in Node without its compiler on a desktop, once, at the
first Hindi or Marathi text. A cheap phone will take longer; how much is not known.

Where the rest goes (bytecode only): React Native 454 KB, of which its renderer is 129 KB; the app's own code 316 KB; Expo 99 KB, of which web streams 68 KB (the live
progress view needs them); React Navigation about 164 KB. Not taken: Expo's tree shaking (106,504 B less on the old source), because Expo marks it unstable and it cannot be tried on a phone here.

**Trim 2026-12-27 (budget unchanged).** The one-question panel (ADR-060) took the bundle to 2,313,420 B in CI, 13,420 B over; `main` was at 2,297,424 B.
Hermes stores a string in two bytes a character as soon as one character is outside ASCII, so the Hindi and Marathi wording cost twice what it needs to.
A build step (`apps/mobile/scripts/pack-translations.js`, switched on in `babel.config.js`) now writes the translations of `src/translations/ui.ts` in one byte
a character, and `tr()` undoes it when a text is looked up: 2,257,884 B, 42,116 B under the budget (offline `expo export` in Docker, which gave the same size as
CI before the change). The source file is unchanged and readable. After a change to the script or to `packTable.json`, start Metro once with `--clear`:
it keeps files it has already built. Not tried on a phone. **Replaced on 2026-12-28 (above); `packTable.json` is gone.**

With both parts of plan item I8 (ADR-061, ADR-062) the bundle is 2,289,488 B, 10,512 B under the budget (2026-12-27, same method).

**Trim 2026-12-22 (budget unchanged).** The CGHS row picker took the bundle to 2,760,245 B in CI, 10,245 B over; `main` was at 2,749,057 B.
The app loaded all of `expo-notifications`, including push-token code it never uses. `services/notificationScheduler.ts` now loads only the parts
for local reminders: 2,676,222 B (offline `expo export` in Docker, which matched CI to within 2 bytes before the change), 73,778 B under the budget.
Those paths are inside the package, so check `tests/notification_parts.test.ts` after every upgrade. A reminder has not been tried on a phone since.

**Ruling 2026-12-16 (raised from 2,700,000 B, maintainer's decision).** `main` measured 2,694,546 B, only 5,454 B
under the old budget. The part-payment deductions panel (roadmap 4.4, already on the web) adds 21,433 B, mostly
its English, Hindi and Marathi text, for 2,715,979 B (offline `expo export` in Docker). It brings no new
dependency. Trimming was the alternative; the maintainer chose to keep the panel matching the web. 2,750,000 B
leaves about 34 KB, so the next screen of this size will need a trim or another ruling.

**Ruling 2026-12-14 (raised from 2,600,000 B).** CI measured 2,661,401 B on the `week/2026-12-14` branch, 61,401 B over. The growth is the rejected-claim work: `expo-notifications`, the letter-reader and action-tracker screens, and about 140 added Hindi/Marathi strings. It was not split by cause, and no attempt was made to trim it. 2,700,000 B leaves 38,599 B of margin (about 1.4%). This is a judgement to accept the cost of the features, not a measured need; revisit it if the bundle keeps growing. The history below is unchanged.

History: WS0 set 2,900,000 B (baseline 2,319,176 B plus about 25% headroom, meant for WS5 importing Reanimated).
Ruling 2026-11-18 (Wave 1 controller): budget **2,600,000 B** = the WS5-shell size 2,394,806 B plus about 8%, rounded.

**WS5-shell measurements (2026-11-18, `npx expo export --platform android`, Hermes `.hbc`, plain export):**

| State | Bytes | Modules | vs budget |
|---|---|---|---|
| Before WS5 (a3fffaa) | 2,361,153 | 909 | PASS |
| Shell using Reanimated-based `src/motion` (not shipped) | 3,146,268 (+785,115; 172 Reanimated modules) | 1,100 | FAIL vs the old 2,900,000 |
| Shell using RN `Animated`-based `src/motion` | 2,394,806 (+33,653) | 929 | PASS |
| After the review fixes and removing Reanimated + Gesture Handler from `package.json` (final) | 2,397,558 | 929 | PASS vs 2,600,000 (202,442 B margin) |

**Wave 3 M2 mobile foundation (2026-11-24, same method, Windows, Node 24.19.0):**

| State | Bytes | vs budget |
|---|---|---|
| Before M2 (`wave3/integration` 7f07477) | 2,399,502 | PASS (200,498 B margin) |
| Probe: + `react-native-svg` 15.8.0 only (imported from `App.tsx`) | 2,627,202 (+227,700) | **FAIL** by 27,202 |
| Probe: + `react-native-svg` + `lucide-react-native` 1.71.0, 38 icons (per-icon CommonJS imports) | 2,662,807 (+263,305) | **FAIL** by 62,807 |
| Final M2 (AA fixes, glyph icon map; only what production code imports) | **2,416,556** (+17,054) | PASS (183,444 B margin) |
| Probe: final + every `components/ui` primitive imported in production | 2,452,640 (+53,138 vs before) | PASS (147,360 B margin) |

Decision taken by the M2 mobile stream under the plan's rule ("adopt only if it stays within budget with headroom"):
**no SVG icon library on mobile**. The icon map uses text glyphs (`apps/mobile/src/icons/glyphs.ts`), and
`tests/primitives.test.ts` fails if `react-native-svg` or `lucide-react-native` is added to `package.json` without a
new ruling here. Adopting SVG icons later means raising the budget by at least about 270 KB (or removing a similar
amount elsewhere), and also accepting native APK/AAB growth. The dev primitives gallery is not in the release bundle
(it is loaded behind `__DEV__`, and its strings are absent from the `.hbc`). The probes were temporary edits to
`App.tsx`, reverted before committing.

Rulings (2026-11-18):
- The mobile motion system uses React Native's built-in `Animated` with the native driver (opacity/transform only).
- `react-native-reanimated` and `react-native-gesture-handler` are **not dependencies** of `apps/mobile` any more
  (they were unused; `apps/mobile/tests/shell.test.ts` fails if either is re-added to `package.json` or imported in any
  form). Re-adding either needs a concrete screen that requires it, a fresh measurement and a documented budget ruling
  here. For scale: Reanimated measured +785,115 B and Gesture Handler about +934 KB (WS0) of JS, so adopting both
  costs roughly +1.7 MB and would put the budget around 4.2 MB. Their native libraries also grow the APK/AAB, which this
  JS budget does not capture.
- The web preview packages (`react-native-web`, `react-dom`, `@expo/metro-runtime`) are not in the Android bundle
  (checked in the export's source map).
- Measure with a plain export (no `--source-maps`): that flag moves debug info out of the `.hbc` and makes it smaller
  (the same bundle measured 1,432,824 B with it), so it is not comparable with the budget.

## Running the checks locally

Build-dependent checks live in `scripts/build-checks/`, deliberately outside `scripts/checks/` so
`npm run check:generated` (which needs no build) never runs them.

Telemetry stays off for these commands (project network rule: only Groq, the local Postgres and the PyPI/npm registries may
be contacted), which is why CI sets `NEXT_TELEMETRY_DISABLED` and `EXPO_NO_TELEMETRY` at workflow level.

```bash
export NEXT_TELEMETRY_DISABLED=1 EXPO_NO_TELEMETRY=1   # PowerShell: $env:NEXT_TELEMETRY_DISABLED='1'; $env:EXPO_NO_TELEMETRY='1'
npm ci                                   # repo root, once

# Web bundle budget (needs a fresh build; throws if .next is missing)
cd apps/web && npm run build && cd ../..
npm run check:web-budget

# Lighthouse CI (needs the build above; lhci starts and stops `next start` itself; needs Chrome)
npx lhci autorun --config=apps/web/lighthouserc.json     # output in .lighthouseci/ (gitignored)

# Mobile bundle budget
cd apps/mobile && npx expo export --platform android --source-maps --output-dir /tmp/mobile-export && cd ../..
npm run check:mobile-budget -- /tmp/mobile-export

# Pure budget logic + everything else under root tooling
npm test
```
