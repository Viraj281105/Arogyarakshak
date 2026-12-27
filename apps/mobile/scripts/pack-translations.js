// Build step (babel.config.js): writes the Hindi and Marathi of src/translations/ui.ts in one byte a character.
// Hermes stores a string with one character outside ASCII in two bytes a character, so the wording was the part of the
// Android bundle that grew most. The source stays readable; src/translations/packed.ts undoes this when text is looked up.
//
// Metro keeps the files it has already built. After a change here or in packTable.json, start it once with --clear.
const { chars, slots } = require('../src/translations/packTable.json');

const MARK = '\x02'; // the first sign of every packed text
const PLAIN = '\x01'; // stands before and after a stretch written as it is
const OUTSIDE_ASCII = /[^\x00-\x7f]/;
const OWN_SIGNS = /[\x01\x02]/;
const slotOf = new Map([...chars].map((char, i) => [char, slots[i]]));
const taken = new Set(slots);

function pack(text) {
  if (OWN_SIGNS.test(text)) throw new Error(`A translation holds a control character the packing uses itself: ${JSON.stringify(text)}`);
  if (!OUTSIDE_ASCII.test(text)) return text;
  let out = MARK;
  let plain = false;
  for (const char of text) {
    const slot = slotOf.get(char);
    // A character that is used as a slot must be marked, or it would be read as the character it stands for.
    const mustBePlain = slot === undefined && (taken.has(char) || OUTSIDE_ASCII.test(char));
    if (mustBePlain !== plain && (mustBePlain || slot !== undefined)) {
      out += PLAIN;
      plain = mustBePlain;
    }
    out += slot ?? char;
  }
  return out;
}

const WORDING = /[\\/]src[\\/]translations[\\/]ui\.ts$/;

/** Babel plugin. In ui.ts only the translations stand in arrays; the English keys do not. */
function packTranslations({ types }) {
  return {
    visitor: {
      ArrayExpression({ node }, { filename }) {
        if (!WORDING.test(filename ?? '')) return;
        node.elements = node.elements.map((e) => (e && e.type === 'StringLiteral' && pack(e.value) !== e.value ? types.stringLiteral(pack(e.value)) : e));
      },
    },
  };
}

module.exports = { pack, packTranslations };
