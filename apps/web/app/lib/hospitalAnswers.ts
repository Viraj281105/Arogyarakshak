import { msg } from "../i18n/format";
import { OTHER_PLACE, OTHER_PLACE_TIER_II, cityLabel } from "../shared/api-client";

/** The answers about the hospital in words (ADR-044). City names stay as the CGHS document writes them. */
const ANSWERS: Record<string, string> = {
  [OTHER_PLACE]: msg("Another city, town or village"),
  [OTHER_PLACE_TIER_II]: msg("Another place in the North-East, Jammu & Kashmir or Ladakh"),
  NABH: msg("NABH-accredited hospital"),
  NOT_ACCREDITED: msg("Hospital without NABH accreditation"),
  SUPER_SPECIALITY: msg("CGHS super-speciality hospital"),
  GENERAL: msg("General ward"),
  SEMI_PRIVATE: msg("Semi-private ward (2 or 3 patients)"),
  PRIVATE: msg("Private ward (single room)"),
  NO_ADMISSION: msg("No stay in a ward (day care or outpatient)"),
};

export const hospitalAnswerText = (value: string, tr: (text: string) => string): string =>
  ANSWERS[value] ? tr(ANSWERS[value]) : cityLabel(value);
