/**
 * What the reference data shipped in this build actually contains, for the landing page.
 *
 * The web app cannot import the Python packages' data files, so the figures are copied here
 * and `tests/reference_snapshot.test.ts` fails as soon as they drift from
 * packages/billnyay/billnyay/data/*.json or packages/dawacheck/dawacheck/reference_data.py.
 * Nothing on the landing page may state a reference count that is not in this file.
 */

export interface CghsRate {
  key: string;
  name: string;
  rate: number;
  unit: "per_day" | "per_visit" | "per_session" | "per_shift" | "per_bottle" | "per_service";
  bundled: boolean;
}

export const CGHS_VERSION = "CGHS-2025-10-13-NABH-TIER1";

/** Rows of cghs_rates.json per category, largest first. */
export const CGHS_CATEGORY_COUNTS: ReadonlyArray<{ category: string; rows: number }> = [
  { category: "Radiology", rows: 12 },
  { category: "Cardiology", rows: 5 },
  { category: "Consultation", rows: 4 },
  { category: "Diagnostics", rows: 4 },
  { category: "Nephrology", rows: 4 },
  { category: "Room Tariff", rows: 3 },
  { category: "Equipment", rows: 3 },
  { category: "Ophthalmology", rows: 3 },
  { category: "Room & Critical Care", rows: 2 },
  { category: "Consumables", rows: 2 },
  { category: "Pathology", rows: 2 },
  { category: "Surgical", rows: 2 },
  { category: "Nursing", rows: 1 },
  { category: "Orthopedics", rows: 1 },
];

/** Rows of the full Tier I list (cghs_full_tier1.json). */
export const CGHS_FULL_LIST_ROWS = 1998;

/** The hand-picked names, which are tried before the full list. */
export const CGHS_TOTAL_ROWS = CGHS_CATEGORY_COUNTS.reduce((sum, c) => sum + c.rows, 0);

/** The CGHS rows the illustrative bill on the landing page is checked against. */
export const CGHS_EXAMPLE_RATES: Record<"ward" | "bloodTest" | "xray" | "nursing", CghsRate> = {
  ward: { key: "general ward", name: "General ward, per day", rate: 1500, unit: "per_day", bundled: false },
  bloodTest: { key: "complete blood count", name: "Complete haemogram (CBC)", rate: 300, unit: "per_service", bundled: false },
  xray: { key: "chest x ray", name: "X-ray chest, one film", rate: 230, unit: "per_service", bundled: false },
  nursing: { key: "nursing charges", name: "Nursing care", rate: 0, unit: "per_day", bundled: true },
};

/** law_library.json: provisions the appeal drafts may cite, by verification status. */
export const LAW_LIBRARY = { total: 5, verified: 1 } as const;

/** dawacheck/data/nppa_ceilings.json: one ceiling for each strength and form, and how many of them a bill can be compared with. */
export const NPPA_CEILINGS = 913;
export const NPPA_COMPARABLE_CEILINGS = 759;

/** SchemeSetu evaluates these two schemes' published rules. */
export const SCHEMES = ["PM-JAY", "MJPJAY"] as const;
