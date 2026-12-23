import { msg } from "../i18n/format";
import { WAITING_KINDS, type RejectionQuestion, type RejectionType } from "../shared/api-client";

type Tr = (text: string) => string;
interface TypeNames {
  denialCategoryPedNonDisclosure: string;
  denialCategoryRoomRentCapping: string;
  denialCategoryInvestigationOnly: string;
  denialCategoryDelayedIntimation: string;
}

/** Every type of rejection by name, in the order the forms offer them. */
export const rejectionTypeNames = (t: TypeNames, tr: Tr): Record<RejectionType | "OTHER", string> => ({
  PED_NON_DISCLOSURE: t.denialCategoryPedNonDisclosure,
  WAITING_PERIOD: tr("Waiting period not over yet"),
  ROOM_RENT_CAPPING: t.denialCategoryRoomRentCapping,
  NON_PAYABLE_ITEMS: tr("Items the insurer calls non-payable"),
  MISSING_DOCUMENTS: tr("Documents missing or not sent"),
  DELAYED_INTIMATION: t.denialCategoryDelayedIntimation,
  INVESTIGATION_ONLY: t.denialCategoryInvestigationOnly,
  NOT_MEDICALLY_NECESSARY: tr("Treatment said not to be medically necessary"),
  EXCLUSION_CLAUSE: tr("Policy exclusion"),
  OTHER: tr("Another reason (not listed)"),
});

/** The questions only some types need (ADR-045), and what helps to answer them. */
export const REJECTION_QUESTION: Record<RejectionQuestion, { ask: string; hint: string }> = {
  waitingKind: {
    ask: msg("Which waiting period does the letter mean?"),
    hint: msg("The letter may name it, or give a code: Excl03 is the first 30 days, Excl02 a listed disease or operation, Excl01 a disease the patient already had."),
  },
  accident: {
    ask: msg("Was the treatment needed because of an accident?"),
    hint: msg("Hospital papers usually say so. The appeal will tell the insurer this."),
  },
  declared: {
    ask: msg("Was this disease written on the form when the policy was bought?"),
    hint: msg("Look at the proposal form or the policy schedule. The appeal will tell the insurer this."),
  },
  hospitalPapers: {
    ask: msg("Does the hospital keep the papers the letter asks for?"),
    hint: msg("For example the discharge summary, indoor case papers, test reports or the itemised bill. Choose No for papers only you have, such as identity proof or bank details."),
  },
};

const WAITING_KIND: Record<string, string> = {
  INITIAL: msg("The first 30 days of the policy"),
  SPECIFIC_DISEASE: msg("A listed disease or operation"),
  PRE_EXISTING: msg("A disease the patient already had"),
};

export const rejectionOptions = (question: RejectionQuestion, tr: Tr): [string, string][] => [
  ["unknown", tr("Not sure")],
  ...(question === "waitingKind" ? WAITING_KINDS.map((kind): [string, string] => [kind, tr(WAITING_KIND[kind])]) : ([["yes", tr("Yes")], ["no", tr("No")]] as [string, string][])),
];

/** A saved answer in words. */
export const rejectionAnswerText = (value: string, tr: Tr): string => (WAITING_KIND[value] ? tr(WAITING_KIND[value]) : value === "YES" ? tr("Yes") : value === "NO" ? tr("No") : value);
