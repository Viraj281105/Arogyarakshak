import { describe, test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { EXPIRING_SOON_DAYS, caseDays, shownCases } from '../app/components/workspace/caseDays';
import { deskCopy } from '../app/components/workspace/deskCopy';

// My cases (docs/superpowers/specs/2026-12-26-one-page-visual-site-design.md, section 8): the
// person's cases come first, a new case starts from the same five papers as the home page.
const appDir = join(__dirname, '..', 'app');
const read = (...p: string[]) => readFileSync(join(appDir, ...p), 'utf8');
const NOW = Date.parse('2026-12-26T12:00:00Z');
const day = (n: number) => new Date(NOW + n * 86_400_000).toISOString();

describe('days left of a case', () => {
  test('a new case has all its days', () => {
    assert.deepEqual(caseDays(day(0), day(90), NOW), { left: 90, share: 1, soon: false });
  });

  test('the share is measured against the case\'s own period, not a fixed 90 days', () => {
    assert.deepEqual(caseDays(day(-15), day(15), NOW), { left: 15, share: 0.5, soon: false });
  });

  test('a part of a day counts as a day, so the last day is 1 and never 0', () => {
    assert.equal(caseDays(day(-89), day(0.2), NOW)?.left, 1);
  });

  test('a case past its date shows 0, not a negative number', () => {
    assert.deepEqual(caseDays(day(-91), day(-1), NOW), { left: 0, share: 0, soon: true });
  });

  test('it is marked as ending soon from two weeks before', () => {
    assert.equal(EXPIRING_SOON_DAYS, 14);
    assert.equal(caseDays(day(-76), day(14), NOW)?.soon, true);
    assert.equal(caseDays(day(-75), day(15), NOW)?.soon, false);
  });

  test('server times without a zone are UTC', () => {
    assert.equal(caseDays('2026-12-26T12:00:00', '2027-03-26T12:00:00', NOW)?.left, 90);
  });

  test('without both dates there is no ring: nothing is guessed', () => {
    for (const [a, b] of [[null, day(5)], [day(0), null], [undefined, undefined], ['x', day(5)], [day(5), day(5)]] as const) {
      assert.equal(caseDays(a, b, NOW), null);
    }
  });
});

describe('which cases are listed first', () => {
  const make = (n: number, left = 60) => Array.from({ length: n }, (_, i) => ({ id: `c${i}`, created_at: day(left - 90), expires_at: day(left) }));

  test('up to six cases are all shown', () => {
    assert.equal(shownCases(make(6), NOW, false).length, 6);
  });

  test('more than six are shortened until the person asks for all', () => {
    assert.equal(shownCases(make(9), NOW, false).length, 6);
    assert.equal(shownCases(make(9), NOW, true).length, 9);
  });

  test('a case that ends soon is never hidden', () => {
    const cases = [...make(8), { id: 'old', created_at: day(-85), expires_at: day(5) }];
    assert.deepEqual(shownCases(cases, NOW, false).map((c) => c.id), ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'old']);
  });
});

describe('the case desk', () => {
  const desk = read('components', 'workspace', 'CaseDesk.tsx');
  const list = read('components', 'workspace', 'OwnedCases.tsx');
  const page = read('app', 'page.tsx');

  test('cases come before the start of a new one', () => {
    const cases = desk.indexOf('id="ws-cases-title"');
    const start = desk.indexOf('id="intake-dropzone"');
    assert.ok(cases > 0 && start > cases);
  });

  test('a new case starts from the same pictures as the home page, drawn on the server', () => {
    for (const src of [page, read('components', 'landing', 'HomePapers.tsx')]) {
      assert.match(src, /<PaperLabel\s/);
      assert.match(src, /<PaperFigure\s/);
    }
    assert.ok(!/["']use client["']/.test(read('components', 'landing', 'PaperPictures.tsx')));
    assert.match(desk, /<PictureTabs/);
  });

  test('the old tool grid is gone', () => {
    assert.ok(!/ws-shortcut|SHORTCUT_BLURB/.test(desk + read('components', 'workspace', 'workspace.css')));
  });

  test('each case shows its days left in words beside the ring, and when it is erased', () => {
    assert.match(list, /<DaysRing /);
    assert.match(list, /c\.desk\.expires/);
    const ring = read('components', 'workspace', 'DaysRing.tsx');
    assert.match(ring, /aria-hidden="true"/);
    assert.match(ring, /<strong>\{text\}<\/strong> <span>\{label\}<\/span>/);
  });

  test('no progress of a case is claimed: the list does not know it', () => {
    assert.ok(!/progress|<Steps|StepWizard/i.test(list));
  });

  test('only papers a check can read ask for a file; the others say that none is needed', () => {
    for (const lang of ['en', 'hi', 'mr'] as const) {
      const { withoutFile } = deskCopy[lang].desk;
      assert.deepEqual(Object.keys(withoutFile).sort(), ['bimanyay', 'dawacheck', 'schemesetu']);
    }
    // Eligibility comes from answers only, so no upload box is offered beside it.
    assert.match(desk, /hidden=\{paper === "schemesetu"\}/);
  });

  test('the upload keeps its consent box, retention note and emergency line', () => {
    const up = read('components', 'DocumentUploader.tsx');
    assert.match(up, /t\.upload\.consentText/);
    assert.match(up, /t\.upload\.zeroRetentionNotice/);
    assert.match(up, /Call 108 or 112/);
  });

  test('the shared pictures have their own sheet, loaded by both pages', () => {
    assert.ok(existsSync(join(appDir, 'components', 'landing', 'pictures.css')));
    for (const src of [page, read('page.tsx')]) assert.match(src, /landing\/pictures\.css/);
    assert.ok(!/home\.css/.test(page), 'the desk must not load the home page sheet');
  });
});
