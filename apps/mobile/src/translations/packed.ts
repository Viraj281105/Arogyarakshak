/** Undoes scripts/pack-translations.js, the build step that stores Hindi and Marathi in one byte a character. */
import table from './packTable.json';

const charOf = new Map([...table.slots].map((slot, i) => [slot, [...table.chars][i]]));
const read = new Map<string, string>();

/** The text as written in ui.ts. Text that was not packed (tests, a build without the step) comes back unchanged. */
export function unpack(text: string): string {
  if (text[0] !== '\x02') return text;
  let known = read.get(text);
  if (known === undefined) {
    // Every second part stood between two marks and is written as it is.
    known = text.slice(1).split('\x01').map((part, i) => (i % 2 ? part : part.replace(/[^]/g, (c) => charOf.get(c) ?? c))).join('');
    read.set(text, known);
  }
  return known;
}
