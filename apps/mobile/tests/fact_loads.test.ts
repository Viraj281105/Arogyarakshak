import { describe, it } from 'node:test';
import assert from 'node:assert';
import { factLoads } from '../src/services/factLoads';
import type { ClaimFact } from '../src/shared/api-client';

// The tabs stay open, so a form can be left while its case is still loading, and another module can change the case meanwhile.

const fact = (key: string, value: string) => ({ key, value }) as unknown as ClaimFact;
const INSURER = fact('insurer_name', 'A');
const STATE = fact('home_state', 'Goa');

describe('what a form takes from the facts of a case', () => {
  it('the first time: everything, and nothing that was typed is replaced', () => {
    const loads = factLoads();
    loads.start('a', 0);
    assert.deepEqual(loads.finish('a', [INSURER], []), { facts: [INSURER], replace: false, isNew: false });
  });

  it('coming back: only what changed meanwhile, or nothing', () => {
    const loads = factLoads();
    loads.start('a', 0);
    loads.finish('a', [INSURER], []);
    loads.start('a', 0);
    assert.equal(loads.finish('a', [INSURER], [INSURER]), null);
    loads.start('a', 0);
    assert.deepEqual(loads.finish('a', [INSURER, STATE], [INSURER]), { facts: [STATE], replace: false, isNew: true });
  });

  it('another case: nothing of the first may stay, also when the person left before it was loaded', () => {
    const loads = factLoads();
    loads.start('a', 0);
    loads.finish('a', [INSURER], []);
    loads.start('b', 0); // left before the answer came
    loads.start('b', 0);
    assert.deepEqual(loads.finish('b', [STATE], [INSURER]), { facts: [STATE], replace: true, isNew: false });
    loads.start('c', 0);
    assert.deepEqual(loads.finish('c', null, [STATE]), { facts: [], replace: true, isNew: false }, 'and when it cannot be loaded');
  });

  it('a case that could not be loaded is read in full the next time, and the form stays as it is until then', () => {
    const loads = factLoads();
    loads.start('a', 0);
    assert.equal(loads.finish('a', null, []), null);
    loads.start('a', 0);
    assert.deepEqual(loads.finish('a', [INSURER], []), { facts: [INSURER], replace: false, isNew: false });
  });

  it('facts handed over by another module are all new, also when the first try was cut off', () => {
    const loads = factLoads();
    loads.start('a', 0);
    loads.finish('a', [INSURER], []);
    loads.start('a', 7);
    loads.start('a', 7);
    assert.deepEqual(loads.finish('a', [INSURER], [INSURER]), { facts: [INSURER], replace: false, isNew: true });
    assert.equal(loads.isOpen('a'), true);
    assert.equal(loads.isOpen('b'), false);
  });
});
