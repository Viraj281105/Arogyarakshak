import { factValue, type ClaimFact, type components } from "../shared/api-client";
import { msg, type Translate } from "../i18n/format";
import { apiFetch } from "./apiFetch";
import { FIELD_LABEL, type PaperRead } from "./casePaper";

/**
 * What the person's own policy may not pay for a planned stay (plan item P5, ADR-083). The schedule is read by the reader of ADR-077;
 * only the values the person ticked go to the check, each with the policy's words. Nothing is kept, here or on the server.
 */
export const COVERAGE_PATH = "/api/v1/daavisetu/coverage/check";
const FAILED = msg("We could not compare your policy. Check your connection and try again.");

export async function checkCoverage(body: CoverageBody): Promise<CoverageCheck> {
  let res: Response;
  try {
    res = await apiFetch(COVERAGE_PATH, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch {
    throw new Error(FAILED);
  }
  if (!res.ok) throw new Error(res.status === 401 ? msg("Please sign in again to check your policy.") : FAILED);
  return (await res.json()) as CoverageCheck;
}

export type CoverageCheck = components["schemas"]["CoverageCheck"];
export type Finding = components["schemas"]["Finding"];
export type PolicyWords = components["schemas"]["PolicyWords"];
export type CoverageBody = { policy: PolicyWords[]; plan: components["schemas"]["PlannedStay"] };
type Topic = Finding["topic"];

const USED: readonly string[] = [
  "period_start", "period_end", "first_inception_date", "continuous_cover_years", "sum_insured", "room_rent_limit", "co_payment",
  "waiting_initial", "waiting_specific", "waiting_pre_existing",
];

export interface PolicyRow {
  id: string;
  /** A sentence to translate, or the policy's own name for a treatment. */
  label: string;
  kind: "text" | "date" | "amount" | "treatment";
  words: PolicyWords;
}

/** What can be ticked: values with the words they came from. */
export function policyRows(read: PaperRead): PolicyRow[] {
  const rows: PolicyRow[] = [];
  for (const { name, kind, page, fact } of read.reading?.fields ?? []) {
    if (!USED.includes(name) || !fact.value || !fact.quote) continue;
    const type = kind === "date" || kind === "amount" ? kind : "text";
    rows.push({ id: name, label: FIELD_LABEL[name], kind: type, words: { field: name as PolicyWords["field"], value: fact.value, quote: fact.quote, page } });
  }
  (read.reading?.lines ?? []).forEach((line, i) => {
    if (line.kind !== "sub_limit" || !line.name || !line.limit) return;
    rows.push({ id: `limit-${i}`, label: line.name, kind: "treatment", words: { field: "sub_limit", value: line.limit, quote: line.text, page: line.page } });
  });
  return rows;
}

/** Fields for which the policy gives several values. None of them is used. */
export const severalValues = (read: PaperRead) => (read.reading?.fields ?? []).filter((f) => USED.includes(f.name) && (f.fact.candidates ?? []).length > 0);
/** Fields the reader did not find. */
export const notOnPaper = (read: PaperRead) => (read.reading?.fields ?? []).filter((f) => USED.includes(f.name) && f.fact.state === "not_found");

export interface TypedPlan {
  admission_date: string;
  estimated_cost: string;
  already_claimed: string;
  room_charge_per_day: string;
  days: string;
  insured_since: string;
  after_accident: string;
  on_the_list: string;
  had_before: string;
}
export type PlanKey = keyof TypedPlan;
export const NOTHING_PLANNED: TypedPlan = {
  admission_date: "", estimated_cost: "", already_claimed: "", room_charge_per_day: "", days: "", insured_since: "", after_accident: "", on_the_list: "", had_before: "",
};

/** What the person already said about this stay elsewhere (ADR-084). */
export function knownPlan(facts: readonly ClaimFact[]): Partial<TypedPlan> {
  const day = factValue(facts, "admission_date");
  const accident = factValue(facts, "treatment_after_accident");
  return { ...(day && { admission_date: day }), ...(accident && { after_accident: accident.toLowerCase() }) };
}
export const PLAN_FIELDS: readonly { key: PlanKey; type: "date" | "money" | "days"; label: string }[] = [
  { key: "admission_date", type: "date", label: msg("Day of admission") },
  { key: "estimated_cost", type: "money", label: msg("Estimated cost of the stay (₹)") },
  { key: "already_claimed", type: "money", label: msg("Already paid from this policy this year (₹, 0 if nothing)") },
  { key: "room_charge_per_day", type: "money", label: msg("Price of the room for one day (₹)") },
  { key: "days", type: "days", label: msg("Days in hospital") },
  { key: "insured_since", type: "date", label: msg("Insured without a gap since, with any insurer") },
];
export const PLAN_QUESTIONS: readonly { key: PlanKey; label: string }[] = [
  { key: "after_accident", label: msg("Is the stay because of an accident?") },
  { key: "on_the_list", label: msg("Is the treatment on your policy's list of diseases with a waiting period?") },
  { key: "had_before", label: msg("Did you have this illness, or treatment for it, before your first policy began?") },
];
export const PLAN_ANSWERS: readonly [string, string][] = [["yes", msg("Yes")], ["no", msg("No")], ["", msg("Not sure")]];

const isDay = (text: string) => {
  const day = new Date(`${text}T00:00:00Z`);
  return /^(19[5-9]|20\d)\d-\d\d-\d\d$/.test(text) && !Number.isNaN(day.getTime()) && day.toISOString().startsWith(text);
};

/** The plan as the server takes it, and the boxes that hold something it cannot use. An empty box means "not known". */
export function readPlan(typed: TypedPlan): { plan: CoverageBody["plan"]; wrong: PlanKey[] } {
  const plan: Record<string, string | number | boolean> = {};
  const wrong: PlanKey[] = [];
  for (const { key, type } of PLAN_FIELDS) {
    const text = typed[key].trim();
    if (!text) continue;
    const figure = text.replace(/[₹,\s]/g, "");
    const fits = type === "date" ? isDay(text) && (key === "insured_since" || text >= "2000") : /^\d{1,9}(\.\d{1,2})?$/.test(figure);
    if (!fits || (type === "days" && !(Number(figure) > 0 && Number(figure) <= 366)) || (key === "room_charge_per_day" && Number(figure) > 1e8)) wrong.push(key);
    else plan[key] = type === "date" ? text : Number(figure);
  }
  for (const { key } of PLAN_QUESTIONS) if (typed[key]) plan[key] = typed[key] === "yes";
  return { plan: plan as CoverageBody["plan"], wrong };
}

export const OUTCOME: Record<Finding["outcome"], string> = {
  warning: msg("Your policy may not pay all of this"),
  check: msg("Still to check"),
  fits: msg("Nothing stands out"),
};

export const TOPIC: Record<Topic, string> = {
  policy_period: msg("Policy period"),
  sum_insured: FIELD_LABEL.sum_insured,
  room: FIELD_LABEL.room_rent_limit,
  co_payment: FIELD_LABEL.co_payment,
  treatment_limit: msg("Limit for this treatment"),
  waiting_initial: FIELD_LABEL.waiting_initial,
  waiting_specific: FIELD_LABEL.waiting_specific,
  waiting_pre_existing: FIELD_LABEL.waiting_pre_existing,
};

const SAYS: Record<Finding["because"], string> = {
  OUTSIDE_PERIOD: msg("The admission is not within the policy period, which runs from {since} to {until}. This may be the policy of another year."),
  INSIDE_PERIOD: msg("The admission is within the policy period, which runs from {since} to {until}."),
  ADMISSION_DAY_NOT_KNOWN: msg("Add the day of admission to compare it."),
  ABOVE_SUM_INSURED: msg("The estimate of {charge} is {difference} more than what is left of the sum insured, {limit}. You may have to pay the rest, unless a bonus or another policy covers it."),
  WITHIN_SUM_INSURED: msg("The estimate of {charge} is within what is left of the sum insured, {limit}."),
  WITHIN_IF_NOTHING_CLAIMED: msg("The estimate of {charge} is within the sum insured of {limit}, if nothing was paid from this policy this year. In a family policy, everyone's claims count."),
  COST_NOT_KNOWN: msg("The limit is {limit}. Add the estimated cost to compare it."),
  ABOVE_ROOM_LIMIT: msg("The room costs {charge} a day and the limit is {limit}. You may have to pay {difference} a day yourself."),
  WITHIN_ROOM_LIMIT: msg("The room costs {charge} a day, within the limit of {limit}."),
  ROOM_CHARGE_NOT_KNOWN: msg("The limit for the room is {limit} a day. Ask the hospital what the room costs, and add it."),
  ROOM_TYPE: msg("The policy names a kind of room, not a sum. Ask the hospital's insurance desk which of its rooms fit. A dearer room can also lower what is paid for other charges."),
  NO_ROOM_LIMIT: msg("The policy says that there is no limit for the room."),
  YOU_PAY_A_SHARE: msg("You pay {percent}% of the approved amount yourself."),
  SHARE_SOMETIMES: msg("You may have to pay {percent}% yourself. The policy adds words that may say when. Read them."),
  NO_SHARE: msg("The policy says that you pay no fixed share."),
  ABOVE_TREATMENT_LIMIT: msg("The estimate of {charge} is {difference} more than the limit for this treatment, {limit}."),
  WITHIN_TREATMENT_LIMIT: msg("The estimate of {charge} is within the limit for this treatment, {limit}."),
  WAIT_RUNS: msg("A claim for a stay before that day can be refused."),
  WAIT_OVER: msg("This waiting period is over by the day of admission. If the sum insured was raised later, the added part can have its own waiting period."),
  NO_WAIT: msg("The policy says that there is no such waiting period."),
  WAIT_NOT_FOR_THIS: msg("By your answer, this waiting period is not about this treatment."),
  WAIT_IF_LISTED: msg("It matters if the treatment is on the policy's list of diseases. Look for that list in the policy wording."),
  WAIT_IF_HAD_BEFORE: msg("It matters if you had this illness before your first policy began."),
  WAIT_NOT_AFTER_ACCIDENT: msg("In the standard wording it does not count after an accident. Check that your policy says so."),
  WAIT_LONGER_THAN_RULES: msg("IRDAI's rules of 2024 allow at most 36 months. Ask the insurer in writing whether the longer time still counts."),
  COVER_START_NOT_KNOWN: msg("We do not know since when you are insured, so we cannot say whether this waiting period is over. An earlier policy without a gap counts too."),
  EARLIER_COVER_MAY_COUNT: msg("By your answer you were insured earlier without a gap. Ask the insurer in writing whether that time counts."),
  NEEDS_SUM_INSURED: msg("This limit is a share of the sum insured. Tick the sum insured to compare it, if it is on the paper."),
  NOT_UNDERSTOOD: msg("We could not turn these words into a figure. Read them yourself, or ask the insurer."),
};
/** For the answers about a waiting period whose end is known. */
const COUNTED = msg("Counted from {since}, this waiting period ends on {until}.");
const NEEDED: readonly { key: string; label: string }[] = [...PLAN_FIELDS, ...PLAN_QUESTIONS];

const rupees = (sum: number) => `₹${sum.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;

/** The words a finding rests on, each once: the first and the last day of a policy often stand in one line. */
export const wordsOf = ({ words }: Finding): PolicyWords[] => words.filter((w, i) => words.findIndex((x) => x.quote === w.quote && x.page === w.page) === i);

/** One finding in sentences. `day` writes a date in the person's language. */
export function findingText(tr: Translate, { because, figures: f, needs }: Finding, day: (iso: string) => string): string[] {
  const vars: Record<string, string> = {};
  for (const key of ["limit", "charge", "difference", "total"] as const) if (f[key] != null) vars[key] = rupees(f[key]);
  for (const key of ["since", "until"] as const) if (f[key]) vars[key] = day(f[key]);
  if (f.percent != null) vars.percent = String(f.percent);

  const text = [tr(SAYS[because], vars)];
  if (/^(WAIT_(RUNS|IF|NOT_AFTER|LONGER)|EARLIER)/.test(because)) text.unshift(tr(COUNTED, vars));
  if (because === "ABOVE_ROOM_LIMIT") {
    if (f.total != null) text.push(tr("For all days that is {total}.", vars));
    text.push(tr("Some policies then also pay only {percent}% of other charges. Read the wording of yours, or ask for a room within the limit.", vars));
  }
  if ((because === "YOU_PAY_A_SHARE" || because === "SHARE_SOMETIMES") && f.total != null) text.push(tr("Of the whole estimate that would be {total}.", vars));
  if (because === "COVER_START_NOT_KNOWN" && f.until) text.push(tr("If your cover began on {since}, it ends on {until}.", vars));
  if (f.per_day_assumed && f.limit != null) text.push(tr("The policy does not say that this limit is for one day. We took it so."));
  if (f.each) text.push(tr("The limit is for one eye, knee or session."));
  if (needs?.length) text.push(tr("To settle this, answer: {names}", { names: needs.map((key) => tr(NEEDED.find((n) => n.key === key)!.label)).join(" · ") }));
  return text;
}
