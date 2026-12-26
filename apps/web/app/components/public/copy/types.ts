// Shapes of the public-site copy (Wave 3 M3). Plain strings only, so the pages stay Server
// Components and the copy never enters a client bundle (client parts receive strings as props).
import type { EvidenceState } from "../../ui/evidence";
import type { PublicModuleId } from "../publicNav";

export interface Link {
  label: string;
  href: string;
}

export interface TitledText {
  title: string;
  body: string;
}

/** A control or fact with the place in the repository it can be checked against. */
export interface SourcedFact extends TitledText {
  source: string;
}

export interface PageMeta {
  /** <title> (the site name is appended by the page). */
  title: string;
  description: string;
}

export interface FaqItem {
  id: string;
  question: string;
  answer: string[];
  /** Topic used for the help page filter chips. */
  topic: "basics" | "privacy" | "accounts" | "findings" | "modules";
  /** Extra words matched by the help search (synonyms, module names). */
  keywords: string;
}

export interface ReferenceSource {
  name: string;
  detail: string;
  /** What the repository records about the date of this data; never guessed. */
  date: string;
  /** Where in the repository the data or rule lives. */
  location: string;
}

export interface ExampleRow {
  label: string;
  value: string;
  evidence?: EvidenceState;
  note?: string;
}

export interface ModuleCopy {
  id: PublicModuleId;
  name: string;
  /** Name in Devanagari and its literal meaning. */
  native: string;
  meaning: string;
  /** One-line role, e.g. "Hospital bill audit". */
  role: string;
  /** "Checks against …" line for cards. */
  against: string;
  does: string[];
  /** Evidence states this capability's results can carry. */
  evidence: EvidenceState[];
  example: {
    title: string;
    intro: string;
    rows: ExampleRow[];
    conclusion: string;
  };
  limitations: string[];
  references: ReferenceSource[];
  cta: Link;
}

export type SceneId = "upload" | "read" | "check" | "act";
/** The five checks (Kadi is the shared layer, not a paper someone holds). */
export type PaperId = Exclude<PublicModuleId, "kadi">;

/** "Follow one letter": the home page's four pictures. Labels are short: the picture explains. */
export interface StoryCopy {
  kicker: string;
  heading: string;
  lede: string;
  tablistLabel: string;
  keptLabel: string;
  next: string;
  scenes: { id: SceneId; verb: string; title: string; kept: string }[];
  upload: { photo: string; consent: string; note: string };
  read: { masked: string; facts: string[]; fileGone: string; groq: string; groqWhen: string };
  check: { facts: string; rulebook: string; rule: string; outcomes: string[] };
  act: { draft: string; draftNote: string; steps: { who: string; by: string }[]; dial: string; dialNote: string };
}

/** "Which paper do you have?": one small picture for each check. */
export interface PapersCopy {
  kicker: string;
  heading: string;
  tablistLabel: string;
  start: string;
  sources: string;
  /** `limit` repeats one of the module's published limitations word for word. */
  items: { id: PaperId; paper: string; title: string; limit: string }[];
  bimanyay: { reasonLabel: string; reason: string; rule: string; result: string };
  billnyay: { billed: string; reference: string };
  daavisetu: { rows: { label: string; status: string }[]; sheet: string };
  dawacheck: { medicine: string; paid: string; working: string; ceiling: string; withGst: string; result: string };
  schemesetu: { home: string; doors: { name: string; result: string }[]; ask: string };
}

export type HelpSectionId = "ask" | "privacy" | "sources" | "about";

/** The picture of where a document and its details go. `when` is how long, or what must happen first. */
export interface DataMapCopy {
  label: string;
  steps: { id: "device" | "memory" | "database" | "erased"; title: string; body: string; when: string }[];
  side: { title: string; body: string; when: string };
}

export interface PublicCopy {
  /** "reviewed" only for English. Hindi and Marathi stay "pending" until a native speaker writes them. */
  translation: "source" | "machine";
  siteName: string;
  common: {
    synthetic: string;
    syntheticNote: string;
    checksAgainst: string;
    sourcePrefix: string;
  };
  landing: {
    meta: PageMeta;
    eyebrow: string;
    headlineLead: string;
    headlineEmphasis: string;
    lede: string;
    primaryCta: Link;
    secondaryCta: Link;
    /** Three icon labels, at most four words each. */
    assurances: string[];
    hero: { letterTitle: string; letterReason: string; appealTitle: string; appealBasis: string; reminder: string };
    story: StoryCopy;
    papers: PapersCopy;
    faq: { kicker: string; heading: string; ids: string[]; link: Link };
    finalCta: { heading: string; body: string };
  };
  security: {
    lede: string;
    controlsHeading: string;
    controls: SourcedFact[];
    flowHeading: string;
    flowLede: string;
    flow: { what: string; where: string; when: string }[];
    flowColumns: [string, string, string];
    limitsHeading: string;
    limitsLede: string;
    limits: TitledText[];
  };
  about: {
    kicker: string;
    lede: string;
    mission: { heading: string; body: string[] };
    principlesHeading: string;
    principles: TitledText[];
    isNot: { heading: string; items: string[] };
    built: { heading: string; items: TitledText[] };
    review: { heading: string; body: string; link: Link };
  };
  help: {
    meta: PageMeta;
    kicker: string;
    headline: string;
    jumpLabel: string;
    jump: { id: HelpSectionId; label: string }[];
    search: { label: string; filterLabel: string; placeholder: string; all: string; empty: string; count: string; topics: Record<FaqItem["topic"], string> };
    faqHeading: string;
    guidesHeading: string;
    guidesNote: string;
    guides: { id: PublicModuleId; ready: string[]; where: string }[];
    privacy: { heading: string; lede: string };
    map: DataMapCopy;
    checksHeading: string;
    languages: { heading: string; items: TitledText[] };
    deletion: { heading: string; items: TitledText[] };
  };
  evidence: { heading: string; lede: string; provenanceHeading: string; provenance: TitledText[] };
  faq: FaqItem[];
  modules: Record<PublicModuleId, ModuleCopy>;
  moduleSections: {
    does: string;
    evidence: string;
    example: string;
    limitations: string;
    references: string;
    referenceDate: string;
    referenceLocation: string;
  };
}
