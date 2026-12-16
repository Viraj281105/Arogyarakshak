import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { letterNoteKey, type DenialLetterRead } from '../app/lib/denialLetter';

// The API says WHY a photo was poor (`note`). The screen used to say "only part of this document" for every poor
// photo and "a clearer photo usually helps" for every unreadable one, which is wrong for a Hindi or Marathi letter.

type Status = DenialLetterRead['status'];
const note = (status: Status, n?: string | null) => letterNoteKey({ status, note: n } as Pick<DenialLetterRead, 'status' | 'note'>);

describe('which sentence a poor reading gets', () => {
  it('a clean read says nothing', () => {
    assert.equal(note('read'), null);
    assert.equal(note('read', null), null);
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
    const t = note('partly_read', 'script_tried')!;
    assert.match(t, /Hindi and Marathi/);
    assert.match(t, /Check every value/);
  });
  it('a poor photo where the second pass did not run says the languages are not set up', () => {
    const t = note('partly_read', 'script_not_enabled')!;
    assert.match(t, /not set up for those languages/);
  });
  it('unreadable: the plain sentence when there is no cause', () => {
    assert.match(note('unreadable')!, /clearer photo or a text PDF/);
    assert.match(note('unreadable', 'low_quality')!, /clearer photo or a text PDF/);
  });
  it('unreadable after the second pass: says both were tried and does not promise a clearer photo fixes it', () => {
    const t = note('unreadable', 'script_tried')!;
    assert.match(t, /Hindi and Marathi/);
    assert.match(t, /one page flat/);
  });
  it('unreadable with the languages not set up: says so', () => {
    assert.match(note('unreadable', 'script_not_enabled')!, /not set up for those languages/);
  });
});

describe('the screens use it', () => {
  const read = (rel: string) => readFileSync(join(__dirname, '..', rel), 'utf8');
  it('the upload panel and the check screen no longer hard-code the old sentences', () => {
    const upload = read('app/components/modules/bimanyay/LetterUpload.tsx');
    const confirm = read('app/components/modules/bimanyay/ConfirmFacts.tsx');
    assert.ok(upload.includes('letterNoteKey'));
    assert.ok(confirm.includes('letterNoteKey'));
    assert.ok(!upload.includes('"We could only read part of this document'), 'upload panel');
    assert.ok(!confirm.includes('"We could only read part of this document'), 'check screen');
  });
});
