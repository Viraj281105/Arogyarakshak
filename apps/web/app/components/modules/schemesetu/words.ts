import { msg } from "../../../i18n/format";
import type { HouseholdCheckResult, QuestionKey, SchemeAnswer } from "./household";

// The server answers with keys (packages/schemesetu, ADR-068); these are the words for them. The types make a missing one a
// compile error. A sentence that states a rule says only what the source cited beside it says.

export const QUESTIONS: Record<QuestionKey, { ask: string; hint: string; short: string }> = {
  location_state: {
    ask: msg("Which state does your family live in?"),
    hint: msg("One of the two schemes, MJPJAY, is only for Maharashtra."),
    short: msg("Family lives in"),
  },
  has_maharashtra_ration_card: {
    ask: msg("Does your family have a ration card issued by Maharashtra?"),
    hint: msg("Look for the name of the state on the card. We do not ask for its number."),
    short: msg("Ration card from Maharashtra"),
  },
  has_member_aged_70_or_above: {
    ask: msg("Is anyone in your family aged 70 or above?"),
    hint: msg("Count everyone who has already turned 70."),
    short: msg("Someone aged 70 or above"),
  },
  is_asha_or_anganwadi_family: {
    ask: msg("Is anyone in your family an ASHA, Anganwadi worker or helper?"),
    hint: msg("An Anganwadi helper counts too."),
    short: msg("ASHA, Anganwadi worker or helper in the family"),
  },
  on_pmjay_list: {
    ask: msg("Is your family on the official PM-JAY list?"),
    hint: msg("Answer Yes or No only if the official site or a hospital help desk told you. If nobody has checked, choose “I don't know”."),
    short: msg("On the official PM-JAY list"),
  },
};

export const SCHEME: Record<SchemeAnswer["key"], string> = {
  PMJAY_FAMILY: msg("PM-JAY for your whole family"),
  PMJAY_AGED_70: msg("PM-JAY for the member aged 70 or above"),
  MJPJAY_FAMILY: msg("MJPJAY, the Maharashtra scheme, for your family"),
};

export const OUTCOME: Record<SchemeAnswer["outcome"], { label: string; tone: string; badge: string }> = {
  QUALIFIES: { label: msg("You qualify, on your answers"), tone: "is-eligible", badge: "badge-success" },
  DOES_NOT_QUALIFY: { label: msg("You do not qualify, on your answers"), tone: "is-ineligible", badge: "badge-danger" },
  ONE_STEP: { label: msg("One step can decide it"), tone: "is-ambiguous", badge: "badge-warning" },
};

export const BECAUSE: Record<SchemeAnswer["because"], string> = {
  ON_OFFICIAL_LIST: msg("You were told your family is on the official PM-JAY list. Families on the list are covered."),
  HEALTH_WORKER_FAMILY: msg("Someone in your family is an ASHA, Anganwadi worker or helper. Their families are covered."),
  NO_ROUTE_FOR_FAMILY: msg("You were told your family is not on the official list, and nobody in it is an ASHA, Anganwadi worker or helper. The official sources we read name no other way for a whole family."),
  LIST_NOT_CHECKED: msg("Only the official PM-JAY list can show whether your family is covered, and we cannot look at it."),
  HEALTH_WORKER_NOT_KNOWN: msg("Your family is not on the official list, but the family of an ASHA, Anganwadi worker or helper is also covered."),
  MEMBER_AGED_70: msg("Everyone aged 70 or above is covered, whatever their income. This is for that member, not for the whole family."),
  NO_MEMBER_AGED_70: msg("Nobody in your family is aged 70 or above."),
  AGE_NOT_KNOWN: msg("Everyone aged 70 or above is covered, whatever their income. We do not know yet whether someone in your family is."),
  MAHARASHTRA_FAMILY: msg("Your family lives in Maharashtra and has a ration card from there. Both official pages we read name such families as covered."),
  LIVES_ELSEWHERE: msg("This scheme is for families in Maharashtra. Your family lives in another state and has no ration card from Maharashtra."),
  STATE_NOT_KNOWN: msg("This scheme is for families in Maharashtra. We do not know yet where your family lives."),
  RATION_CARD_NOT_KNOWN: msg("Your family lives in Maharashtra. One official page says all families are covered, another says ration card holders. So the ration card can decide it."),
  CARD_STATE_NOT_KNOWN: msg("This scheme is for families in Maharashtra. Your family lives in another state, but a ration card from Maharashtra could still matter."),
  NO_RATION_CARD: msg("Your family lives in Maharashtra but has no ration card from there. One official page says all families are covered, another says ration card holders."),
  CARD_BUT_LIVES_ELSEWHERE: msg("Your family has a ration card from Maharashtra but lives in another state. The official pages we read do not say whether that is covered."),
};

export const STEP: Record<NonNullable<SchemeAnswer["step"]>, string> = {
  CHECK_OFFICIAL_LIST: msg("Check the official list on the site below, or ask the help desk at a government hospital: “Is our family on the PM-JAY list?”"),
  ASK_ABOUT_HEALTH_WORKER: msg("Ask in your family whether anyone is an ASHA, Anganwadi worker or helper."),
  FIND_OUT_AGE: msg("Find out the date of birth of the oldest person in your family."),
  SAY_STATE: msg("Say which state your family lives in."),
  LOOK_FOR_RATION_CARD: msg("Find out whether your family has a ration card issued by Maharashtra."),
  LOOK_AT_CARD_STATE: msg("Look at your ration card: which state issued it?"),
  ASK_WITHOUT_RATION_CARD: msg("Ask the Arogyamitra at an MJPJAY hospital which other proof they accept."),
  ASK_LIVING_ELSEWHERE: msg("Ask the Arogyamitra at an MJPJAY hospital whether your ration card is enough while you live in another state."),
};

export const TOLD_NOT_LISTED = msg("Your answers do not fit together: the official rule covers your family, but you were told it is not on the list. Ask the help desk to explain this in writing.");

export const CARRY: Record<HouseholdCheckResult["carry"][number]["key"], { what: string; why: string }> = {
  RATION_CARD: {
    what: msg("Your ration card from Maharashtra"),
    why: msg("You said you have one. An official page names ration card holders as the people MJPJAY covers."),
  },
  PMJAY_CARD_AGED_70: {
    what: msg("The PM-JAY card of the member aged 70 or above, if it was already made"),
    why: msg("People aged 70 or above get a card of their own. If there is none yet, ask the desk how to get it."),
  },
  LIST_RESULT: {
    what: msg("What you have that shows your family is on the PM-JAY list"),
    why: msg("Being on the list is what makes your whole family covered."),
  },
};

export const ASK: Record<HouseholdCheckResult["ask_at_desk"][number], string> = {
  ARE_WE_LISTED: msg("Is our family on the PM-JAY list?"),
  CHECK_LIST_AGAIN: msg("We were told we are not on the PM-JAY list. Can you check again, for each member of the family?"),
  WHY_NOT_LISTED: msg("Someone in our family is an ASHA, Anganwadi worker or helper. Why are we not on the list, and how is that put right?"),
  HEALTH_WORKER_PROOF: msg("Which paper shows that a family member is an ASHA, Anganwadi worker or helper?"),
  CARD_AGED_70: msg("How does the member aged 70 or above get their own PM-JAY card, and what do you need for it?"),
  WITHOUT_RATION_CARD: msg("We live in Maharashtra but have no ration card from there. Which other proof do you accept?"),
  CARD_FROM_MAHARASHTRA: msg("Our ration card is from Maharashtra, but we live in another state. Does MJPJAY cover us?"),
  OTHER_PAPERS: msg("Which other papers do you need from us, and are copies enough?"),
  TREATMENT_COVERED: msg("Is this treatment covered at this hospital, and is there anything we would have to pay?"),
};

export const IN_WRITING: Record<HouseholdCheckResult["if_refused"]["ask_in_writing"][number], string> = {
  REASON: msg("The reason for the refusal"),
  RULE_OR_LIST_USED: msg("The rule or the list it is based on"),
  WHAT_IS_MISSING: msg("Whether a paper is missing, and which one"),
  WHERE_TO_COMPLAIN: msg("The office where you can complain, and by when"),
  DATE: msg("The date, and the name of the hospital or office"),
};

export const PLACE: Record<HouseholdCheckResult["if_refused"]["where_to_go"][number]["key"], string> = {
  OFFICIAL_LIST: msg("Check the official PM-JAY list yourself."),
  PMJAY_HELP_DESK: msg("Ask the PM-JAY help desk at another government hospital. Every government hospital that admits patients is part of PM-JAY."),
  AROGYAMITRA: msg("For MJPJAY, ask the Arogyamitra at another hospital of the scheme."),
};
