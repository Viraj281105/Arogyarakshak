/**
 * Undoes scripts/pack-translations.js, the build step that compresses the Hindi and Marathi wording. Only built code calls
 * this: the sources and the tests hold the wording as it is written.
 */

/** Calls `make` once, when the value is first needed. */
export function once<T>(make: () => T): () => T {
  let made: { value: T } | undefined;
  return () => (made ??= { value: make() }).value;
}

// What a length or distance symbol stands for: a first value, and how many further bits are added to it (RFC 1951, 3.2.5).
const LENGTH_FROM = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const DISTANCE_FROM = [
  1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577,
];
const lengthBits = (i: number) => (i < 8 || i === 28 ? 0 : (i >> 2) - 1);
const distanceBits = (i: number) => (i < 4 ? 0 : (i >> 1) - 1);
/** The order in which the lengths of the code-length codes are written. */
const ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];

type Code = { count: number[]; symbols: number[] };

function codeFrom(lengths: number[]): Code {
  const count = new Array<number>(16).fill(0);
  const symbols: number[] = [];
  for (let bits = 1; bits < 16; bits++) {
    lengths.forEach((length, symbol) => {
      if (length !== bits) return;
      count[bits]++;
      symbols.push(symbol);
    });
  }
  return { count, symbols };
}

/** Reads a raw DEFLATE stream (RFC 1951) held seven bits a character. Each byte is a place in `alphabet`. */
export function inflate(alphabet: string, length: number, data: string): string {
  const out = new Uint16Array(length);
  let size = 0;
  let at = 0;
  let held = 0;
  let left = 0;

  const bits = (n: number): number => {
    while (left < n) {
      held |= data.charCodeAt(at++) << left;
      left += 7;
    }
    const value = held & ((1 << n) - 1);
    held >>= n;
    left -= n;
    return value;
  };
  const symbol = ({ count, symbols }: Code): number => {
    let code = 0;
    let first = 0;
    let index = 0;
    for (let n = 1; n < 16; n++) {
      // The same as `code |= bits(1)`, without the call: this is where nearly all the time goes.
      if (!left) {
        held = data.charCodeAt(at++);
        left = 7;
      }
      code |= held & 1;
      held >>= 1;
      left--;
      if (code - count[n] < first) return symbols[index + code - first];
      index += count[n];
      first = (first + count[n]) << 1;
      code <<= 1;
    }
    throw new Error('The packed wording is damaged.');
  };
  const codes = (): [Code, Code] => {
    const literals = bits(5) + 257;
    const distances = bits(5) + 1;
    const written = bits(4) + 4;
    const own = new Array<number>(19).fill(0);
    for (let i = 0; i < written; i++) own[ORDER[i]] = bits(3);
    const ownCode = codeFrom(own);
    const lengths: number[] = [];
    while (lengths.length < literals + distances) {
      const s = symbol(ownCode);
      if (s < 16) {
        lengths.push(s);
        continue;
      }
      const repeated = s === 16 ? lengths[lengths.length - 1] : 0;
      for (let n = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); n > 0; n--) lengths.push(repeated);
    }
    return [codeFrom(lengths.slice(0, literals)), codeFrom(lengths.slice(literals))];
  };
  const fixed = (): [Code, Code] => [
    codeFrom(Array.from({ length: 288 }, (_, i) => (i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8))),
    codeFrom(new Array<number>(30).fill(5)),
  ];

  for (let last = 0; !last; ) {
    last = bits(1);
    const kind = bits(2);
    if (kind === 0) {
      // Stored as it is, from the next whole byte on. Characters hold seven bits, so count the bits read so far.
      bits((8 - ((at * 7 - left) % 8)) % 8);
      const n = bits(16);
      bits(16);
      for (let i = 0; i < n; i++) out[size++] = alphabet.charCodeAt(bits(8));
      continue;
    }
    const [literals, distances] = kind === 1 ? fixed() : codes();
    for (let s = symbol(literals); s !== 256; s = symbol(literals)) {
      if (s < 256) {
        out[size++] = alphabet.charCodeAt(s);
        continue;
      }
      const copy = LENGTH_FROM[s - 257] + bits(lengthBits(s - 257));
      const d = symbol(distances);
      const back = DISTANCE_FROM[d] + bits(distanceBits(d));
      for (let i = 0; i < copy; i++, size++) out[size] = out[size - back];
    }
  }

  let text = '';
  for (let i = 0; i < length; i += 4096) text += String.fromCharCode.apply(null, out.subarray(i, i + 4096) as unknown as number[]);
  return text;
}

export const texts = (alphabet: string, length: number, data: string): string[] => inflate(alphabet, length, data).split('\0');

/** The table of ui.ts: English sentence -> [Hindi, Marathi]. */
export function table(keys: string[], alphabet: string, length: number, data: string): Record<string, readonly [string, string]> {
  const all = texts(alphabet, length, data);
  return Object.fromEntries(keys.map((key, i) => [key, [all[2 * i], all[2 * i + 1]]]));
}
