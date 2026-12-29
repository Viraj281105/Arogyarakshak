import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { apiErrorMessage } from '../app/lib/apiFetch';

const answer = (body: unknown, status = 422) => new Response(JSON.stringify(body), { status });

describe('the text shown for a refused request', () => {
  it('is the sentence of a detail that also holds data for the page', async () => {
    const detail = { message: 'The form was not made. Check: Age.', failed_fields: [{ field: 'age', reason: 'not_a_number' }] };
    assert.equal(await apiErrorMessage(answer({ detail })), 'The form was not made. Check: Age.');
  });

  it('stays as it was for a sentence, a list of faults and a body without either', async () => {
    assert.equal(await apiErrorMessage(answer({ detail: 'Not found' }, 404)), 'Not found');
    assert.equal(await apiErrorMessage(answer({ detail: [{ loc: ['body', 'age'], msg: 'Field required' }] })), 'age: Field required');
    assert.equal(await apiErrorMessage(answer({ message: 'Too many requests' }, 429)), 'Too many requests');
    assert.equal(await apiErrorMessage(answer({}, 500)), 'HTTP 500');
  });
});
