import type { components } from '../shared/api-client';
import { format, msg, type Translate } from '../translations/tr';

/**
 * DawaCheck whole-bill check: the editable lines, the request, and the words for each answer (ADR-067).
 *
 * This is the web app's apps/web/app/lib/medicineBill.ts with only the imports changed; tests/web_twins.test.ts fails
 * if the two drift apart. The server matches and does all the money arithmetic; nothing here adds or rounds a price.
 */

export type BillLinePayload = components['schemas']['MedicineLine-Input'];
export type BillCheckResult = components['schemas']['MedicineBillCheck'];
export type BillLineResult = components['schemas']['MedicineLineResult'];
type Form = NonNullable<BillLinePayload['form']>;
type Release = NonNullable<BillLinePayload['release']>;
type Unit = NonNullable<BillLinePayload['quantity_unit']>;
type ContentUnit = NonNullable<BillLinePayload['pack_unit']>;

export type PhotoRead = components['schemas']['MedicinePhotoResponse'];
export type PhotoMedicine = components['schemas']['MedicineFromPhoto'];
export type PhotoKind = components['schemas']['PhotoKind'];

export const MAX_BILL_LINES = 100;

/** What the person settles one by one when it was read from a photo (ADR-078). */
export type PhotoField = 'name' | 'strength' | 'amount';
export interface PhotoValue {
  /** The words of the photo it was read from. */
  words: string;
  /** Readings that do not agree. The field is then empty, and the person picks one or types. */
  choices: string[];
  right: boolean;
}

export interface DraftLine {
  id: number;
  name: string;
  strength: string;
  /** "form|RELEASE"; the release part is empty when it is not known. */
  product: string;
  quantity: string;
  quantityUnit: Unit | '';
  packSize: string;
  packUnit: ContentUnit | '';
  amount: string;
  /** Only for a line read from a photo. A field the person typed in is no longer here. */
  photo?: Partial<Record<PhotoField, PhotoValue>>;
}

export const emptyLine = (id: number): DraftLine => ({
  id, name: '', strength: '', product: '', quantity: '', quantityUnit: '', packSize: '', packUnit: '', amount: '',
});

/** Dosage form and release form are chosen together, because the pack states them together. */
export const PRODUCTS: { value: string; label: string }[] = [
  { value: 'tablet|PLAIN', label: msg('Tablet, plain') },
  { value: 'tablet|SR', label: msg('Tablet marked SR (sustained release)') },
  { value: 'tablet|ER', label: msg('Tablet marked ER, XR or XL (extended release)') },
  { value: 'tablet|MR', label: msg('Tablet marked MR (modified release)') },
  { value: 'tablet|CR', label: msg('Tablet marked CR (controlled release)') },
  { value: 'tablet|PR', label: msg('Tablet marked PR (prolonged release)') },
  { value: 'tablet|DR', label: msg('Tablet marked DR (delayed release)') },
  { value: 'tablet|EC', label: msg('Tablet, enteric coated or gastro resistant') },
  { value: 'tablet|DT', label: msg('Tablet, dispersible (DT)') },
  { value: 'tablet|ODT', label: msg('Tablet, mouth dissolving (ODT)') },
  { value: 'tablet|EFFERVESCENT', label: msg('Tablet, effervescent') },
  { value: 'tablet|CHEWABLE', label: msg('Tablet, chewable') },
  { value: 'tablet|', label: msg('Tablet, kind not known') },
  { value: 'capsule|PLAIN', label: msg('Capsule, plain') },
  { value: 'capsule|SR', label: msg('Capsule marked SR (sustained release)') },
  { value: 'capsule|ER', label: msg('Capsule marked ER, XR or XL (extended release)') },
  { value: 'capsule|MR', label: msg('Capsule marked MR (modified release)') },
  { value: 'capsule|DR', label: msg('Capsule marked DR (delayed release)') },
  { value: 'capsule|EC', label: msg('Capsule, enteric coated or gastro resistant') },
  { value: 'capsule|', label: msg('Capsule, kind not known') },
  { value: 'injection|', label: msg('Injection') },
  { value: 'injection|LA', label: msg('Injection, long acting or depot') },
  { value: 'liquid|', label: msg('Syrup, suspension or other liquid to drink') },
  { value: 'oral drops|', label: msg('Drops to drink') },
  { value: 'eye drops|', label: msg('Eye drops') },
  { value: 'ear drops|', label: msg('Ear drops') },
  { value: 'nasal drops|', label: msg('Nose drops') },
  { value: 'nasal spray|', label: msg('Nose spray') },
  { value: 'cream|', label: msg('Cream') },
  { value: 'ointment|', label: msg('Ointment') },
  { value: 'eye ointment|', label: msg('Eye ointment') },
  { value: 'gel|', label: msg('Gel') },
  { value: 'lotion|', label: msg('Lotion') },
  { value: 'solution|', label: msg('Solution') },
  { value: 'powder|', label: msg('Powder') },
  { value: 'sachet|', label: msg('Sachet or granules') },
  { value: 'metered dose inhaler|', label: msg('Inhaler, metered dose (MDI)') },
  { value: 'dry powder inhaler|', label: msg('Inhaler, dry powder (DPI)') },
  { value: 'nebuliser solution|', label: msg('Nebuliser solution') },
  { value: 'suppository|', label: msg('Suppository') },
  { value: 'pessary|', label: msg('Pessary') },
  { value: 'patch|', label: msg('Skin patch') },
  { value: 'lozenge|', label: msg('Lozenge') },
];

export const UNIT_LABEL: Record<Unit, string> = {
  tablet: msg('tablet'), capsule: msg('capsule'), vial: msg('vial'), ampoule: msg('ampoule'), ml: msg('ml'), g: msg('gram'),
  dose: msg('dose'), suppository: msg('suppository'), pessary: msg('pessary'), sachet: msg('sachet'), patch: msg('patch'),
  lozenge: msg('lozenge'), strip: msg('strip'), pack: msg('pack'), bottle: msg('bottle'), tube: msg('tube'), inhaler: msg('inhaler'),
};
const CONTAINERS: ReadonlySet<string> = new Set(['strip', 'pack', 'bottle', 'tube', 'inhaler']);
export const UNITS = Object.keys(UNIT_LABEL) as Unit[];
export const CONTENT_UNITS = UNITS.filter((u): u is ContentUnit => !CONTAINERS.has(u));

/** The pack size matters for a strip, pack or bottle, and for a vial or ampoule priced per ml. */
export const asksPackSize = (unit: string) => CONTAINERS.has(unit) || unit === 'vial' || unit === 'ampoule';

export const unitLabel = (unit: string | null | undefined, tr: Translate) =>
  unit ? tr(UNIT_LABEL[unit as Unit] ?? unit) : tr('unit');

export function draftFromDocument(id: number, line: BillLinePayload): DraftLine {
  return {
    id,
    name: line.name,
    strength: line.strength ?? '',
    product: line.form ? `${line.form}|${line.release ?? ''}` : '',
    quantity: String(line.quantity ?? ''),
    quantityUnit: line.quantity_unit ?? '',
    packSize: String(line.pack_size ?? ''),
    packUnit: line.pack_unit ?? '',
    amount: String(line.amount_paid ?? ''),
  };
}

export function draftFromPhoto(id: number, read: PhotoMedicine): DraftLine {
  const line = draftFromDocument(id, read.line);
  const photo: DraftLine['photo'] = {};
  const from = (field: PhotoField, words: string | null | undefined, choices: string[] = []) => {
    if (line[field] || choices.length > 0) photo[field] = { words: words ?? '', choices, right: false };
  };
  from('name', read.name_words);
  from('strength', read.strength_words, read.strength_choices);
  from('amount', read.price_words, read.price_choices);
  return { ...line, photo };
}

/** The line after a change by the person. What they typed or picked is theirs, so the photo has no say in it any more. */
export function edited(line: DraftLine, change: Partial<DraftLine>): DraftLine {
  if (!line.photo || change.photo) return { ...line, ...change };
  const photo = Object.fromEntries(Object.entries(line.photo).filter(([field]) => !(field in change)));
  return { ...line, ...change, photo };
}

export const settled = (line: DraftLine, field: PhotoField, right: boolean): Partial<DraftLine> => {
  const value = line.photo?.[field];
  return value ? { photo: { ...line.photo, [field]: { ...value, right } } } : {};
};

/** The fields read from the photo that nobody has said are right. */
export const unsettled = (line: DraftLine): PhotoField[] =>
  (Object.keys(line.photo ?? {}) as PhotoField[]).filter((field) => line[field].trim() && !line.photo?.[field]?.right);

export const isBlank = (d: DraftLine) =>
  ![d.name, d.strength, d.product, d.quantity, d.quantityUnit, d.packSize, d.packUnit, d.amount].some((v) => v.trim());

// No comma is accepted: "1,5" and "1,500" would need a guess about what the comma means.
const AMOUNT = /^\d{1,8}(\.\d{1,2})?$/;
const COUNT = /^\d{1,6}(\.\d{1,3})?$/;

/** What stops this line from being sent, or null. A fact left empty is allowed: the answer asks for it. */
export function lineProblem(d: DraftLine): string | null {
  if (!d.name.trim()) return msg('Enter the medicine name, or remove this line.');
  if (unsettled(d).length > 0) return msg('Compare what was read from your photo with the pack or the prescription, and tick what is right.');
  if (d.amount.trim() && !AMOUNT.test(d.amount.trim())) return msg('Write the amount in digits without a comma, for example 1250.50.');
  if (d.quantity.trim() && !COUNT.test(d.quantity.trim())) return msg('Write the quantity in digits without a comma.');
  if (asksPackSize(d.quantityUnit) && d.packSize.trim() && !COUNT.test(d.packSize.trim())) return msg('Write the pack size in digits without a comma.');
  return null;
}

export function toPayload(d: DraftLine): BillLinePayload {
  const [form, release] = d.product.split('|');
  const pack = asksPackSize(d.quantityUnit);
  return {
    name: d.name.trim(),
    strength: d.strength.trim() || undefined,
    form: (form || undefined) as Form | undefined,
    release: (release || undefined) as Release | undefined,
    quantity: d.quantity.trim() || undefined,
    quantity_unit: d.quantityUnit || undefined,
    pack_size: (pack && d.packSize.trim()) || undefined,
    pack_unit: (pack && d.packUnit) || undefined,
    amount_paid: d.amount.trim() || undefined,
  };
}

const PART: Record<string, string> = {
  strength: msg('the strength'), form: msg('the dosage form'), release: msg('the release form'), name: msg('the name'),
};

/** The same sentences as packages/dawacheck/dawacheck/reasons.py, by code, so they can be translated. */
export const REASON: Record<string, string> = {
  SPELLING_UNCONFIRMED: msg('Is this “{suggestion}”? Correct the name if it is, so that the right medicine is compared.'),
  STRENGTH_MISSING: msg('The strength is not stated. Copy it from the pack, for example 500 mg.'),
  STRENGTH_UNIT_MISSING: msg('The strength has no unit. Copy it from the pack with mg, mcg, g or %.'),
  STRENGTH_PARTS_MISSING: msg('This is a combination. Copy the strength of each ingredient, for example 500 mg + 125 mg.'),
  FORM_MISSING: msg('The dosage form is not stated: tablet, capsule, injection, syrup or another.'),
  RELEASE_MISSING: msg('It is not stated whether this is a plain tablet or capsule, or one marked SR, ER, XR, MR, DT or enteric coated.'),
  NOT_LISTED: msg('This medicine is not in the price list used here. That does not mean it has no ceiling price.'),
  UNKNOWN_WORD: msg('The word “{word}” in the name is not in the price list. It may mean a different product, so no price was compared.'),
  FACTS_DIFFER: msg('The list has this medicine, but not this product: {parts} differs. A price is never taken from another strength or form.'),
  NAME_UNREADABLE: msg('The name could not be read as a medicine name.'),
  NAME_INCOMPLETE: msg('The list has this word only as part of a longer name. Copy the full name from the pack.'),
  SEVERAL_KINDS: msg('The list has more than one kind of this medicine, each with its own ceiling. Copy the full name from the pack. If it is the ordinary kind, write “conventional” after the name.'),
  INGREDIENTS_DIFFER: msg('The list has no row with exactly these ingredients.'),
  FACTS_CONFLICT: msg('The name says one thing and the strength or form says another. Correct the one that is wrong.'),
  STRENGTH_KIND_DIFFERS: msg('The list gives this strength in another way, for example mg per ml. Copy the strength from the pack in that way.'),
  SEVERAL_ROWS: msg('The list has more than one ceiling for this product, so none was chosen.'),
  PACK_CONDITION: msg('The ceiling for this product depends on the pack size, which this check does not compare.'),
  ROW_NOT_COMPARABLE: msg('The list has this product, but its unit or strength is written in a way this check does not convert.'),
  AMOUNT_MISSING: msg('The amount paid for this line is not stated.'),
  QUANTITY_MISSING: msg('How much was bought is not stated.'),
  PACK_SIZE_MISSING: msg('The ceiling is for one {unit}. State how much one strip, pack or bottle holds.'),
  INVALID_QUANTITY: msg('The quantity and the pack size must be above zero, and whole numbers for tablets, vials and packs.'),
  UNIT_NOT_CONVERTIBLE: msg('The ceiling is for one {unit}, and the quantity bought does not convert to that.'),
  PACK_SIZE_CONFLICT: msg('The name gives one pack size and the line gives another. Correct the one that is wrong.'),
};

/** Why a line was not compared. A code this build does not know shows the server's own sentence. */
export function reasonText(r: BillLineResult, tr: Translate = (key, vars) => format(key, vars)): string {
  const codes = r.missing?.length ? r.missing : [r.reason_code ?? ''];
  if (codes.some((c) => !REASON[c])) return r.reason ?? tr('Not compared');
  const vars = {
    suggestion: r.suggestion ?? '',
    word: r.unknown_word ?? '',
    unit: unitLabel(r.ceiling_unit, tr),
    parts: (r.differs ?? []).map((p) => tr(PART[p] ?? p)).join(', '),
  };
  return codes.map((c) => tr(REASON[c], vars)).join(' ');
}

/** Says which word of the name was read past, so nothing on the pack is ignored in silence. */
export const saltNote = (r: BillLineResult, tr: Translate = (key, vars) => format(key, vars)): string | null =>
  r.salt_in_name ? tr('The list names this medicine without “{salt}”, and its salts share one ceiling. If the pack shows two amounts, use the one after “equivalent to”.', { salt: r.salt_in_name }) : null;

export const PHOTO_KINDS: readonly { value: PhotoKind; label: string }[] = [
  { value: 'pack', label: msg('A strip, box or bottle') },
  { value: 'prescription', label: msg('Printed prescription') },
];

export const PHOTO_RIGHT: Record<PhotoField, string> = {
  name: msg('The name is right'), strength: msg('The strength is right'), amount: msg('This is what I paid'),
};

/** The sentences for a photo that could not be sent or read, where those of a paper do not fit. */
export const PHOTO_PROBLEMS = {
  empty: msg('This file is empty. Choose your photo again.'),
  signed_out: msg('Please sign in again to read your photo.'),
  other: msg('We could not read this photo. Type the medicine in by hand.'),
};

export interface PhotoMessage {
  warning: boolean;
  text: string;
  vars?: Record<string, number>;
  /** Lines of the photo, as printed. */
  lines?: string[];
}

/** What to say about a photo that was read; `added` is how many lines there was room for. */
export function photoMessages(read: PhotoRead, kind: PhotoKind, added: number): PhotoMessage[] {
  const out: PhotoMessage[] = [];
  const say = (warning: boolean, text: string, more: Partial<PhotoMessage> = {}) => out.push({ warning, text, ...more });
  const found = read.medicines?.length ?? 0;
  const lines = read.unread ?? [];
  if (read.status === 'unreadable') {
    say(true, msg('We could not read this photo. Take it again flat, close and in good light, or type the medicine in by hand.'));
    return out;
  }
  if (added > 0) say(false, msg('Lines read from your photo: {count}. Compare each one with the pack or the prescription.'), { vars: { count: added } });
  if (found > added) say(true, msg('Medicines left out because one check takes {max} lines: {count}.'), { vars: { max: MAX_BILL_LINES, count: found - added } });
  if (read.several) say(true, msg('This photo shows more than one pack, so none was chosen. Photograph one pack at a time.'));
  if (lines.length > 0 && kind === 'pack') say(true, msg('An ingredient could not be read, so no name was filled in: half of a combination is another medicine. Read it on the pack:'), { lines });
  if (lines.length > 0 && kind === 'prescription') say(true, msg('These lines were not filled in. They could not be read for certain, or they are about a medicine to stop. Read them on your prescription:'), { lines });
  if (read.more_lines) say(true, msg('{count} more lines are not shown here.'), { vars: { count: read.more_lines } });
  if (found === 0 && !read.several && lines.length === 0) say(true, msg('We found no medicine in this photo. Photograph the side with the ingredients and the price, or type the medicine in by hand.'));
  if (read.note === 'partial') say(true, msg('We could read {read} of {total} pages. What we did not find may stand on a page we did not read.'), { vars: { read: read.pages_read ?? 0, total: read.pages_total ?? 0 } });
  if (read.note === 'low_quality') say(true, msg('The photo was hard to read, so some words may be wrong. Compare each word with the pack or the prescription.'));
  return out;
}

export const rupeeText = (amount: string | null | undefined) => (amount == null ? '—' : `₹${amount}`);
