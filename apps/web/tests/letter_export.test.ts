import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { letterFile, printableLetter, withName } from '../app/lib/letterExport';
import { uploadCopy } from '../app/lib/uploadCopy';
import { viewSource } from './viewSource';

const LETTER = { en: '[POLICYHOLDER NAME]', hi: '[पॉलिसीधारक का नाम]', mr: '[पॉलिसीधारकाचे नाव]' };

describe('A dispute letter can leave the app (audit 2026-12-19, D12)', () => {
  for (const [lang, mark] of Object.entries(LETTER)) {
    it(`${lang}: the name replaces the placeholder everywhere`, () => {
      assert.equal(withName(`a ${mark}\nb ${mark}`, '  Asha Rao '), 'a Asha Rao\nb Asha Rao');
    });
  }

  it('without a name the placeholder stays, so nobody sends an unsigned letter unknowingly', () => {
    assert.equal(withName('x [POLICYHOLDER NAME]', '  '), 'x [POLICYHOLDER NAME]');
  });

  it('a name with a dollar sign is taken literally', () => {
    assert.equal(withName('[POLICYHOLDER NAME]', "A$&B"), 'A$&B');
  });

  it('the file is named by step and opens as UTF-8 in Windows', async () => {
    const { blob, filename } = letterFile('ombudsman', 'नमस्ते');
    assert.equal(filename, 'letter-3-ombudsman.txt');
    assert.deepEqual([...new Uint8Array(await blob.arrayBuffer()).slice(0, 3)], [0xef, 0xbb, 0xbf]);
  });

  it('the printed page cannot run anything the letter contains', () => {
    const html = printableLetter('<script>x</script> & "q"', 'hi');
    assert.ok(!html.includes('<script>'));
    assert.ok(html.includes('&lt;script&gt;'));
    assert.match(html, /<html lang="hi">/);
  });
});

describe('The dispute belongs to the open case', () => {
  const view = viewSource('BimaNyayView');
  it('the deadlines are sent with the case, so the claim pack has them', () => {
    const call = view.slice(view.indexOf('/api/v1/bimanyay/timeline'));
    assert.match(call.slice(0, 200), /case_id=\$\{encodeURIComponent\(caseId\)\}/);
    assert.match(call.slice(0, 200), /headers: caseAuthHeaders\(caseToken\)/);
  });
});

describe('Consent says what really happens', () => {
  for (const lang of ['en', 'hi', 'mr'] as const) {
    it(`${lang}: names Groq and the 90 days, and does not promise zero retention`, () => {
      const text = uploadCopy[lang].consentText;
      assert.match(text, /Groq/);
      assert.match(text, /90/);
      assert.doesNotMatch(text, /Zero-Retention|शून्य/);
    });
  }
  it('the country is named', () => {
    assert.match(uploadCopy.en.consentText, /United States/);
    assert.match(uploadCopy.hi.consentText, /अमेरिका/);
    assert.match(uploadCopy.mr.consentText, /अमेरिके/);
  });
});

describe('Nothing claims to be an official form', () => {
  for (const file of ['app/components/modules/DaaviSetuView.tsx', 'app/components/public/copy/modules.ts', 'app/translations.ts', 'app/components/workspace/CaseDesk.tsx']) {
    it(file, () => assert.doesNotMatch(readFileSync(join(process.cwd(), file), 'utf-8'), /Annexure-B/));
  }
});

describe('A discarded AI draft is explained', () => {
  it('the card says so', () => {
    const card = readFileSync(join(process.cwd(), 'app/components/modules/billnyay/AppealLetterCard.tsx'), 'utf-8');
    assert.match(card, /appealData\.ai_draft_blocked/);
  });
});

describe('Emergency line', () => {
  it('is fixed text above the upload, not something a rule has to detect', () => {
    const up = readFileSync(join(process.cwd(), 'app/components/DocumentUploader.tsx'), 'utf-8');
    assert.match(up, /Call 108 or 112/);
  });
});
