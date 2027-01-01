import type { PageWarning } from '../shared/api-client';
import type { BadgeVariant } from '../components/ui/tones';
import { msg } from '../translations/tr';
import type { HouseholdCheckResult, QuestionKey, SchemeAnswer } from './household';

// The server answers with keys (packages/schemesetu, ADR-068 and ADR-073); these are the words for them, the same as on the web. The
// types make a missing one a compile error. A phone can be older than the server, so read them with `wordFor`, never directly.

/** Shown for an answer that was added to the server after this version of the app. */
export const NEWER_THAN_APP = msg('The server sent something this version of the app cannot show. Update the app to read it.');

/** The words for a key, or null when this version of the app does not know the key. */
export const wordFor = <W>(words: Readonly<Record<string, W>>, key: string): W | null =>
  Object.prototype.hasOwnProperty.call(words, key) ? words[key] : null;

/** States and union territories. The server reads the English names. */
export const STATES = [
  msg('Andhra Pradesh'), msg('Arunachal Pradesh'), msg('Assam'), msg('Bihar'), msg('Chhattisgarh'), msg('Goa'), msg('Gujarat'), msg('Haryana'),
  msg('Himachal Pradesh'), msg('Jharkhand'), msg('Karnataka'), msg('Kerala'), msg('Madhya Pradesh'), msg('Maharashtra'), msg('Manipur'), msg('Meghalaya'),
  msg('Mizoram'), msg('Nagaland'), msg('Odisha'), msg('Punjab'), msg('Rajasthan'), msg('Sikkim'), msg('Tamil Nadu'), msg('Telangana'), msg('Tripura'),
  msg('Uttar Pradesh'), msg('Uttarakhand'), msg('West Bengal'), msg('Andaman and Nicobar Islands'), msg('Chandigarh'),
  msg('Dadra and Nagar Haveli and Daman and Diu'), msg('Delhi'), msg('Jammu and Kashmir'), msg('Ladakh'), msg('Lakshadweep'), msg('Puducherry'),
];

export const QUESTIONS: Record<QuestionKey, { ask: string; hint: string; short: string }> = {
  location_state: {
    ask: msg('Which state does your family live in?'),
    hint: msg('One of the two schemes, MJPJAY, is only for Maharashtra.'),
    short: msg('Family lives in'),
  },
  has_maharashtra_ration_card: {
    ask: msg('Does your family have a ration card issued by Maharashtra?'),
    hint: msg('Look for the name of the state on the card. We do not ask for its number.'),
    short: msg('Ration card from Maharashtra'),
  },
  has_antyodaya_ration_card: {
    ask: msg('Is it an Antyodaya ration card?'),
    hint: msg('Look for the word “Antyodaya”, “अंत्योदय” or “AAY” on the card. We do not ask for its number.'),
    short: msg('Antyodaya ration card'),
  },
  in_maharashtra_special_group: {
    ask: msg('Is someone in your family in one of these Maharashtra groups?'),
    hint: msg("Someone living in an ashram school, orphanage, women's home or old-age home that the government runs or recognises; a journalist recognised by the state information office; or a construction worker registered with the state welfare board."),
    short: msg('In a special group of the Maharashtra scheme'),
  },
  has_member_aged_70_or_above: {
    ask: msg('Is anyone in your family aged 70 or above?'),
    hint: msg('Count everyone who has already turned 70.'),
    short: msg('Someone aged 70 or above'),
  },
  is_asha_or_anganwadi_family: {
    ask: msg('Is anyone in your family an ASHA, Anganwadi worker or helper?'),
    hint: msg('An Anganwadi helper counts too.'),
    short: msg('ASHA, Anganwadi worker or helper in the family'),
  },
  on_pmjay_list: {
    ask: msg('Is your family on the official PM-JAY list?'),
    hint: msg("Answer Yes or No only if the official site or a hospital help desk told you. If nobody has checked, choose “I don't know”."),
    short: msg('On the official PM-JAY list'),
  },
};

export const SCHEME: Record<SchemeAnswer['key'], string> = {
  PMJAY_FAMILY: msg('PM-JAY for your whole family'),
  PMJAY_AGED_70: msg('PM-JAY for the member aged 70 or above'),
  MJPJAY_FAMILY: msg('MJPJAY, the Maharashtra scheme, for your family'),
};

export const OUTCOME: Record<SchemeAnswer['outcome'], { label: string; badge: BadgeVariant }> = {
  QUALIFIES: { label: msg('You qualify, on your answers'), badge: 'success' },
  DOES_NOT_QUALIFY: { label: msg('You do not qualify, on your answers'), badge: 'danger' },
  ONE_STEP: { label: msg('One step can decide it'), badge: 'warning' },
};

export const BECAUSE: Record<SchemeAnswer['because'], string> = {
  ON_OFFICIAL_LIST: msg('You were told your family is on the official PM-JAY list. Families on the list are covered.'),
  HEALTH_WORKER_FAMILY: msg('Someone in your family is an ASHA, Anganwadi worker or helper. Their families are covered.'),
  ANTYODAYA_FAMILY: msg("Your family lives in Maharashtra and has an Antyodaya ration card. The state's order of 28 July 2023 counts these families as PM-JAY families."),
  NO_ROUTE_FOR_FAMILY: msg('You were told your family is not on the official list, and none of the other ways for a whole family fits: an ASHA, Anganwadi worker or helper in the family or, in Maharashtra, an Antyodaya ration card.'),
  LIST_NOT_CHECKED: msg('Only the official PM-JAY list can show whether your family is covered, and we cannot look at it.'),
  HEALTH_WORKER_NOT_KNOWN: msg('Your family is not on the official list, but the family of an ASHA, Anganwadi worker or helper is also covered.'),
  ANTYODAYA_NOT_KNOWN: msg('Your family is not on the official list, but a family that lives in Maharashtra and has an Antyodaya ration card is also covered. We do not know yet whether yours has one.'),
  MEMBER_AGED_70: msg('Everyone aged 70 or above is covered, whatever their income. This is for that member, not for the whole family.'),
  NO_MEMBER_AGED_70: msg('Nobody in your family is aged 70 or above.'),
  AGE_NOT_KNOWN: msg('Everyone aged 70 or above is covered, whatever their income. We do not know yet whether someone in your family is.'),
  MAHARASHTRA_FAMILY: msg("Your family lives in Maharashtra and has a ration card from there. The state's order of 28 July 2023 covers every such family, whatever the colour of the card."),
  MAHARASHTRA_SPECIAL_GROUP: msg("Someone in your family is in a special group that the state's order names. For journalists and registered construction workers it names the family too; for the others, only that person."),
  SPECIAL_GROUP_NOT_KNOWN: msg('This scheme is for families in Maharashtra, and for a few special groups. We do not know yet whether someone in your family is in one.'),
  PMJAY_STATE_NOT_KNOWN: msg('Your answers would be enough, but one state does not take part in PM-JAY. We do not know yet where your family lives.'),
  STATE_NOT_TAKING_PART: msg('Your answers would be enough, but an official page of 2026 says that your state has not taken part in PM-JAY so far and that no card can be made there.'),
  LIVES_ELSEWHERE: msg("This scheme is for families in Maharashtra. Your family lives in another state, has no ration card from Maharashtra and is in none of the special groups. Someone hurt in a road accident in Maharashtra's border area is covered separately, up to ₹1 lakh."),
  STATE_NOT_KNOWN: msg('This scheme is for families in Maharashtra. We do not know yet where your family lives.'),
  RATION_CARD_NOT_KNOWN: msg("Your family lives in Maharashtra. With a ration card from there you are covered. Without one, the state's order asks for a domicile certificate or a certificate from the tahsildar."),
  CARD_STATE_NOT_KNOWN: msg('This scheme is for families in Maharashtra. Your family lives in another state, but a ration card from Maharashtra could still matter.'),
  NO_RATION_CARD: msg("Your family lives in Maharashtra but has no ration card from there. The state's order covers such families too, if they show a domicile certificate or a certificate from the tahsildar."),
  CARD_BUT_LIVES_ELSEWHERE: msg("Your family has a ration card from Maharashtra but lives in another state. The state's order does not say whether that is covered."),
};

export const STEP: Record<NonNullable<SchemeAnswer['step']>, string> = {
  CHECK_OFFICIAL_LIST: msg('Check the official list on the site below, or ask the help desk at a government hospital: “Is our family on the PM-JAY list?”'),
  ASK_ABOUT_HEALTH_WORKER: msg('Ask in your family whether anyone is an ASHA, Anganwadi worker or helper.'),
  LOOK_FOR_ANTYODAYA: msg('Look at your ration card: is it an Antyodaya (AAY) card from Maharashtra?'),
  FIND_OUT_AGE: msg('Find out the date of birth of the oldest person in your family.'),
  SAY_STATE: msg('Say which state your family lives in.'),
  LOOK_FOR_RATION_CARD: msg('Find out whether your family has a ration card issued by Maharashtra.'),
  LOOK_AT_CARD_STATE: msg('Look at your ration card: which state issued it?'),
  BRING_DOMICILE_CERTIFICATE: msg('Show the Arogyamitra at an MJPJAY hospital a domicile certificate or a certificate from the tahsildar, and a photo identity card.'),
  ASK_ABOUT_SPECIAL_GROUP: msg('Ask in your family whether anyone is in one of the special groups of the Maharashtra scheme.'),
  ASK_WHETHER_STATE_TAKES_PART: msg('Call 14555 and ask whether your state takes part in PM-JAY now.'),
  ASK_LIVING_ELSEWHERE: msg('Ask the Arogyamitra at an MJPJAY hospital whether your ration card is enough while you live in another state.'),
};

export const WARNING: Record<NonNullable<SchemeAnswer['warning']>, string> = {
  TOLD_NOT_LISTED: msg('Your answers do not fit together: the official rule covers your family, but you were told it is not on the list. Ask the help desk to explain this in writing.'),
  CHOOSE_ONE_SCHEME: msg('If this person has another government health scheme, such as CGHS, they must choose one of the two, and giving up the other is for good. Private insurance and ESIC do not stand in the way.'),
  PMJAY_CHECKED_FIRST: msg('Your family fits both schemes but can be in only one of them. It is checked for PM-JAY first.'),
};

/** What to say when an official page behind the answer may no longer say what we read (ADR-085). */
export const PAGE_WARNING: Record<PageWarning, string> = {
  CHANGED: msg('An official page behind this answer has changed since we read it. We saw this on {date}. What we say here may be out of date, so ask the desk.'),
  GONE: msg('An official page behind this answer was no longer there when we looked on {date}. What we say here may be out of date, so ask the desk.'),
  LONG_AGO: msg('Nobody here has looked at an official page behind this answer since {date}. It may have changed, so ask the desk.'),
};

export const CARRY: Record<HouseholdCheckResult['carry'][number]['key'], { what: string; why: string }> = {
  RATION_CARD: {
    what: msg('Your ration card from Maharashtra'),
    why: msg("The state's order asks for it. Any colour is accepted."),
  },
  DOMICILE_CERTIFICATE: {
    what: msg('A domicile certificate, or a certificate from the tahsildar'),
    why: msg("The state's order accepts either from a family without a ration card."),
  },
  INSTITUTION_CARD: {
    what: msg('The identity card from the institution or board of the special group'),
    why: msg("The state's order asks for it from the person in the special group."),
  },
  PHOTO_ID: {
    what: msg('A photo identity card of the patient'),
    why: msg("The state's order asks for one beside the other paper."),
  },
  GOVERNMENT_EMPLOYEE_DECLARATION: {
    what: msg('Only for government employees: a signed statement that you used no other government health scheme'),
    why: msg("The state's order asks government and semi-government employees for it."),
  },
  AADHAAR_AGED_70: {
    what: msg('The Aadhaar card of the member aged 70 or above'),
    why: msg('Their PM-JAY card is made with Aadhaar, by the age written there. No other paper is needed for it.'),
  },
  PMJAY_CARD_AGED_70: {
    what: msg('The PM-JAY card of the member aged 70 or above, if it was already made'),
    why: msg('People aged 70 or above get a card of their own. If there is none yet, ask the desk how to get it.'),
  },
  LIST_RESULT: {
    what: msg('What you have that shows your family is on the PM-JAY list'),
    why: msg('Being on the list is what makes your whole family covered.'),
  },
};

export const ASK: Record<HouseholdCheckResult['ask_at_desk'][number], string> = {
  ARE_WE_LISTED: msg('Is our family on the PM-JAY list?'),
  CHECK_LIST_AGAIN: msg('We were told we are not on the PM-JAY list. Can you check again, for each member of the family?'),
  WHY_NOT_LISTED: msg('Someone in our family is an ASHA, Anganwadi worker or helper. Why are we not on the list, and how is that put right?'),
  HEALTH_WORKER_PROOF: msg('Which paper shows that a family member is an ASHA, Anganwadi worker or helper?'),
  ANTYODAYA_PMJAY_CARD: msg('We live in Maharashtra and have an Antyodaya ration card. How do we get our PM-JAY card?'),
  CARD_AGED_70: msg('How does the member aged 70 or above get their own PM-JAY card, and what do you need for it?'),
  WITHOUT_RATION_CARD: msg('We live in Maharashtra but have no ration card from there. Do you accept our domicile certificate or a certificate from the tahsildar?'),
  CARD_FROM_MAHARASHTRA: msg('Our ration card is from Maharashtra, but we live in another state. Does MJPJAY cover us?'),
  OTHER_PAPERS: msg('Which other papers do you need from us, and are copies enough?'),
  TREATMENT_COVERED: msg('Is this treatment covered at this hospital, and is there anything we would have to pay?'),
};

export const IN_WRITING: Record<HouseholdCheckResult['if_refused']['ask_in_writing'][number], string> = {
  REASON: msg('The reason for the refusal'),
  RULE_OR_LIST_USED: msg('The rule or the list it is based on'),
  WHAT_IS_MISSING: msg('Whether a paper is missing, and which one'),
  WHERE_TO_COMPLAIN: msg('The office where you can complain, and by when'),
  DATE: msg('The date, and the name of the hospital or office'),
};

export const PLACE: Record<HouseholdCheckResult['if_refused']['where_to_go'][number]['key'], string> = {
  OFFICIAL_LIST: msg('Check the official PM-JAY list yourself.'),
  PMJAY_HELP_DESK: msg('Ask the PM-JAY help desk at another government hospital. Every government hospital that admits patients is part of PM-JAY.'),
  PMJAY_HELPLINE: msg('For PM-JAY, call 14555 and give the names of the hospital and the doctor and the reason they gave. If you cannot get through, call 1800-111-565.'),
  DISTRICT_COMMITTEE: msg('For MJPJAY, complain to the district complaint committee, headed by the District Collector.'),
  STATE_COMMITTEE: msg('There is also a state complaint committee, headed by the chief executive officer of the State Health Assurance Society.'),
  AROGYAMITRA: msg('For MJPJAY, ask the Arogyamitra at another hospital of the scheme.'),
};
