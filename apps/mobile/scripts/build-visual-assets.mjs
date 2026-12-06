/**
 * Draws the web app's emblem and line icons into small PNG files for the phone app, so the phone can
 * show the same artwork without react-native-svg (which cost +227,700 B of bundle, see
 * src/icons/glyphs.ts). PNGs are assets, not JavaScript: they add nothing to the Hermes bundle.
 *
 * Run from apps/mobile after changing the icon list below or the web emblem:
 *   npx tsx scripts/build-visual-assets.mjs
 * Needs apps/web/node_modules (sharp and lucide-react). Output is committed:
 *   assets/icons/<name>.png   white strokes on transparent, tinted at runtime with `tintColor`
 *   assets/brand/emblem-*.png the primary emblem for light and dark surfaces
 *   src/icons/images.ts       the generated `require` map
 */
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, writeFileSync, readdirSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const mobile = resolve(here, '..');
const web = resolve(mobile, '..', 'web');
const requireFromWeb = createRequire(join(web, 'package.json'));
const sharp = requireFromWeb('sharp');

/** Icon key on the phone -> lucide icon file name (the same icons the web uses). */
export const ICONS = {
  // modules (web: shell/icons/moduleIcons.ts)
  kadi: 'file-text',
  billnyay: 'receipt-text',
  daavisetu: 'clipboard-check',
  bimanyay: 'shield-check',
  schemesetu: 'landmark',
  dawacheck: 'pill',
  // actions (web: shell/icons/actionIcons.ts)
  upload: 'upload',
  add: 'plus',
  delete: 'trash-2',
  download: 'download',
  next: 'arrow-right',
  search: 'search',
  close: 'x',
  home: 'house',
  workspace: 'layout-dashboard',
  reviewer: 'stethoscope',
  info: 'info',
  warning: 'triangle-alert',
  error: 'circle-alert',
  success: 'circle-check',
  // phone navigation and chrome
  scan: 'camera',
  cases: 'folder-open',
  tools: 'wrench',
  settings: 'settings',
  offline: 'wifi-off',
  moon: 'moon',
  sun: 'sun',
  language: 'languages',
  account: 'circle-user-round',
  menu: 'menu',
  signout: 'log-out',
  lock: 'lock',
  chevron: 'chevron-right',
  check: 'check',
  // evidence states (web: shell/icons/evidenceIcons.ts)
  verified: 'badge-check',
  provisional: 'hourglass',
  unevaluated: 'circle-dashed',
  'insufficient-evidence': 'file-question-mark',
  'ai-generated': 'sparkles',
  'human-reviewed': 'user-round-check',
  'rule-engine': 'scale',
  'user-provided': 'user-round',
  external: 'book-open',
};

const ICON_PX = 72; // 3x the 24 px design grid
const EMBLEM_PX = 192; // 3x of a 64 px emblem

async function lucideNodes(file) {
  const dir = join(web, 'node_modules', 'lucide-react', 'dist', 'esm', 'icons');
  // Some icons are renamed aliases: `export { default } from './other.mjs'`. Follow them.
  let name = file;
  for (let hops = 0; hops < 4; hops++) {
    const source = readFileSync(join(dir, `${name}.mjs`), 'utf8');
    const alias = /export \{ default \} from '\.\/([^']+)\.mjs'/.exec(source);
    if (!alias) break;
    name = alias[1];
  }
  const mod = await import(pathToFileURL(join(dir, `${name}.mjs`)).href);
  if (!mod.__iconData) throw new Error(`lucide icon "${file}" has no icon data`);
  return mod.__iconData.node;
}

function iconSvg(nodes) {
  const body = nodes
    .map(([tag, attrs]) => {
      const a = Object.entries(attrs)
        .filter(([k]) => k !== 'key')
        .map(([k, v]) => `${k}="${v}"`)
        .join(' ');
      return `<${tag} ${a}/>`;
    })
    .join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${ICON_PX}" height="${ICON_PX}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
}

/** Renders at the SVG's own width and height (density 72 = 1 px per unit), then packs it small. */
async function png(svg) {
  return sharp(Buffer.from(svg), { density: 72 }).png({ compressionLevel: 9, palette: true, quality: 100, effort: 10 }).toBuffer();
}

async function main() {
  const iconDir = join(mobile, 'assets', 'icons');
  const brandDir = join(mobile, 'assets', 'brand');
  mkdirSync(iconDir, { recursive: true });
  mkdirSync(brandDir, { recursive: true });
  for (const f of readdirSync(iconDir)) rmSync(join(iconDir, f));

  let bytes = 0;
  for (const [key, file] of Object.entries(ICONS)) {
    const buf = await png(iconSvg(await lucideNodes(file)));
    writeFileSync(join(iconDir, `${key}.png`), buf);
    bytes += buf.length;
  }

  const geometry = await import(pathToFileURL(join(web, 'app', 'components', 'brand', 'geometry.ts')).href);
  for (const tone of ['light', 'dark']) {
    const svg = geometry
      .emblemSvg(tone, { title: 'ArogyaRakshak' })
      .replace('<svg ', `<svg width="${EMBLEM_PX}" height="${EMBLEM_PX}" `);
    const buf = await png(svg);
    writeFileSync(join(brandDir, `emblem-${tone}.png`), buf);
    bytes += buf.length;
  }

  const lines = [
    '// Generated by scripts/build-visual-assets.ts. Do not edit by hand; edit the script and run it again.',
    '// White-stroke PNGs: tint them at runtime. See src/components/ui/Icon.tsx.',
    'export const ICON_IMAGES = {',
    ...Object.keys(ICONS).map((k) => `  ${JSON.stringify(k)}: require('../../assets/icons/${k}.png'),`),
    '} as const;',
    '',
    'export type IconImageKey = keyof typeof ICON_IMAGES;',
    '',
    'export const EMBLEM_IMAGES = {',
    "  light: require('../../assets/brand/emblem-light.png'),",
    "  dark: require('../../assets/brand/emblem-dark.png'),",
    '} as const;',
    '',
  ];
  writeFileSync(join(mobile, 'src', 'icons', 'images.ts'), lines.join('\n'));
  console.log(`${Object.keys(ICONS).length} icons and 2 emblems, ${(bytes / 1024).toFixed(1)} KB of PNG`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
