import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { buildFile, buildText } from './buildFile';

// The release build leaves out parts of React Native that the app never uses (docs/development/performance-budgets.md).
// Asking for one of them must stop the build, not fail on a phone.

const require = createRequire(import.meta.url);
const { LEFT_OUT } = require('../scripts/leave-out-parts.js') as { LEFT_OUT: Record<string, { parts: string[] }> };
const FILES: Record<string, string> = {
  'react-native': 'node_modules/react-native/index.js',
  '@react-native/virtualized-lists': 'node_modules/@react-native/virtualized-lists/index.js',
  Animated: 'node_modules/react-native/Libraries/Animated/AnimatedExports.js',
};
const offered = (code: string) => [...code.matchAll(/\bget (\w+)\(|defineProperty\(module\.exports,\s*['"](\w+)['"]/g)].map((m) => m[1] ?? m[2]);

const app = (code: string, caller = {}, file = 'src/screens/Example.tsx') => () => buildText(code, file, caller);
const REFUSED = /is left out of the release build/;
const UNCLEAR = /Name the parts of/;

describe('parts of React Native left out of the release', () => {
  for (const [module, file] of Object.entries(FILES)) {
    it(`${module}: exactly the listed parts are gone, and a development build keeps them`, () => {
      const all = offered(buildFile(file, { isDev: true }));
      const { parts } = LEFT_OUT[module];
      assert.deepEqual(parts.filter((p) => !all.includes(p)), []);
      assert.deepEqual(offered(buildFile(file)), all.filter((p) => !parts.includes(p)));
      assert.deepEqual(offered(buildFile(file, { platform: 'ios' })), all.filter((p) => !parts.includes(p)));
    });
  }

  it("Expo's old file functions: exactly the ones that only throw are gone, and a development build keeps them", () => {
    const folder = 'node_modules/expo-file-system/build';
    const warnings = readFileSync(join(__dirname, '..', folder, 'legacyWarnings.js'), 'utf8');
    const made = [...warnings.matchAll(/\bexport (?:async )?function (\w+)/g)].map((m) => m[1]);
    assert.deepEqual(LEFT_OUT['expo-file-system'].parts, made);
    assert.equal(warnings.match(/throw errorOnLegacyMethodUse\(/g)?.length, made.length);
    assert.match(buildFile(`${folder}/index.js`, { isDev: true }), /legacyWarnings/);
    const release = buildFile(`${folder}/index.js`);
    assert.doesNotMatch(release, /legacyWarnings/);
    assert.match(release, /\.\/File['"]/);
    assert.throws(() => buildText("export { File } from './File';", `${folder}/index.js`), /no longer offers/);
  });

  it('stops the build when code asks for a part that is left out, however it asks', () => {
    for (const code of [
      "import { View, FlatList } from 'react-native'; FlatList;",
      "import { FlatList as List } from 'react-native'; List;",
      "import * as RN from 'react-native'; RN.FlatList;",
      "import * as RN from 'react-native'; RN['FlatList'];",
      "import RN from 'react-native'; RN.FlatList;",
      "const { FlatList } = require('react-native');",
      "const { FlatList: List } = require('react-native') as typeof import('react-native');",
      "require('react-native').FlatList;",
      "const RN = require('react-native'); RN.FlatList;",
      "export { FlatList } from 'react-native';",
      "import { Animated } from 'react-native'; Animated.SectionList;",
      "import Lists from '@react-native/virtualized-lists'; Lists.VirtualizedList;",
      "import { downloadAsync } from 'expo-file-system'; downloadAsync;",
    ]) {
      assert.throws(app(code), REFUSED, code);
      assert.throws(app(code, { isDev: true }), REFUSED, `${code} (development)`);
      assert.throws(app(code, {}, 'node_modules/some-library/index.js'.replace('.js', '.tsx')), REFUSED, `${code} (library)`);
    }
  });

  it('stops the build when it cannot tell what is used', () => {
    for (const code of [
      "export * from 'react-native';",
      "import * as RN from 'react-native'; show(RN);",
      "import * as RN from 'react-native'; RN[name];",
      "const { View, ...rest } = require('react-native');",
      "show(require('react-native'));",
    ]) assert.throws(app(code), UNCLEAR, code);
  });

  it('accepts everything else', () => {
    for (const code of [
      "import { View, Animated } from 'react-native'; View; Animated.View;",
      "import type { FlatList } from 'react-native';",
      "import { type FlatList, View } from 'react-native'; View;",
      "const { Platform } = require('react-native') as typeof import('react-native');",
      "import * as RN from 'react-native'; RN.View;",
      "import { FlatList } from './own'; FlatList;",
      "import { File } from 'expo-file-system'; File;",
      "import { downloadAsync } from 'expo-file-system/legacy'; downloadAsync;",
    ]) assert.doesNotThrow(app(code), code);
  });

  it('leaves the browser build and libraries in a development build alone', () => {
    const code = "import { FlatList } from 'react-native'; FlatList;";
    assert.doesNotThrow(app(code, { platform: 'web' }));
    assert.doesNotThrow(app(code, { isDev: true }, 'node_modules/some-library/index.tsx'));
  });

  it('stops the build when React Native no longer offers a listed part', () => {
    assert.throws(() => buildText('module.exports = { get View() { return 1; } };', FILES['react-native']), /no longer offers .*FlatList/);
  });
});
