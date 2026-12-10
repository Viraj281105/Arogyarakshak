// Builds the publishable npm packages into packages/<name>/dist (git-ignored).
//
//   node scripts/release/build-npm.mjs                 # all three
//   node scripts/release/build-npm.mjs api-client      # one (also run by `npm pack` / prepack)
//
// The apps keep using the vendored copies (`npm run generate`, ADR-022); this only produces
// what goes to the registry: ES modules Node can load directly, with type definitions.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(here, "..", "..");
const TSC = join(repoRoot, "node_modules", "typescript", "bin", "tsc");
export const NPM_PACKAGES = ["design-tokens", "api-client", "i18n"];

function walk(dir) {
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

/** `from "./x"` -> `from "./x.js"`: Node's ES module loader needs the extension. */
export function addJsExtensions(code) {
  const fix = (spec) => (/\.(m?js|json|css)$/.test(spec) ? spec : `${spec}.js`);
  return code
    .replace(/(\bfrom\s*["'])(\.{1,2}\/[^"']+)(["'])/g, (_, a, s, b) => a + fix(s) + b)
    .replace(/(\bimport\s*\(\s*["'])(\.{1,2}\/[^"']+)(["']\s*\))/g, (_, a, s, b) => a + fix(s) + b)
    .replace(/(\bexport\s*\*\s*from\s*["'])(\.{1,2}\/[^"']+)(["'])/g, (_, a, s, b) => a + fix(s) + b);
}

function tsc(srcFiles, outDir) {
  const r = spawnSync(
    process.execPath,
    [TSC, "--outDir", outDir, "--declaration", "--target", "ES2022", "--module", "ES2022",
      "--moduleResolution", "bundler", "--strict", "--skipLibCheck", "--removeComments", "false",
      "--newLine", "lf", "--rootDir", dirname(srcFiles[0]), ...srcFiles],
    { encoding: "utf8" },
  );
  if (r.status !== 0) throw new Error(`tsc failed:\n${r.stdout}${r.stderr}`);
}

function finish(outDir) {
  for (const f of walk(outDir)) {
    if (f.endsWith(".js") || f.endsWith(".d.ts")) writeFileSync(f, addJsExtensions(readFileSync(f, "utf8")));
  }
}

async function buildDesignTokens(pkgDir, outDir) {
  const { buildCss, buildTs } = await import(pathToFileURL(join(pkgDir, "build.mjs")).href);
  const tokens = JSON.parse(readFileSync(join(pkgDir, "tokens.json"), "utf8"));
  const tmp = mkdtempSync(join(tmpdir(), "tokens-"));
  try {
    writeFileSync(join(tmp, "index.ts"), buildTs(tokens));
    tsc([join(tmp, "index.ts")], outDir);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
  writeFileSync(join(outDir, "tokens.css"), buildCss(tokens));
  cpSync(join(pkgDir, "tokens.json"), join(outDir, "tokens.json"));
}

function buildFromSrc(pkgDir, outDir) {
  const src = join(pkgDir, "src");
  const files = walk(src);
  tsc(files.filter((f) => f.endsWith(".ts") && !f.endsWith(".d.ts")), outDir);
  // tsc does not emit hand-written .d.ts inputs (api-client's generated OpenAPI schema).
  for (const f of files.filter((f) => f.endsWith(".d.ts"))) {
    const target = join(outDir, relative(src, f));
    mkdirSync(dirname(target), { recursive: true });
    cpSync(f, target);
  }
}

/** Builds one package into outDir (default packages/<name>/dist); returns the files written. */
export async function buildPackage(name, { outDir } = {}) {
  if (!NPM_PACKAGES.includes(name)) throw new Error(`unknown npm package: ${name}`);
  const pkgDir = join(repoRoot, "packages", name);
  const out = outDir ?? join(pkgDir, "dist");
  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });
  if (name === "design-tokens") await buildDesignTokens(pkgDir, out);
  else buildFromSrc(pkgDir, out);
  finish(out);
  return walk(out).map((f) => relative(out, f).split("\\").join("/")).sort();
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  if (!existsSync(TSC)) {
    console.error("typescript is missing; run `npm install` at the repository root");
    process.exit(1);
  }
  const names = process.argv.slice(2);
  for (const name of names.length ? names : NPM_PACKAGES) {
    const written = await buildPackage(name);
    console.log(`@arogyarakshak/${name}: ${written.length} files in packages/${name}/dist`);
  }
}
