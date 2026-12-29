import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

// The search in the Maharashtra list of treatments (ADR-073): a search, never an answer.
const DIR = join(process.cwd(), 'app', 'components', 'modules');
const src = readFileSync(join(DIR, 'schemesetu', 'TreatmentSearch.tsx'), 'utf8');

describe('SchemeSetu treatment search', () => {
  it('says beside the entries that an entry is not an approval, before the first entry', () => {
    const notice = src.indexOf('An entry is not an approval');
    assert.ok(notice > 0 && notice < src.indexOf('found.entries.map'));
  });

  it('never reads an empty result as "not covered"', () => {
    assert.match(src, /It may be in the list under another name/);
    assert.doesNotMatch(src.replace(/\/\*[\s\S]*?\*\//g, ''), /is covered|is not covered|you qualify|eligible/i);
  });

  it('sends the text in the body and keeps it nowhere', () => {
    assert.match(src, /execute\("\/api\/v1\/schemesetu\/treatment-search", \{ body: \{ text: typed \} \}\)/);
    assert.doesNotMatch(src, /localStorage|sessionStorage|document\.cookie|indexedDB|URLSearchParams/);
  });

  it('tells which words were changed or not found, which order the list is from, and that it may be old', () => {
    for (const part of ['found.read_as', 'found.not_found', 'found.all_words', 'searched_list.order_date', 'searched_list.link', 'a newer order may exist']) assert.ok(src.includes(part), part);
  });

  it('marks what only a government hospital gives, and reads the printed names out in English', () => {
    assert.match(src, /e\.government_only && /);
    assert.match(src, /<strong lang="en">\{e\.procedure\}/);
  });

  it('loads on demand', () => {
    assert.match(readFileSync(join(DIR, 'SchemeSetuView.tsx'), 'utf8'), /dynamic\(\(\) => import\("\.\/schemesetu\/TreatmentSearch"\)/);
  });
});
