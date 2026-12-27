import { msg } from "../i18n/format";
import { LIMIT_KINDS, rejectionQuestionOf, WAITING_KINDS, type AnswerProblem, type FactKey, type OpenQuestion, type QuestionKey, type RejectionQuestion, type RejectionType } from "../shared/api-client";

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
  SUB_LIMIT_OR_COPAY: tr("Sub-limit or co-payment in the policy"),
  REASONABLE_CHARGES: tr("Charges said to be too high (reasonable and customary)"),
  CASHLESS_REFUSED: tr("Cashless treatment refused"),
  OTHER: tr("Another reason (not listed)"),
});

/** The questions only some types need (ADR-045, ADR-046), and what helps to answer them. */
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
  limitKind: {
    ask: msg("Which limit does the letter use?"),
    hint: msg("A sub-limit is the most the policy pays for one treatment. A co-payment is the share you always pay. For a room limit, choose room rent as the type instead."),
  },
  limitValue: {
    ask: msg("What is this limit in your policy?"),
    hint: msg("In rupees for a sub-limit, as the total for this claim. In percent for a co-payment. The Customer Information Sheet lists both."),
  },
  limitOnly: {
    ask: msg("Is this the only reason the letter gives for the deduction?"),
    hint: msg("Look at the settlement sheet too. The appeal will tell the insurer this."),
  },
  repaymentSent: {
    ask: msg("Have you sent a claim to get the hospital bill paid back?"),
    hint: msg("A refused cashless request is not yet a refused claim. For the amounts on this form, use what the hospital asked for and what was not approved."),
  },
};

export const LIMIT_PROBLEM = msg("Enter a number above 0. A co-payment cannot be more than 100 percent.");
export const LIMIT_EXAMPLE = msg("For example 40000 or 10");

/** The names of the answers that are neither yes, no nor a number. */
const KIND: Record<string, string> = {
  INITIAL: msg("The first 30 days of the policy"),
  SPECIFIC_DISEASE: msg("A listed disease or operation"),
  PRE_EXISTING: msg("A disease the patient already had"),
  SUB_LIMIT: msg("A sub-limit (rupees)"),
  CO_PAYMENT: msg("A co-payment (percent)"),
};

export const rejectionOptions = (question: RejectionQuestion, tr: Tr): [string, string][] => [
  ["unknown", tr("Not sure")],
  ...(question === "waitingKind" || question === "limitKind" ? (question === "limitKind" ? LIMIT_KINDS : WAITING_KINDS).map((kind): [string, string] => [kind, tr(KIND[kind])]) : ([["yes", tr("Yes")], ["no", tr("No")]] as [string, string][])),
];

/** A saved answer in words. */
export const rejectionAnswerText = (value: string, tr: Tr): string => (KIND[value] ? tr(KIND[value]) : value === "YES" ? tr("Yes") : value === "NO" ? tr("No") : value);

/** The questions every type of rejection can need (ADR-060). Neutral on purpose: no hint says which answer helps. */
const OPEN_QUESTION: Record<string, { ask: string; hint: string }> = {
  denial_category: {
    ask: msg("Which type of rejection fits the letter best?"),
    hint: msg("The insurer's reason, as you confirmed it, reads like another type than the one you chose. Each type has its own rules."),
  },
  insurer_letter_date: {
    ask: msg("What is the date on the insurer's letter?"),
    hint: msg("Some rules apply only to letters from a certain date on."),
  },
  policy_age_years: {
    ask: msg("For how many years has the policy run without a break?"),
    hint: msg("Count the years carried over from an earlier policy or insurer. For six months, write 0.5. For a waiting period, count up to the day of admission."),
  },
  fraud_alleged: {
    ask: msg("Does the insurer's letter allege fraud?"),
    hint: msg("Read the whole letter before you choose No. The appeal may tell the insurer this."),
  },
  policy_clause_cited: {
    ask: msg("Does the letter point to specific policy terms?"),
    hint: msg("For example a clause number, an exclusion code or words quoted from the policy. Read the whole letter before you choose No. The appeal may tell the insurer this."),
  },
};

export const questionWords = (key: QuestionKey): { ask: string; hint: string } => {
  const question = rejectionQuestionOf(key as FactKey);
  return question ? REJECTION_QUESTION[question] : OPEN_QUESTION[key];
};

export const ANSWER_PROBLEM: Record<AnswerProblem, string> = {
  DATE: msg("Enter a real date that is not in the future."),
  YEARS: msg("Enter a number above 0 and up to 100, for example 2 or 0.5."),
  LIMIT: LIMIT_PROBLEM,
};

/** The answers to choose from, without "not sure": that is a button of its own. */
export const answerChoices = (question: OpenQuestion, typeNames: Record<string, string>, tr: Tr): [string, string][] => {
  if (question.key === "denial_category") return (question.types ?? []).map((type) => [type, typeNames[type] ?? type]);
  return rejectionOptions(rejectionQuestionOf(question.key as FactKey) ?? "accident", tr).filter(([value]) => value !== "unknown");
};
