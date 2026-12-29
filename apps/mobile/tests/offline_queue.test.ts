import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { createOfflineQueue, sheetsOf, type QueuedAction, type QueueParts } from '../src/services/offlineQueue';

const failed = (statusCode: number, detail = 'x') => ({ statusCode, status: statusCode, message: `HTTP Error ${statusCode}`, detail });
// What version 1.2.0 put in the queue: no diagnosis, no cost, nothing left for the hospital.
const OLD_SHEET: QueuedAction = {
  id: 'act_1', type: 'SUBMIT_PREAUTH', timestamp: 1, retryCount: 0,
  payload: { caseId: 'CASE-1', claimData: { policy_number: 'P-1', patient_name: 'Test', hospital_name: 'City', treatment_plan: '' } },
};
const sheet = (id: string, caseId = 'CASE-1') => ({ ...OLD_SHEET, id, payload: { ...OLD_SHEET.payload, caseId } });

function setUp(stored: unknown, send: QueueParts['send'], options: { write?: () => boolean } = {}) {
  let disk = stored === null ? null : typeof stored === 'string' ? stored : JSON.stringify(stored);
  let clock = 1_000_000;
  const calls: QueuedAction[] = [];
  const queue = createOfflineQueue({
    read: async () => disk,
    write: async (value) => {
      if (options.write && !options.write()) return false;
      disk = value;
      return true;
    },
    send: async (action) => {
      calls.push(action);
      return send(action);
    },
    now: () => clock,
  });
  return { queue, calls, onDisk: () => JSON.parse(disk ?? '[]') as QueuedAction[], later: (ms = 60_000) => { clock += ms; } };
}

describe('offline queue: a cashless sheet is never lost without a word', () => {
  it('a sheet of the old version is refused once, kept to tell the person, and never sent again', async () => {
    const { queue, calls, onDisk, later } = setUp([OLD_SHEET], async () => { throw failed(422); });
    for (let i = 0; i < 5; i++) {
      await queue.replay(true);
      later();
    }
    assert.equal(calls.length, 1);
    assert.equal(onDisk()[0].stopped, 'refused');
    assert.deepEqual(sheetsOf(queue.items()).map((s) => s.stopped), ['refused']);
    await queue.remove('act_1');
    assert.deepEqual(onDisk(), []);
  });

  it('a case that is gone (404) or another state of the case (409) also ends in a message', async () => {
    for (const code of [400, 404, 409, 410, 413]) {
      const { queue } = setUp([OLD_SHEET], async () => { throw failed(code); });
      await queue.replay(false);
      assert.equal(queue.items()[0].stopped, 'refused', String(code));
    }
  });

  it('no connection or a server fault is tried three times with a pause, then the person is told', async () => {
    for (const code of [0, 500, 429]) {
      const { queue, calls, later } = setUp([OLD_SHEET], async () => { throw failed(code); });
      await queue.replay(false);
      await queue.replay(false);
      assert.equal(calls.length, 1, 'not again within the pause');
      for (let i = 0; i < 5; i++) {
        later();
        await queue.replay(false);
      }
      assert.equal(calls.length, 3);
      assert.equal(queue.items()[0].stopped, 'gave_up');
    }
  });

  it('without a right to the case (401, 403) it waits, and is tried again only when the app starts anew', async () => {
    for (const code of [401, 403]) {
      const { queue, calls, onDisk, later } = setUp([OLD_SHEET], async () => { throw failed(code); });
      await queue.replay(true);
      for (let i = 0; i < 5; i++) {
        later();
        await queue.replay(false);
      }
      assert.equal(calls.length, 1);
      assert.equal(onDisk()[0].needsReauth, true);
      assert.equal(onDisk()[0].stopped, undefined);
      later();
      await queue.replay(true);
      assert.equal(calls.length, 2);
    }
  });

  it('one that fails does not hold back the others', async () => {
    const other = { id: 'b', type: 'CHECK_SCHEME', payload: {}, timestamp: 1, retryCount: 0 };
    const { queue } = setUp([OLD_SHEET, other], async (a) => { if (a.id === 'act_1') throw failed(403); });
    await queue.replay(false);
    assert.deepEqual(queue.items().map((i) => i.id), ['act_1']);
  });

  it('tells the screens what was made while they were open', async () => {
    const { queue } = setUp([OLD_SHEET], async () => ({ claim_id: 'C' }));
    const sent: unknown[] = [];
    queue.onSent((action, response) => sent.push([action.id, response]));
    await queue.replay(false);
    assert.deepEqual(sent, [['act_1', { claim_id: 'C' }]]);
    assert.deepEqual(queue.items(), []);
  });
});

describe('offline queue: storage', () => {
  it('returns null, and keeps nothing, when the phone could not store the request', async () => {
    const { queue } = setUp(null, async () => ({}), { write: () => false });
    assert.equal(await queue.add('SUBMIT_PREAUTH', OLD_SHEET.payload), null);
    assert.deepEqual(queue.items(), []);
  });

  it('a request added while others are being sent is not overwritten', async () => {
    let go: () => void = () => {};
    const { queue, onDisk } = setUp([OLD_SHEET], () => new Promise((done) => { go = () => done({}); }));
    const replay = queue.replay(false);
    await new Promise((r) => setTimeout(r, 5));
    const id = await queue.add('CHECK_SCHEME', { state: 'x' });
    go();
    await replay;
    assert.deepEqual(onDisk().map((i) => i.id), [id]);
  });

  it('a request is not sent again right after it failed on the screen', async () => {
    const { queue, calls, later } = setUp(null, async () => ({}));
    await queue.add('CHECK_SCHEME', {});
    await queue.replay(false);
    assert.equal(calls.length, 0);
    later();
    await queue.replay(false);
    assert.equal(calls.length, 1);
  });

  it('a newer sheet for the case takes the place of the older one, so old values never overwrite new ones', async () => {
    const { queue, onDisk } = setUp([sheet('a'), sheet('b', 'CASE-2')], async () => ({}));
    await queue.dropSheets('CASE-1');
    assert.deepEqual(onDisk().map((i) => i.id), ['b']);
  });

  it('starts empty from anything unreadable', async () => {
    for (const stored of ['{', '{"a":1}', '[null, 3, {"id":1}]', '']) {
      const { queue, calls } = setUp(stored, async () => ({}));
      await queue.replay(true);
      assert.deepEqual(queue.items(), []);
      assert.equal(calls.length, 0);
    }
  });
});
