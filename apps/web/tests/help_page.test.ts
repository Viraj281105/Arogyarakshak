import { describe, test } from 'node:test';
import assert from 'node:assert';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { publicCopy } from '../app/components/public/publicCopy';
import { PUBLIC_MODULE_IDS, limitsHref } from '../app/components/public/publicNav';
import { ROUTE_REDIRECTS } from '../next.config';

// The one support page (docs/superpowers/specs/2026-12-26-one-page-visual-site-design.md, section 7).
// Six pages were merged into it, so these tests compare it with what was published before. The BimaNyay limitation and
// sources in the fixture were corrected on 2026-12-27 (ADR-058): more rejections get a ground now. The SchemeSetu ones were
// corrected on 2026-12-29 (ADR-073): the Maharashtra order has been read, and the list of treatments is new.
// The DawaCheck ones were changed on 2026-12-29 (ADR-072): the full price list replaced the 11 products.
const appDir = join(__dirname, '..', 'app');
const read = (...p: string[]) => readFileSync(join(appDir, ...p), 'utf8');
const before = JSON.parse(readFileSync(join(__dirname, 'fixtures', 'published_statements_2026-12-26.json'), 'utf8'));
const c = publicCopy();
const page = read('help', 'page.tsx');
const HELP_DIR = ['components', 'public', 'help'] as const;
const parts = ['HelpAsk', 'HelpPrivacy', 'HelpSources', 'HelpAbout'].map((f) => read(...HELP_DIR, `${f}.tsx`)).join('\n');

describe('nothing published was lost in the merge', () => {
  test('every limitation, control and data destination of the security page is still there, word for word', () => {
    assert.deepEqual(c.security.limits, before.securityLimits);
    assert.deepEqual(c.security.controls, before.controls);
    assert.deepEqual(c.security.flow, before.dataFlow);
  });

  test('every question, guide, deletion route, language note and "what it is not" is still there', () => {
    assert.deepEqual(c.faq.map(({ id, question, answer }) => ({ id, question, answer })), before.questions);
    assert.deepEqual(c.help.guides, before.guides);
    assert.deepEqual(c.help.deletion.items, before.deletion);
    assert.deepEqual(c.help.languages.items, before.languages);
    assert.deepEqual(c.about.isNot.items, before.isNot);
  });

  test('every limitation and source of the six capabilities is still there', () => {
    for (const id of PUBLIC_MODULE_IDS) {
      assert.deepEqual(c.modules[id].limitations, before.moduleLimits[id], id);
      assert.deepEqual(c.modules[id].references, before.moduleReferences[id], id);
    }
  });

  test('the page renders each of those lists', () => {
    for (const list of ['s.limits.map', 's.controls.map', 's.flow.map', 'h.guides.map', 'h.deletion.items.map', 'h.languages.items.map', 'a.isNot.items.map', 'm.limitations.map', 'm.references.map', 'm.example.rows.map', 'PUBLIC_MODULE_IDS.map']) {
      assert.ok(parts.includes(list), `${list} is not rendered`);
    }
    assert.match(parts, /items=\{c\.faq\}/);
    assert.match(parts, /<ReferenceCoverage/);
    assert.match(parts, /<EvidenceLegend/);
    assert.match(parts, /common\.synthetic\b/, 'worked examples are labelled as made up');
  });
});

describe('help and privacy page', () => {
  test('four sections, each reachable from the jump bar', () => {
    assert.deepEqual(c.help.jump.map((j) => j.id), ['ask', 'privacy', 'sources', 'about']);
    for (const j of c.help.jump) assert.match(parts, new RegExp(`id="${j.id}"`), j.id);
    assert.match(page, /c\.help\.jump\.map/);
  });

  test('the limitations are visible, not folded away', () => {
    const src = read(...HELP_DIR, 'HelpPrivacy.tsx');
    const limits = src.indexOf('s.limits.map');
    const opened = src.slice(0, limits).match(/<Row\b/g)?.length ?? 0;
    const closed = src.slice(0, limits).match(/<\/Row>/g)?.length ?? 0;
    assert.ok(limits > 0);
    assert.equal(opened, closed, 'the limits sit inside a closed row');
  });

  test('the data map names Groq, the United States, consent, and how long things are kept', () => {
    const map = c.help.map;
    assert.deepEqual(map.steps.map((s) => s.id), ['device', 'memory', 'database', 'erased']);
    assert.match(map.side.title, /Groq.*United States/);
    assert.match(map.side.body, /consent/i);
    assert.match(map.side.body, /6,000 characters/);
    assert.match(JSON.stringify(map.steps), /90 days/);
    assert.match(JSON.stringify(map.steps), /Not the file/);
  });

  test('a link to one check\'s limits lands inside its closed row, so the row can open', () => {
    assert.equal(limitsHref('billnyay'), '/help#limits-billnyay');
    assert.match(read('components', 'landing', 'PaperPictures.tsx'), /limitsHref\(item\.id\)/);
    assert.match(read(...HELP_DIR, 'HelpSources.tsx'), /id=\{`limits-\$\{id\}`\}/);
    assert.match(page, /<OpenLinkedRow/);
  });
});

describe('old addresses', () => {
  const to = (source: string) => ROUTE_REDIRECTS.find((r) => r.source === source);
  const expected: Record<string, string> = {
    '/platform': '/#papers', '/platform/kadi': '/#story', '/how-it-works': '/#story',
    '/security': '/help#privacy', '/about': '/help#about',
    ...Object.fromEntries(['billnyay', 'daavisetu', 'bimanyay', 'schemesetu', 'dawacheck'].map((id) => [`/platform/${id}`, `/#paper-${id}`])),
  };

  test('each one lands on the part that replaced it, temporarily until the release', () => {
    for (const [source, destination] of Object.entries(expected)) {
      assert.equal(to(source)?.destination, destination, source);
      assert.equal(to(source)?.permanent, false, `${source}: browsers remember permanent redirects`);
    }
  });

  test('the target sections exist', () => {
    assert.match(read('components', 'landing', 'HomeStory.tsx'), /id="story"/);
    assert.match(read('components', 'landing', 'HomePapers.tsx'), /id="papers"/);
    assert.match(read('components', 'landing', 'HomePapers.tsx'), /prefix="paper"/);
  });

  test('the old pages are gone', () => {
    for (const f of ['platform', 'how-it-works', 'security', 'about']) assert.ok(!existsSync(join(appDir, f)), f);
  });
});
