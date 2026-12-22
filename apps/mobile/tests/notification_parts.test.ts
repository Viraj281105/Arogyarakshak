// The app loads only the parts of expo-notifications that local reminders need. Those paths are inside the
// package, so an upgrade could move them: this checks them against the installed version.
import { describe, test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const source = readFileSync(join(process.cwd(), 'src/services/notificationScheduler.ts'), 'utf8');
const build = join(process.cwd(), 'node_modules/expo-notifications/build');
const parts = [...source.matchAll(/require\('expo-notifications\/build\/([\w.]+)'\)/g)].map((m) => m[1]);

/** The file Android gets: Metro prefers name.android.js, then name.native.js. */
const fileFor = (path: string) => [`${path}.android.js`, `${path}.native.js`, `${path}.js`].find((f) => existsSync(f));

/** Every file reached from the parts through relative imports. */
function reached(): Map<string, string> {
  const seen = new Map<string, string>();
  const queue = parts.map((p) => join(build, p));
  while (queue.length) {
    const path = queue.pop() as string;
    const file = fileFor(path);
    assert.ok(file, `missing from the installed expo-notifications: ${path}`);
    if (seen.has(file)) continue;
    const text = readFileSync(file, 'utf8');
    seen.set(file, text);
    for (const m of text.matchAll(/from '(\.[^']+)'|import '(\.[^']+)'/g)) queue.push(join(dirname(file), m[1] ?? m[2]));
  }
  return seen;
}

describe('parts of expo-notifications the app loads', () => {
  test('the whole package is never loaded', () => {
    assert.doesNotMatch(source, /require\('expo-notifications'\)|from 'expo-notifications'/);
    assert.ok(parts.length > 0);
  });

  test('together they export every name the app uses', () => {
    const used = source.match(/export interface NotificationsModule \{([\s\S]*?)\n\}/)?.[1] ?? '';
    const names = [...used.matchAll(/^ {2}(\w+)\??[(:]/gm)].map((m) => m[1]);
    assert.equal(names.length, 9);
    const text = parts.map((p) => readFileSync(fileFor(join(build, p)) as string, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '')).join('\n');
    for (const name of names) assert.match(text, new RegExp(`^\\s*export (?:async function|function|var|const) ${name}\\b`, 'm'), name);
  });

  test('none of them reaches the push-token code', () => {
    const files = [...reached().keys()].map((f) => f.replace(/\\/g, '/').split('/build/')[1]);
    assert.deepEqual(files.filter((f) => /PushToken|TokenEmitter|ServerRegistration|topicSubscription/i.test(f)), []);
  });
});
