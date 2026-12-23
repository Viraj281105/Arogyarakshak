import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { AuditResults } from '../app/components/modules/billnyay/AuditResults';
import { HospitalDetails } from '../app/components/modules/billnyay/HospitalDetails';
import { composeAudit } from '../app/components/modules/billnyay/AuditResults';
import type { AuditResultItem } from '../app/components/modules/billnyay/types';

const line = (p: Partial<AuditResultItem>): AuditResultItem => ({
  item_name: 'x', charged: 0, cghs_benchmark: null, deviation_percentage: 0, is_deviation: false,
  benchmarked: false, status: 'not_benchmarked', ...p,
});

describe('BillNyay audit composition chart', () => {
  it('splits each rupee by line status and never counts an unmatched line as compared', () => {
    const c = composeAudit([
      line({ charged: 1800, cghs_benchmark: 700, benchmarked: true, status: 'overcharged', is_deviation: true }),
      line({ charged: 13500, cghs_benchmark: 13500, benchmarked: true, status: 'within_benchmark' }),
      line({ charged: 4500, cghs_benchmark: 0, benchmarked: true, status: 'bundled', is_deviation: true }),
      line({ charged: 500 }),
      // matched a row but could not be compared (no unit count): not compared, not fair
      line({ charged: 2000, cghs_benchmark: null, benchmarked: false, status: 'not_benchmarked' }),
    ]);
    assert.deepStrictEqual(c, { within: 14200, above: 1100, bundled: 4500, notCompared: 2500 });
  });

  it('a line billed below its reference does not offset another line', () => {
    const c = composeAudit([
      line({ charged: 100, cghs_benchmark: 500, benchmarked: true, status: 'within_benchmark' }),
      line({ charged: 900, cghs_benchmark: 400, benchmarked: true, status: 'overcharged', is_deviation: true }),
    ]);
    assert.strictEqual(c.above, 500);
    assert.strictEqual(c.within, 500);
  });
});

describe('a bill line that could mean several CGHS rows', () => {
  const rows = [
    { code: 'RI089', name: 'MRI Head without contrast', rate: 2750, unit: 'per service' },
    { code: 'RI090', name: 'MRI Head with contrast', rate: 4500, unit: 'per service' },
  ];
  const show = (p: Partial<AuditResultItem>, onChoose: (() => Promise<void>) | undefined = async () => {}) =>
    renderToString(
      createElement(AuditResults, {
        currentLang: 'en',
        onChoose,
        audit: {
          case_id: 'c', total_charged: 9000, total_benchmark: 0, benchmarked_charged: 0, potential_savings: 0, deviations_count: 0,
          benchmarked_count: 0, unmatched_count: 1, unmatched_amount: 9000,
          audit_items: [line({ item_name: 'MRI Brain', charged: 9000, line_id: 'e1', candidates: rows, choice: null, ...p })],
        },
      }),
    ).replace(/<!-- -->/g, '');

  it('shows every row with its code and rate, and a way to say none fits', () => {
    const html = show({});
    for (const text of ['RI089', '₹2,750', 'RI090', '₹4,500', 'None of these fits', '1 line(s) could mean more than one CGHS row']) assert.ok(html.includes(text), text);
    assert.ok(!html.includes('aria-pressed="true"') && !html.includes('Remove my answer'));
  });

  it('marks the saved answer and lets the person take it back', () => {
    const html = show({ choice: 'RI090', cghs_row: rows[1], benchmarked: true, cghs_benchmark: 4500, status: 'overcharged', is_deviation: true });
    assert.strictEqual(html.match(/aria-pressed="true"/g)?.length, 1);
    assert.ok(html.includes('You chose this row') && html.includes('Remove my answer') && html.includes('CGHS row RI090: MRI Head with contrast'));
    assert.ok(!html.includes('could mean more than one'));
  });

  it('asks nothing when the line has no rows to choose from', () => {
    assert.ok(!show({ candidates: [] }).includes('Choose the CGHS row'));
  });
});

describe('a bill line whose rate needs a count', () => {
  const show = (p: Partial<AuditResultItem>, currentLang: 'en' | 'hi' = 'en') =>
    renderToString(
      createElement(AuditResults, {
        currentLang,
        onCount: async () => {},
        audit: {
          case_id: 'c', total_charged: 1500, total_benchmark: 0, benchmarked_charged: 0, potential_savings: 0, deviations_count: 0,
          benchmarked_count: 0, unmatched_count: 1, unmatched_amount: 1500,
          audit_items: [line({ item_name: 'Doctor Consultation', charged: 1500, line_id: 'e1', count: { unit: 'visit', most: 999, answer: null }, ...p })],
        },
      }),
    ).replace(/<!-- -->/g, '');

  it('asks in the unit of the rate, with a label tied to the box', () => {
    const html = show({});
    const id = html.match(/<label for="([^"]+)">How many visits does this line cover\?/)?.[1];
    assert.ok(id && html.includes(`<input id="${id}"`), html);
    assert.ok(html.includes('so it is not compared yet') && html.includes('days or visits: 1.') && !html.includes('Remove the number'));
  });

  it('shows the saved number as the person\'s own and lets them remove it', () => {
    const html = show({ count: { unit: 'visit', most: 999, answer: 3 }, benchmarked: true, cghs_benchmark: 1050, status: 'overcharged', is_deviation: true });
    assert.ok(html.includes('value="3"') && html.includes('You gave this number. It is not stated on the bill.') && html.includes('Remove the number'));
    assert.ok(!html.includes('days or visits: 1.'));
  });

  it('asks nothing when the bill states the count or the rate is for one service', () => {
    assert.ok(!show({ count: null }).includes('does this line cover'));
  });
});

describe('whose CGHS rates the bill was compared with', () => {
  const show = (hospital: object, onHospital: (() => Promise<void>) | undefined = async () => {}, currentLang: 'en' | 'hi' = 'en') =>
    renderToString(
      createElement(AuditResults, {
        currentLang,
        onHospital,
        audit: {
          case_id: 'c', total_charged: 100, total_benchmark: 0, benchmarked_charged: 0, potential_savings: 0, deviations_count: 0,
          benchmarked_count: 0, unmatched_count: 0, unmatched_amount: 0, audit_items: [line({ charged: 100 })],
          hospital: { city: null, tier: 'I', accreditation: null, ward: null, ...hospital },
        },
      }),
    ).replace(/<!-- -->/g, '').replace(/&#x27;/g, "'");

  it('says what is only assumed and asks the three questions, each with a way to say I do not know', () => {
    const html = show({});
    for (const text of ['Tier I) are assumed', 'NABH-accredited hospital is assumed', 'semi-private ward is assumed', 'Where is the hospital?', 'Which ward was it?', 'Allahabad (Prayagraj)']) assert.ok(html.includes(text), text);
    assert.strictEqual(html.match(/I don't know/g)?.length, 3);
    assert.match(html, /do not cap what a private hospital may charge/);
  });

  it('names the answers in use and no longer calls them assumed', () => {
    const html = show({ city: 'Nashik', tier: 'II', accreditation: 'NOT_ACCREDITED', ward: 'PRIVATE' });
    assert.ok(html.includes('Nashik: rates for Tier II cities') && html.includes('5% is added'));
    assert.ok(!html.includes('assumed'));
  });

  it('says why nothing is taken off for a general ward', () => assert.match(show({ ward: 'GENERAL' }), /so nothing was taken off/));

  it('shows whose rates were used without the questions where answers cannot be saved', () => {
    const html = renderToString(createElement(HospitalDetails, { hospital: { tier: 'I' } }));
    assert.ok(html.includes('Which CGHS rates were used') && !html.includes('<form'));
  });
});
