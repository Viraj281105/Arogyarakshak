// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";
import type { ClaimFactInput, FactKey } from "./claimFacts";

/**
 * Which CGHS rates apply: the hospital's city, its accreditation and the ward (ADR-044). The answers live in the shared
 * claim record. The names are the ones in the CGHS document; a Python test compares both lists with it.
 */

export type AuditHospital = components["schemas"]["AuditHospital"];

/** Tier I. Each includes the towns that have grown together with it. */
export const BIG_CITIES: readonly string[] = ["Ahmedabad", "Bengaluru", "Chennai", "Delhi", "Hyderabad", "Kolkata", "Mumbai", "Pune"];

export const SECOND_TIER_CITIES: readonly string[] = [
  "Agra", "Ajmer", "Aligarh", "Allahabad", "Amravati", "Amritsar", "Asansol", "Aurangabad", "Bareilly", "Belgaum", "Bhavnagar", "Bhiwandi",
  "Bhopal", "Bhubaneswar", "Bikaner", "Bokaro", "Chandigarh", "Coimbatore", "Cuttack", "Dehradun", "Dhanbad", "Durg-Bhilai", "Durgapur",
  "Erode", "Faridabad", "Firozabad", "Ghaziabad", "Gorakhpur", "Gulbarga", "Guntur", "Gurgaon", "Guwahati", "Gwalior", "Hubli-Dharwad",
  "Indore", "Jabalpur", "Jaipur", "Jalandhar", "Jammu", "Jamnagar", "Jamshedpur", "Jhansi", "Jodhpur", "Kannur", "Kanpur", "Kochi",
  "Kolhapur", "Kollam", "Kota", "Kozhikode", "Lucknow", "Ludhiana", "Madurai", "Malappuram", "Malegaon", "Mangalore", "Meerut",
  "Moradabad", "Mysore", "Nagpur", "Nanded-Waghala", "Nashik", "Nellore", "Noida", "Patna", "Puducherry", "Raipur", "Rajkot", "Ranchi",
  "Raurkela", "Saharanpur", "Salem", "Sangli", "Siliguri", "Solapur", "Srinagar", "Surat", "Thiruvananthapuram", "Thrissur",
  "Tiruchirappalli", "Tiruppur", "Ujjain", "Vadodara", "Varanasi", "Vasai-Virar", "Vijayawada", "Visakhapatnam", "Warangal",
];

export const OTHER_PLACE_TIER_II = "OTHER_NORTH_EAST_JK_LADAKH";
export const OTHER_PLACE = "OTHER";

/** The document uses older names. Both are shown, so a person finds the one they know. */
const ALSO_CALLED: Readonly<Record<string, string>> = {
  Allahabad: "Prayagraj", Aurangabad: "Chhatrapati Sambhajinagar", Belgaum: "Belagavi", Gulbarga: "Kalaburagi", Gurgaon: "Gurugram",
  "Hubli-Dharwad": "Hubballi-Dharwad", Mangalore: "Mangaluru", Mysore: "Mysuru", Raurkela: "Rourkela",
};
export const cityLabel = (city: string): string => (ALSO_CALLED[city] ? `${city} (${ALSO_CALLED[city]})` : city);

const plain = (text: string): string => text.toLowerCase().replace(/[^a-z]/g, "");

/** Cities whose current or older name contains what was typed. Nothing until something is typed. */
export function findCities(typed: string): string[] {
  const wanted = plain(typed);
  if (!wanted) return [];
  const all = [...BIG_CITIES, ...SECOND_TIER_CITIES].filter((city) => plain(cityLabel(city)).includes(wanted));
  return all.sort((a, b) => Number(plain(b).startsWith(wanted)) - Number(plain(a).startsWith(wanted)) || a.localeCompare(b));
}

export const ACCREDITATIONS = ["NABH", "NOT_ACCREDITED", "SUPER_SPECIALITY"] as const;
export const WARDS = ["GENERAL", "SEMI_PRIVATE", "PRIVATE", "NO_ADMISSION"] as const;

/** The three answers as a form holds them. Empty means "I don't know". */
export interface HospitalForm {
  city: string;
  accreditation: string;
  ward: string;
}

const HOSPITAL_FACTS: readonly [keyof HospitalForm, FactKey][] = [
  ["city", "hospital_city"],
  ["accreditation", "hospital_accreditation"],
  ["ward", "ward_type"],
];

export const hospitalForm = (h: AuditHospital | null | undefined): HospitalForm => ({
  city: h?.city ?? "",
  accreditation: h?.accreditation ?? "",
  ward: h?.ward ?? "",
});

export const nothingSaid = (h: AuditHospital | null | undefined): boolean => Object.values(hospitalForm(h)).every((v) => v === "");

/** What has to be saved and what has to be removed to turn the answers in use into the ones in the form. */
export function hospitalChanges(used: AuditHospital | null | undefined, form: HospitalForm): { save: ClaimFactInput[]; remove: FactKey[] } {
  const before = hospitalForm(used);
  const changed = HOSPITAL_FACTS.filter(([field]) => form[field] !== before[field]);
  return {
    save: changed.filter(([field]) => form[field]).map(([field, key]) => ({ key, value: form[field], source: "typed" as const })),
    remove: changed.filter(([field]) => !form[field]).map(([, key]) => key),
  };
}
