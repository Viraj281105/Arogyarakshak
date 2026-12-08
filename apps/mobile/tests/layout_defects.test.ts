/**
 * Phone layout and contrast defects found on 2026-12-08. These read the source because the Node
 * test runner cannot render React Native; how the screens look still needs a device.
 */
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';

const SRC = join(__dirname, '..', 'src');
const read = (file: string) => readFileSync(join(SRC, file), 'utf8');
const screens = readdirSync(SRC, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.tsx'));

test('side-by-side inputs can shrink instead of overflowing a narrow phone', () => {
  assert.match(read('screens/BimaNyayScreen.tsx'), /halfInput: \{[^}]*minWidth: 0/);
});

test('audit totals wrap to a new row instead of being cut off', () => {
  const source = read('screens/billnyay/AuditResultsCard.tsx');
  assert.match(source, /statsRow: \{[^}]*flexWrap: 'wrap'/);
  assert.doesNotMatch(source, /numberOfLines=\{1\}/);
});

test('status colours come from the theme, which is contrast-checked in both modes', () => {
  for (const file of screens) {
    assert.doesNotMatch(read(file), /#22c55e|rgba\(255,255,255,0\.(08|1)\)/, file);
  }
});

test('no message carries a text glyph that duplicates its icon or is read out by a screen reader', () => {
  assert.doesNotMatch(read('translations/strings.ts'), /ⓘ/);
  assert.doesNotMatch(read('screens/camera/PermissionGate.tsx'), /📷/u);
});

test('no label or message starts with an emoji (screen readers read it out)', () => {
  const files = ['translations/strings.ts', 'translations/ui.ts', 'components/AgentStreamVisualizer.tsx', 'components/OfflineBanner.tsx'];
  for (const file of files) assert.doesNotMatch(read(file), /\p{Extended_Pictographic}/u, file);
});

test('the header wordmark is sized to show the whole app name beside three buttons', () => {
  assert.match(read('components/Header.tsx'), /<Wordmark size=\{32\}/);
});
