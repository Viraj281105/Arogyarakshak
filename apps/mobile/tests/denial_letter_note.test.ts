import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { letterNoteKey, type DenialLetterRead } from '../src/services/denialLetter';

// The same wording as the web app's tests/denial_letter_note.test.ts. The API says WHY a photo was poor (`note`).

type Status = DenialLetterRead['status'];
const note = (status: Status, n?: string | null) => letterNoteKey({ status, note: n } as Pick<DenialLetterRead, 'status' | 'note'>);

describe('which sentence a poor reading gets', () => {
  it('a clean read says nothing', () => {
    assert.strictEqual(note('read'), null);
    assert.strictEqual(note('read', null), null);
  });
  it('a document with unread pages says only part could be read', () => {
    assert.match(note('partly_read', 'partial')!, /only read part/);
  });
  it('an older API without a note keeps the old partial sentence for partly_read', () => {
    assert.match(note('partly_read')!, /only read part/);
  });
  it('a dim photo says it was hard to read and to check every value', () => {
    const t = note('partly_read', 'low_quality')!;
    assert.match(t, /hard to read/);
    assert.match(t, /Check every value/);
    assert.doesNotMatch(t, /only read part/);
  });
  it('a poor photo after Hindi and Marathi were tried says so', () => {
    assert.match(note('partly_read', 'script_tried')!, /Hindi and Marathi/);
  });
  it('a poor photo where the second pass did not run says the languages are not set up', () => {
    assert.match(note('partly_read', 'script_not_enabled')!, /not set up for those languages/);
  });
  it('unreadable: the plain sentence when there is no cause', () => {
    assert.match(note('unreadable')!, /clearer photo or a text PDF/);
  });
  it('unreadable after the second pass: says both were tried', () => {
    const t = note('unreadable', 'script_tried')!;
    assert.match(t, /Hindi and Marathi/);
    assert.match(t, /one page flat/);
  });
  it('unreadable with the languages not set up: says so', () => {
    assert.match(note('unreadable', 'script_not_enabled')!, /not set up for those languages/);
  });
});

describe('the screen uses it', () => {
  it('the letter screen no longer hard-codes the old partial sentence', () => {
    const src = readFileSync(join(__dirname, '..', 'src/screens/bimanyay/LetterReader.tsx'), 'utf8');
    assert.ok(src.includes('letterNoteKey'));
    assert.ok(!src.includes("tr('We could only read part of this document"));
  });
});
