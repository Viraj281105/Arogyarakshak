import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

import {
  PYTHON_PACKAGES,
  NPM_PACKAGES,
  androidVersionCode,
  checkVersions,
  parseTag,
  pythonVersion,
  readVersions,
  setVersion,
} from "../release/version.mjs";

test("a release tag is v plus a semantic version", () => {
  assert.equal(parseTag("v1.2.3"), "1.2.3");
  assert.equal(parseTag("refs/tags/v1.2.3-rc.1"), "1.2.3-rc.1");
  for (const bad of ["1.2.3", "v1.2", "v1.2.3.4", "v01.2.3", "v1.2.3-", "vx.y.z", "v1.2.3-preview.1"]) {
    assert.throws(() => parseTag(bad), /release tag/, bad);
  }
});

test("pre-releases map to Python's own spelling", () => {
  assert.equal(pythonVersion("1.2.3"), "1.2.3");
  assert.equal(pythonVersion("1.2.3-rc.2"), "1.2.3rc2");
  assert.equal(pythonVersion("1.2.3-beta.1"), "1.2.3b1");
  assert.equal(pythonVersion("1.2.3-alpha.4"), "1.2.3a4");
});

test("the Android version code always grows with the version", () => {
  assert.equal(androidVersionCode("1.2.3"), 1020399);
  assert.equal(androidVersionCode("1.2.3-rc.2"), 1020362);
  assert.ok(androidVersionCode("1.1.99") < androidVersionCode("1.2.0-alpha.0"));
  assert.ok(androidVersionCode("1.2.3-rc.9") < androidVersionCode("1.2.3"));
  assert.ok(androidVersionCode("1.2.3") < androidVersionCode("1.2.4-alpha.1"));
  assert.ok(androidVersionCode("0.99.99") < androidVersionCode("1.0.0-alpha.1"));
  assert.throws(() => androidVersionCode("1.100.0"), /minor/);
});

function fakeRepo() {
  const root = mkdtempSync(join(tmpdir(), "release-version-"));
  for (const p of PYTHON_PACKAGES) {
    mkdirSync(join(root, "packages", p), { recursive: true });
    writeFileSync(
      join(root, "packages", p, "pyproject.toml"),
      `[build-system]\nrequires = ["setuptools"]\n\n[project]\nname = "arogyarakshak-${p}"\nversion = "0.1.0"\ndependencies = [${p === "kadi" ? "" : '"arogyarakshak-kadi==0.1.0", '}"pydantic"]\n\n[tool.x]\nversion = "keep"\n`,
    );
  }
  for (const p of NPM_PACKAGES) {
    mkdirSync(join(root, "packages", p), { recursive: true });
    writeFileSync(join(root, "packages", p, "package.json"), JSON.stringify({ name: `@arogyarakshak/${p}`, version: "0.1.0" }, null, 2) + "\n");
  }
  for (const app of ["web", "mobile"]) {
    mkdirSync(join(root, "apps", app), { recursive: true });
    writeFileSync(join(root, "apps", app, "package.json"), JSON.stringify({ name: app, version: "0.1.0" }, null, 2) + "\n");
  }
  writeFileSync(
    join(root, "apps", "mobile", "app.json"),
    JSON.stringify({ expo: { name: "x", version: "0.1.0", android: { package: "p", versionCode: 1 } } }, null, 2) + "\n",
  );
  return root;
}

test("set then check: every published version follows the tag", () => {
  const root = fakeRepo();
  setVersion(root, "1.4.0-rc.1");
  assert.deepEqual(checkVersions(root, "v1.4.0-rc.1"), []);
  const versions = readVersions(root);
  assert.equal(versions.find((v) => v.file.endsWith("kadi/pyproject.toml")).version, "1.4.0rc1");
  assert.equal(versions.find((v) => v.file.endsWith("i18n/package.json")).version, "1.4.0-rc.1");
  const appJson = JSON.parse(readFileSync(join(root, "apps", "mobile", "app.json"), "utf8"));
  assert.equal(appJson.expo.version, "1.4.0-rc.1");
  assert.equal(appJson.expo.android.versionCode, 1040061);
  assert.match(readFileSync(join(root, "packages", "billnyay", "pyproject.toml"), "utf8"), /"arogyarakshak-kadi==1\.4\.0rc1"/);
  // Only the [project] version moves.
  assert.match(readFileSync(join(root, "packages", "kadi", "pyproject.toml"), "utf8"), /\[tool\.x\]\nversion = "keep"/);
});

test("check names each file that does not match", () => {
  const root = fakeRepo();
  setVersion(root, "1.0.0");
  writeFileSync(join(root, "packages", "dawacheck", "pyproject.toml"), '[project]\nname = "arogyarakshak-dawacheck"\nversion = "0.9.0"\n');
  const problems = checkVersions(root, "v1.0.0");
  assert.equal(problems.length, 1);
  assert.match(problems[0], /dawacheck\/pyproject\.toml: 0\.9\.0, expected 1\.0\.0/);
});

test("a missing version is a problem, not a pass", () => {
  const root = fakeRepo();
  setVersion(root, "1.0.0");
  writeFileSync(join(root, "packages", "kadi", "pyproject.toml"), '[project]\nname = "arogyarakshak-kadi"\n');
  assert.match(checkVersions(root, "v1.0.0")[0], /kadi\/pyproject\.toml: none/);
});

test("a stale kadi pin is reported", () => {
  const root = fakeRepo();
  setVersion(root, "1.0.0");
  const f = join(root, "packages", "bimanyay", "pyproject.toml");
  writeFileSync(f, readFileSync(f, "utf8").replace("arogyarakshak-kadi==1.0.0", "arogyarakshak-kadi==0.1.0"));
  assert.deepEqual(checkVersions(root, "v1.0.0"), ["packages/bimanyay/pyproject.toml (arogyarakshak-kadi pin): 0.1.0, expected 1.0.0"]);
});

import { releaseNotes } from "../release/notes.mjs";

const CHANGELOG = `# Changelog

## [Unreleased]

- not yet

## [1.1.0-rc.1] - 2026-12-20

### Added
- Release workflow.

---

## [1.0.0] - 2026-12-10

- First release.
`;

test("release notes are the tag's own changelog section, nothing more", () => {
  assert.equal(releaseNotes(CHANGELOG, "v1.1.0-rc.1"), "### Added\n- Release workflow.\n");
  assert.equal(releaseNotes(CHANGELOG, "v1.0.0"), "- First release.\n");
});

test("a release without its changelog section is refused", () => {
  assert.throws(() => releaseNotes(CHANGELOG, "v1.2.0"), /no "## \[1\.2\.0\]" section/);
  assert.throws(() => releaseNotes("## [1.0.0]\n\n---\n## [0.9.0]\n- x", "v1.0.0"), /is empty/);
  // 1.0.0 must not match a 1.0.0-rc.1 heading, or the other way round.
  assert.throws(() => releaseNotes("## [1.0.0-rc.1]\n- x", "v1.0.0"), /no "## \[1\.0\.0\]"/);
});

test("a stale Android versionCode is reported (Android refuses to install over a newer code)", () => {
  const root = fakeRepo();
  setVersion(root, "1.0.0");
  const file = join(root, "apps", "mobile", "app.json");
  const app = JSON.parse(readFileSync(file, "utf8"));
  app.expo.android.versionCode = 1;
  writeFileSync(file, JSON.stringify(app));
  const problems = checkVersions(root, "v1.0.0");
  assert.equal(problems.length, 1);
  assert.match(problems[0], /versionCode: 1, expected 1000099/);
});
