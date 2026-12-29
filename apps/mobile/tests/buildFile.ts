/** Builds project files as an Android release does (babel.config.js, preset included) and runs the result. */
import { createRequire } from 'node:module';
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const require = createRequire(import.meta.url);
const babel = require('@babel/core') as {
  transformSync: (code: string, options: object) => { code: string };
  transformFileSync: (file: string, options: object) => { code: string };
};

type Caller = { isDev?: boolean; platform?: string };

const options = (caller: Caller) => ({
  cwd: process.cwd(),
  configFile: resolve('babel.config.js'),
  babelrc: false,
  caller: { name: 'metro', bundler: 'metro', engine: 'hermes', platform: 'android', isDev: false, ...caller },
});

export const buildFile = (file: string, caller: Caller = {}) => babel.transformFileSync(resolve(file), options(caller)).code;

/** Builds a text as if it were the file `filename`. */
export const buildText = (code: string, filename: string, caller: Caller = {}) =>
  babel.transformSync(code, { ...options(caller), filename: resolve(filename) }).code;

/** What a built file exports. Project files it asks for are built the same way. */
export function runBuilt(file: string, loaded = new Map<string, Record<string, unknown>>()): Record<string, unknown> {
  const path = resolve(file);
  const known = loaded.get(path);
  if (known) return known;
  const exports: Record<string, unknown> = {};
  loaded.set(path, exports);
  const ask = (name: string) => {
    if (!name.startsWith('.')) return require(name);
    const base = resolve(dirname(path), name);
    return runBuilt([`${base}.ts`, `${base}.tsx`, `${base}/index.ts`].find(existsSync) ?? base, loaded);
  };
  new Function('exports', 'require', 'module', buildFile(path))(exports, ask, { exports });
  return exports;
}
