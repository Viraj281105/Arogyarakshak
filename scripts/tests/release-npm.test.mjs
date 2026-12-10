import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";

import { NPM_PACKAGES, addJsExtensions, buildPackage } from "../release/build-npm.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const TSC = join(root, "node_modules", "typescript", "bin", "tsc");
const manifest = (p) => JSON.parse(readFileSync(join(root, "packages", p, "package.json"), "utf8"));

test("relative imports get the .js extension Node's ES loader needs", () => {
  assert.equal(addJsExtensions('export * from "./common";'), 'export * from "./common.js";');
  assert.equal(addJsExtensions('import { a } from "../x/y";'), 'import { a } from "../x/y.js";');
  assert.equal(addJsExtensions('const m = import("./lazy");'), 'const m = import("./lazy.js");');
  // Already complete, or not relative: unchanged.
  for (const s of ['from "./a.js";', 'from "./t.json";', 'from "node:fs";', 'from "react";']) {
    assert.equal(addJsExtensions(s), s);
  }
});

for (const p of NPM_PACKAGES) {
  test(`@arogyarakshak/${p}: manifest is publishable`, () => {
    const m = manifest(p);
    assert.equal(m.name, `@arogyarakshak/${p}`);
    assert.equal(m.license, "AGPL-3.0-only");
    assert.equal(m.type, "module");
    assert.deepEqual(m.files, ["dist", "README.md", "LICENSE"]);
    assert.equal(m.publishConfig.access, "public");
    assert.equal(m.publishConfig.provenance, true);
    assert.equal(m.repository.directory, `packages/${p}`);
    assert.ok(!m.private, "a private package cannot be published");
    assert.ok(!m.dependencies, "the packages have no runtime dependencies; keep it that way or declare them");
    assert.equal(readFileSync(join(root, "packages", p, "LICENSE"), "utf8"), readFileSync(join(root, "LICENSE"), "utf8"));
    assert.ok(existsSync(join(root, "packages", p, "README.md")));
  });

  test(`@arogyarakshak/${p}: builds, loads in Node, and every export target exists`, async () => {
    const out = mkdtempSync(join(tmpdir(), `npm-${p}-`));
    try {
      const files = await buildPackage(p, { outDir: out });
      assert.ok(files.includes("index.js") && files.includes("index.d.ts"), files.join(", "));
      const mod = await import(pathToFileURL(join(out, "index.js")).href);
      assert.ok(Object.keys(mod).length > 0);
      for (const target of Object.values(manifest(p).exports).flatMap((e) => (typeof e === "string" ? [e] : Object.values(e)))) {
        assert.ok(files.includes(target.replace(/^\.\/dist\//, "")), `${target} is exported but not built`);
      }
    } finally {
      rmSync(out, { recursive: true, force: true });
    }
  });
}

test("an outside TypeScript project can import all three (NodeNext resolution)", async () => {
  const dir = mkdtempSync(join(tmpdir(), "npm-consumer-"));
  try {
    for (const p of NPM_PACKAGES) {
      const pkg = join(dir, "node_modules", "@arogyarakshak", p);
      mkdirSync(pkg, { recursive: true });
      await buildPackage(p, { outDir: join(pkg, "dist") });
      cpSync(join(root, "packages", p, "package.json"), join(pkg, "package.json"));
    }
    writeFileSync(join(dir, "package.json"), JSON.stringify({ type: "module" }));
    writeFileSync(
      join(dir, "consumer.ts"),
      [
        'import { createClient, isApiError, type ApiError } from "@arogyarakshak/api-client";',
        'import { accountPaths } from "@arogyarakshak/api-client/accounts";',
        'import { LANGUAGES } from "@arogyarakshak/i18n";',
        'import { colors } from "@arogyarakshak/design-tokens";',
        'const api = createClient({ baseUrl: "https://example.org" });',
        "const e: ApiError | null = null;",
        "export const used = [api, isApiError(e), accountPaths, LANGUAGES, colors.dark.bgBase];",
      ].join("\n"),
    );
    const r = spawnSync(
      process.execPath,
      [TSC, "--noEmit", "--strict", "--module", "nodenext", "--moduleResolution", "nodenext", "--target", "es2022", "--lib", "es2022,dom", join(dir, "consumer.ts")],
      { encoding: "utf8", cwd: dir },
    );
    assert.equal(r.status, 0, r.stdout + r.stderr);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("npm pack publishes only dist, README, LICENSE and package.json", async () => {
  for (const p of NPM_PACKAGES) {
    await buildPackage(p);
    const r = spawnSync(process.platform === "win32" ? "npm.cmd" : "npm", ["pack", "--dry-run", "--json", "--ignore-scripts"], {
      cwd: join(root, "packages", p),
      encoding: "utf8",
      shell: process.platform === "win32",
    });
    assert.equal(r.status, 0, r.stderr);
    const files = JSON.parse(r.stdout)[0].files.map((f) => f.path);
    const unexpected = files.filter((f) => !/^(dist\/|README\.md$|LICENSE$|package\.json$)/.test(f));
    assert.deepEqual(unexpected, [], `${p} would publish ${unexpected.join(", ")}`);
  }
});
