import { describe, test } from 'node:test';
import assert from 'node:assert';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { publicCopy } from '../app/components/public/publicCopy';
import { indexFromHash, nextTabIndex } from '../app/components/landing/tabState';
import { ILLUSTRATIVE_LINES } from '../app/lib/illustrativeBill';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import { MODULE_ORDER } from '../app/shell/nav';

// The picture-led home page (docs/superpowers/specs/2026-12-26-one-page-visual-site-design.md):
// little text, one story told once, and none of the honest statements lost on the way.
const appDir = join(__dirname, '..', 'app');
const landingDir = join(appDir, 'components', 'landing');
const read = (...p: string[]) => readFileSync(join(appDir, ...p), 'utf8');
const isClient = (src: string) => /^\s*["']use client["']/.test(src);
const words = (s: string) => s.trim().split(/\s+/).filter(Boolean).length;
const strings = (v: unknown): string[] =>
  typeof v === 'string' ? [v] : v && typeof v === 'object' ? Object.values(v).flatMap(strings) : [];

const en = publicCopy();
const home = en.landing;

describe('home page story', () => {
  test('follows one letter through four scenes', () => {
    assert.deepEqual(home.story.scenes.map((s) => s.id), ['upload', 'read', 'check', 'act']);
  });

  test('every scene has a short caption and says what is kept', () => {
    for (const s of home.story.scenes) {
      assert.ok(words(s.title) <= 12, `${s.id}: "${s.title}" is longer than 12 words`);
      assert.ok(s.kept.length > 0, `${s.id} must say what is kept`);
    }
  });

  test('the reading scene shows the transfer to Groq and what it depends on', () => {
    const art = home.story.read;
    assert.match(art.groq, /Groq/);
    assert.match(art.groq, /United States/);
    assert.match(art.groqWhen, /consent/i);
    assert.match(art.fileGone, /discarded/i);
  });

  test('the checking scene shows all three outcomes, not only the good one', () => {
    assert.equal(home.story.check.outcomes.length, 3);
    assert.match(home.story.check.outcomes.join(' | '), /ground.*\|.*more.*\|.*not cover/i);
  });

  test('dates and years in the story are those of the published BimaNyay example', () => {
    const published = JSON.stringify(en.modules.bimanyay.example);
    const dates = strings(home.story).flatMap((s) => s.match(/\d{1,2} [A-Z][a-z]+ \d{4}/g) ?? []);
    assert.ok(dates.length >= 3, 'the story shows the three deadlines');
    for (const d of dates) assert.ok(published.includes(d), `${d} is not in the published example`);
  });
});

describe('home page papers', () => {
  const items = home.papers.items;

  test('one paper for each check, the rejection letter first', () => {
    assert.equal(items[0].id, 'bimanyay');
    assert.deepEqual([...items.map((p) => p.id)].sort(), [...MODULE_ORDER].sort());
  });

  test('each paper repeats a limitation its check already publishes, word for word', () => {
    for (const p of items) assert.ok(en.modules[p.id].limitations.includes(p.limit), `${p.id}: "${p.limit}"`);
  });

  test('every amount shown is in that check\'s published example', () => {
    for (const id of ['daavisetu', 'dawacheck', 'schemesetu'] as const) {
      const published = JSON.stringify(en.modules[id].example);
      for (const amount of strings(home.papers[id]).flatMap((s) => s.match(/₹[\d,.]*\d/g) ?? [])) {
        assert.ok(published.includes(amount), `${id}: ${amount} is not in the published example`);
      }
    }
  });

  test('the items on the made-up bill are translated too', () => {
    for (const l of ILLUSTRATIVE_LINES) for (const d of [hi, mr]) assert.match(d[l.label] ?? '', /[ऀ-ॿ]/, l.label);
  });

  test('"not compared" stays an outcome of the bill picture', () => {
    assert.match(read('components', 'landing', 'papers', 'BillPaper.tsx'), /not_benchmarked: msg\("Not compared"\)/);
  });
});

describe('home page honesty and length', () => {
  test('the opening says it does not decide the claim or promise a result', () => {
    assert.match(home.lede, /does not decide your claim or promise any result/);
  });

  test('every worked picture is labelled as a made-up example', () => {
    for (const f of ['LandingHero.tsx', 'HomeStory.tsx', 'PaperPictures.tsx']) {
      assert.match(read('components', 'landing', f), /common\.synthetic/, f);
    }
  });

  test('the text a visitor meets first stays under 350 words', () => {
    const { story, papers } = home;
    const first = papers.items[0];
    const visible = [
      home.eyebrow, home.headlineLead, home.headlineEmphasis, home.lede, home.primaryCta.label, home.secondaryCta.label,
      ...strings(home.assurances), ...strings(home.hero),
      story.heading, story.lede, ...story.scenes.map((s) => s.verb), story.scenes[0].title, story.scenes[0].kept, ...strings(story.upload),
      papers.heading, ...papers.items.map((p) => `${p.paper} ${en.modules[p.id].name}`), first.title, first.limit, ...strings(papers.bimanyay),
      home.faq.heading, ...home.faq.ids.map((id) => en.faq.find((f) => f.id === id)?.question ?? ''),
      ...strings(home.finalCta),
    ];
    const n = visible.reduce((sum, s) => sum + words(s), 0);
    assert.ok(n <= 350, `${n} words`);
  });

  test('the story is told once: the older landing sections are gone', () => {
    for (const f of ['CaseJourney.tsx', 'WorkedExample.tsx', 'ModuleOverview.tsx', 'LandingSections.tsx', 'HeroIllustration.tsx']) {
      assert.ok(!existsSync(join(landingDir, f)), `${f} is still there`);
    }
  });

  test('what left the home page is still published: reference counts and languages are on the help page', () => {
    const help = read('components', 'public', 'help', 'HelpSources.tsx');
    assert.match(help, /<ReferenceCoverage \/>/);
    assert.match(help, /h\.languages\.items/);
    assert.equal(en.help.languages.items.length, 4);
  });
});

describe('picture tabs', () => {
  test('an address hash picks its tab; anything else picks none', () => {
    const ids = ['bimanyay', 'billnyay'];
    assert.equal(indexFromHash('#paper-billnyay', 'paper', ids), 1);
    assert.equal(indexFromHash('#paper-nope', 'paper', ids), -1);
    assert.equal(indexFromHash('#scene-billnyay', 'paper', ids), -1);
    assert.equal(indexFromHash('', 'paper', ids), -1);
  });

  test('arrow keys move and wrap, Home and End jump, other keys do nothing', () => {
    assert.equal(nextTabIndex('ArrowRight', 3, 4), 0);
    assert.equal(nextTabIndex('ArrowLeft', 0, 4), 3);
    assert.equal(nextTabIndex('Home', 2, 4), 0);
    assert.equal(nextTabIndex('End', 0, 4), 3);
    assert.equal(nextTabIndex('a', 0, 4), null);
  });

  test('only the tabs and the demo frame ship browser code', () => {
    const files = readdirSync(landingDir, { recursive: true }).map(String).filter((f) => f.endsWith('.tsx'));
    const client = files.filter((f) => isClient(readFileSync(join(landingDir, f), 'utf8')));
    assert.deepEqual(client.sort(), ['LandingPage.tsx', 'PictureTabs.tsx']);
  });
});

describe('pictures.css and home.css', () => {
  const css = () => ['home.css', 'pictures.css'].map((f) => read('components', 'landing', f)).join('\n').replace(/\/\*[\s\S]*?\*\//g, '');

  test('uses design tokens only: no hex, rgb() or hsl() colours', () => {
    assert.ok(!/#[0-9a-fA-F]{3,8}\b/.test(css()), 'hex colour');
    assert.ok(!/\b(rgba?|hsla?)\(/.test(css()), 'rgb/hsl colour');
  });

  test('every var() is defined in tokens.css, public.css or these sheets', () => {
    const declared = (s: string) => [...s.matchAll(/(^|[;{\s])(--[\w-]+)\s*:/g)].map((m) => m[2]);
    const defined = new Set([...declared(read('generated', 'tokens.css')), ...declared(read('components', 'public', 'public.css')), ...declared(css()), '--i', '--at', '--to']);
    const used = [...new Set([...css().matchAll(/var\(\s*(--[\w-]+)/g)].map((m) => m[1]))];
    assert.deepEqual(used.filter((v) => !defined.has(v)), []);
  });

  test('motion exists only where the visitor accepts it, in the system and in the app setting', () => {
    const guard = css().indexOf('@media (prefers-reduced-motion: no-preference)');
    assert.ok(guard > 0);
    assert.ok(!/animation|@keyframes|transition/.test(css().slice(0, guard)), 'motion outside the guard');
    assert.match(css().slice(guard), /:root:not\(\[data-motion="reduce"\]\)/);
  });
});
