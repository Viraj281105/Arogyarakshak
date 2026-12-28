// Build step (babel.config.js): writes the Hindi and Marathi wording of the app as compressed text.
// Hermes stores a string with one character outside ASCII in two bytes a character, and every string has an entry in two
// tables besides, so the wording was the part of the Android bundle that grew most with each screen.
//
// The sources stay readable; src/translations/packed.ts undoes this the first time Hindi or Marathi is shown:
//   ui.ts                                 its whole table becomes one compressed text
//   strings.ts and shared/i18n/common.ts  the texts outside ASCII of `hi` and `mr` do; the two are built when first read
//
// Metro keeps the files it has already built. After a change here, start it once with --clear.
const path = require('node:path');
const zlib = require('node:zlib');

const SEPARATOR = '\0';
const OUTSIDE_ASCII = /[^\x00-\x7f]/;
const READER = path.resolve(__dirname, '../src/translations/packed.ts');
const TABLE = /[\\/]src[\\/]translations[\\/]ui\.ts$/;
const BLOCKS = /[\\/]src[\\/](translations[\\/]strings|shared[\\/]i18n[\\/]common)\.ts$/;

/** Eight bits a byte -> seven bits a character, lowest bit first, so that every character is ASCII (one byte in Hermes). */
function toAscii(bytes) {
  let text = '';
  let held = 0;
  let bits = 0;
  for (const byte of bytes) {
    held |= byte << bits;
    for (bits += 8; bits >= 7; bits -= 7, held >>= 7) text += String.fromCharCode(held & 127);
  }
  return bits ? text + String.fromCharCode(held) : text;
}

/** The arguments of `texts()` in packed.ts: the characters in use, the length, and the compressed text. */
function compress(texts) {
  for (const text of texts) if (text.includes(SEPARATOR)) throw new Error(`A translation holds the control character that separates the texts: ${JSON.stringify(text)}`);
  const all = texts.join(SEPARATOR);
  const units = all.split('');
  const alphabet = [...new Set(units)].sort();
  if (alphabet.length > 256) throw new Error(`The translations use ${alphabet.length} different characters; the packing has room for 256.`);
  const place = new Map(alphabet.map((unit, i) => [unit, i]));
  const bytes = Uint8Array.from(units, (unit) => place.get(unit));
  return [alphabet.join(''), all.length, toAscii(zlib.deflateRawSync(bytes, { level: 9 }))];
}

function packTranslations({ types: t }) {
  const nameOf = (property) => property.key.name ?? property.key.value;
  const literal = (value) => (typeof value === 'number' ? t.numericLiteral(value) : t.stringLiteral(value));
  const call = (fn, ...args) => t.callExpression(fn, args);
  const constant = (name, value) => t.variableDeclaration('const', [t.variableDeclarator(name, value)]);

  /** `require('<packed.ts>').<name>`, seen from the file being built. */
  const reader = (filename, name) => {
    const from = path.relative(path.dirname(filename), READER).replace(/\\/g, '/').replace(/\.ts$/, '');
    return t.memberExpression(call(t.identifier('require'), literal(from.startsWith('.') ? from : `./${from}`)), t.identifier(name));
  };

  /** The exported object of a wording file, e.g. `export const UI = { ... }`. */
  function exportedObject(program, wanted) {
    for (const statement of program.get('body')) {
      if (!statement.isExportNamedDeclaration()) continue;
      const declaration = statement.get('declaration');
      if (!declaration.isVariableDeclaration()) continue;
      const init = declaration.get('declarations.0.init');
      if (init.isObjectExpression() && wanted(init.node)) return { statement, init };
    }
    throw program.buildCodeFrameError('scripts/pack-translations.js no longer recognises this wording file. Update it with the file.');
  }

  function packTable(program, filename) {
    const { init } = exportedObject(program, () => true);
    const keys = [];
    const texts = [];
    for (const row of init.get('properties')) {
      const pair = row.node.value;
      const plain = row.isObjectProperty() && !row.node.computed && pair.type === 'ArrayExpression' && pair.elements.length === 2;
      if (!plain || pair.elements.some((e) => e?.type !== 'StringLiteral')) {
        throw row.buildCodeFrameError('Write each row as "English": ["Hindi", "Marathi"], with plain texts. scripts/pack-translations.js cannot read anything else.');
      }
      keys.push(literal(nameOf(row.node)));
      texts.push(...pair.elements.map((e) => e.value));
    }
    init.replaceWith(call(reader(filename, 'table'), t.arrayExpression(keys), ...compress(texts).map(literal)));
  }

  function packBlocks(program, filename) {
    const LANGUAGES = ['hi', 'mr'];
    const { statement, init } = exportedObject(program, (object) => LANGUAGES.every((l) => object.properties.some((p) => p.key && nameOf(p) === l)));
    const list = program.scope.generateUidIdentifier('texts');
    const built = [];
    const texts = [];
    for (const block of init.get('properties')) {
      if (!block.isObjectProperty() || !LANGUAGES.includes(nameOf(block.node))) continue;
      block.get('value').traverse({
        StringLiteral(text) {
          if (text.key === 'key' || !OUTSIDE_ASCII.test(text.node.value)) return;
          text.replaceWith(t.memberExpression(call(list), literal(texts.push(text.node.value) - 1), true));
        },
      });
      const language = nameOf(block.node);
      const make = program.scope.generateUidIdentifier(language);
      built.push(constant(make, call(reader(filename, 'once'), t.arrowFunctionExpression([], block.node.value))));
      block.replaceWith(t.objectMethod('get', t.identifier(language), [], t.blockStatement([t.returnStatement(call(make))])));
    }
    const read = t.arrowFunctionExpression([], call(reader(filename, 'texts'), ...compress(texts).map(literal)));
    statement.insertBefore([constant(list, call(reader(filename, 'once'), read)), ...built]);
  }

  return {
    visitor: {
      Program(program, { filename }) {
        if (TABLE.test(filename ?? '')) packTable(program, filename);
        else if (BLOCKS.test(filename ?? '')) packBlocks(program, filename);
      },
    },
  };
}

module.exports = { compress, packTranslations };
