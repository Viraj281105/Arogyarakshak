import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import Module from 'node:module';
import { readdirSync, readFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { api } from '../src/api';
import { readDenialLetter } from '../src/services/denialLetter';

// Expo replaces the phone's fetch with its own, which refuses React Native's { uri, name, type } part before anything
// is sent. Tests with a stand-in fetch never saw that, so these run the form through Expo's own code.
const winter = join(__dirname, '..', 'node_modules', 'expo', 'src', 'winter');
const { convertFormDataAsync } = require(join(winter, 'fetch', 'convertFormData.ts'));
const { installFormDataPatch } = require(join(winter, 'FormData.ts'));

class PhoneFormData {
  _parts: unknown[] = [];
  getParts() {
    return this._parts;
  }
}
installFormDataPatch(PhoneFormData);

const real = { fetch: globalThis.fetch, FormData: globalThis.FormData, load: (Module as any)._load };
afterEach(() => {
  globalThis.fetch = real.fetch;
  globalThis.FormData = real.FormData;
  (Module as any)._load = real.load;
});

/** A phone whose files hold their own address, and a server that keeps what it was sent. */
function phone(): string[] {
  const sent: string[] = [];
  globalThis.FormData = PhoneFormData as never;
  (Module as any)._load = function (id: string, ...rest: unknown[]) {
    if (id !== 'expo-file-system') return real.load.call(this, id, ...rest);
    return { File: class { constructor(readonly uri: string) {} async bytes() { return new TextEncoder().encode(`bytes of ${this.uri}`); } } };
  };
  globalThis.fetch = (async (_url: string, init: { body: unknown }) => {
    const { body } = await convertFormDataAsync(init.body, 'B');
    sent.push(new TextDecoder().decode(body));
    return new Response('{"status":"read"}', { status: 200 });
  }) as never;
  return sent;
}

describe('files leave the phone through Expo\'s own fetch', () => {
  it('a scanned document', async () => {
    const sent = phone();
    await api.kadi.uploadDocument('c1', { uri: 'file:///cache/a.jpg', name: 'bill.jpg', type: 'image/jpeg' });
    assert.match(sent[0], /name="file"; filename="bill\.jpg"\r\ncontent-type: image\/jpeg\r\n\r\nbytes of file:\/\/\/cache\/a\.jpg/);
  });

  it('a rejection letter', async () => {
    const sent = phone();
    await readDenialLetter({ uri: 'file:///cache/b.jpg', mimeType: 'image/jpeg' });
    assert.match(sent[0], /filename="letter_\d+\.jpg"\r\ncontent-type: image\/jpeg\r\n\r\nbytes of file:\/\/\/cache\/b\.jpg/);
  });
});

it('a browser version of a file never imports the file it replaces, which would be itself', () => {
  const src = join(__dirname, '..', 'src');
  const web = (readdirSync(src, { recursive: true }) as string[]).filter((path) => /\.web\.tsx?$/.test(path));
  assert.ok(web.length > 0);
  for (const path of web) {
    const own = basename(path).replace(/\.web\.tsx?$/, '');
    assert.ok(!readFileSync(join(src, path), 'utf8').includes(`'./${own}'`), path);
  }
});
