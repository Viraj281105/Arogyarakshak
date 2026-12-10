// One version for everything a release publishes (docs/development/releasing.md).
//
//   node scripts/release/version.mjs set 1.0.0        # write it everywhere before tagging
//   node scripts/release/version.mjs check v1.0.0     # the release workflow: tag == every file
//
// Python packages spell pre-releases their own way (1.0.0rc1, PEP 440); everything else keeps
// the semantic version (1.0.0-rc.1). The Android version code is derived so it always grows.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

export const PYTHON_PACKAGES = ["kadi", "billnyay", "daavisetu", "bimanyay", "schemesetu", "dawacheck"];
export const NPM_PACKAGES = ["design-tokens", "api-client", "i18n"];

const SEMVER = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(alpha|beta|rc)\.(0|[1-9]\d*))?$/;
const PY_PRE = { alpha: "a", beta: "b", rc: "rc" };
// Version-code slots within one X.Y.Z: alpha 0-29, beta 30-59, rc 60-89, release 99.
const PRE_BASE = { alpha: 0, beta: 30, rc: 60 };

function parts(version) {
  const m = SEMVER.exec(version);
  if (!m) throw new Error(`not a supported version: ${version} (use X.Y.Z or X.Y.Z-alpha|beta|rc.N)`);
  return { major: +m[1], minor: +m[2], patch: +m[3], pre: m[4] ?? null, n: m[5] === undefined ? null : +m[5] };
}

export function parseTag(tag) {
  const t = String(tag).replace(/^refs\/tags\//, "");
  if (!t.startsWith("v")) throw new Error(`not a release tag: ${tag} (expected vX.Y.Z)`);
  try {
    parts(t.slice(1));
  } catch {
    throw new Error(`not a release tag: ${tag} (expected vX.Y.Z or vX.Y.Z-alpha|beta|rc.N)`);
  }
  return t.slice(1);
}

export function pythonVersion(version) {
  const p = parts(version);
  const base = `${p.major}.${p.minor}.${p.patch}`;
  return p.pre ? `${base}${PY_PRE[p.pre]}${p.n}` : base;
}

export function androidVersionCode(version) {
  const p = parts(version);
  if (p.minor > 99 || p.patch > 99) throw new Error(`minor and patch must be below 100 for a version code: ${version}`);
  if (p.pre && p.n > 29) throw new Error(`pre-release number must be below 30: ${version}`);
  // Each X.Y.Z owns 100 codes; its pre-releases use 0-89 and the release itself 99, so every
  // code is unique and later versions always get higher codes: 1.2.3 -> 1020399.
  const slot = p.pre ? PRE_BASE[p.pre] + p.n : 99;
  return ((p.major * 100 + p.minor) * 100 + p.patch) * 100 + slot;
}

const PROJECT_VERSION = /(\[project\][^[]*?\nversion\s*=\s*")([^"]*)(")/;
// Packages that import kadi pin it to their own release.
const KADI_PIN = /("arogyarakshak-kadi==)([^"]*)(")/g;

function readJson(file) {
  return JSON.parse(readFileSync(file, "utf8"));
}

function writeJson(file, data) {
  writeFileSync(file, JSON.stringify(data, null, 2) + "\n");
}

function files(root) {
  return {
    python: PYTHON_PACKAGES.map((p) => join(root, "packages", p, "pyproject.toml")),
    npm: [
      ...NPM_PACKAGES.map((p) => join(root, "packages", p, "package.json")),
      join(root, "apps", "web", "package.json"),
      join(root, "apps", "mobile", "package.json"),
    ],
    appJson: join(root, "apps", "mobile", "app.json"),
  };
}

export function readVersions(root) {
  const f = files(root);
  const rel = (file) => relative(root, file).split("\\").join("/");
  return [
    ...f.python.map((file) => ({ file: rel(file), kind: "python", version: PROJECT_VERSION.exec(readFileSync(file, "utf8"))?.[2] ?? null })),
    ...f.python.flatMap((file) =>
      [...readFileSync(file, "utf8").matchAll(KADI_PIN)].map((m) => ({ file: `${rel(file)} (arogyarakshak-kadi pin)`, kind: "python", version: m[2] })),
    ),
    ...f.npm.map((file) => ({ file: rel(file), kind: "semver", version: readJson(file).version ?? null })),
    { file: rel(f.appJson), kind: "semver", version: readJson(f.appJson).expo?.version ?? null },
  ];
}

export function setVersion(root, version) {
  parts(version);
  const f = files(root);
  for (const file of f.python) {
    const text = readFileSync(file, "utf8");
    if (!PROJECT_VERSION.test(text)) throw new Error(`no [project] version in ${file}`);
    writeFileSync(
      file,
      text
        .replace(PROJECT_VERSION, (_, a, __, c) => `${a}${pythonVersion(version)}${c}`)
        .replace(KADI_PIN, (_, a, __, c) => `${a}${pythonVersion(version)}${c}`),
    );
  }
  for (const file of f.npm) {
    const data = readJson(file);
    data.version = version;
    writeJson(file, data);
  }
  const app = readJson(f.appJson);
  app.expo.version = version;
  app.expo.android = { ...(app.expo.android ?? {}), versionCode: androidVersionCode(version) };
  writeJson(f.appJson, app);
}

/** Problems as readable lines; empty when every published version matches the tag. */
export function checkVersions(root, tag) {
  const version = parseTag(tag);
  const expected = { python: pythonVersion(version), semver: version };
  const problems = readVersions(root)
    .filter((v) => v.version !== expected[v.kind])
    .map((v) => `${v.file}: ${v.version ?? "none"}, expected ${expected[v.kind]}`);
  const appJson = files(root).appJson;
  const code = readJson(appJson).expo?.android?.versionCode;
  if (code !== androidVersionCode(version)) {
    problems.push(`apps/mobile/app.json expo.android.versionCode: ${code ?? "none"}, expected ${androidVersionCode(version)}`);
  }
  return problems;
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
  const [cmd, arg] = process.argv.slice(2);
  try {
    if (cmd === "set" && arg) {
      setVersion(root, arg.replace(/^v/, ""));
      console.log(`Set ${arg.replace(/^v/, "")} in ${readVersions(root).length} files.`);
    } else if (cmd === "check" && arg) {
      const problems = checkVersions(root, arg);
      if (problems.length) {
        console.error(`Versions do not match ${arg}:\n  ${problems.join("\n  ")}`);
        process.exit(1);
      }
      console.log(`All ${readVersions(root).length} published versions match ${arg}.`);
    } else if (cmd === "show") {
      for (const v of readVersions(root)) console.log(`${v.version ?? "none"}\t${v.file}`);
    } else {
      console.error("usage: version.mjs set X.Y.Z | check vX.Y.Z | show");
      process.exit(2);
    }
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
