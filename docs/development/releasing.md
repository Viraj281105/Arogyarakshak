# Releasing

A release is cut by pushing a version tag. Nothing is published from a branch, a pull request
or a laptop. Decision record: [ADR-036](../architecture/decisions/ADR-036-tagged-releases.md).
Workflow: [`.github/workflows/release.yml`](../../.github/workflows/release.yml).

## What a release produces

| Output | Where | Always? |
|---|---|---|
| API image `ghcr.io/viraj281105/arogyarakshak/api` | GitHub Container Registry | Yes |
| Web image `ghcr.io/viraj281105/arogyarakshak/web` (same-origin API, works on any domain behind the Caddy proxy) | GitHub Container Registry | Yes |
| Six Python distributions `arogyarakshak-kadi`, `-billnyay`, `-daavisetu`, `-bimanyay`, `-schemesetu`, `-dawacheck` (sdist and wheel) | Release files; PyPI when enabled | Files yes; PyPI opt-in |
| Three npm packages `@arogyarakshak/design-tokens`, `/api-client`, `/i18n` | Release files; npm when enabled | Files yes; npm opt-in |
| Android APK, **test-signed** | Release files | Only when `MOBILE_API_URL` is set |
| SPDX SBOM and vulnerability report per image, `SHA256SUMS` | Release files | Yes |
| Notes | The tag's section of `CHANGELOG.md` | Yes |

The Python import names do not change (`import kadi`). The distribution names carry the
`arogyarakshak-` prefix because `kadi` is already taken on PyPI.

Every image is pushed by digest, scanned (a **critical** vulnerability that has a fix stops the
release), signed with keyless cosign, given a signed SBOM attestation and a GitHub build
provenance attestation. Only when **every** build job (both images, Python, npm, APK) has
passed are the digests tagged `X.Y.Z`; `X.Y` and `latest` move only for the newest final
release, so re-releasing an old version never moves them backwards. Releases run one at a time. Every wheel, tarball and APK also gets a provenance attestation.

## Versions

One version for everything published. Tags:

- `vX.Y.Z`: a release.
- `vX.Y.Z-alpha.N`, `-beta.N`, `-rc.N`: a pre-release. GitHub marks it as a pre-release, images
  get no `latest`, npm uses the `next` dist-tag, and Python spells it PEP 440 style (`1.0.0rc1`).

The Android `versionCode` is derived: `((major*100+minor)*100+patch)*100 + slot`, with alpha
slots 0–29, beta 30–59, rc 60–89 and the release 99. So `1.2.3` is `1020399`, and every
pre-release sorts below its release and above the previous one.

```bash
node scripts/release/version.mjs show            # what every file says now
node scripts/release/version.mjs set 1.0.0-rc.1  # writes all of them (and the kadi pins)
node scripts/release/version.mjs check v1.0.0-rc.1
```

## Cutting a release

1. On a branch: `node scripts/release/version.mjs set X.Y.Z`, move the `[Unreleased]` notes in
   `CHANGELOG.md` under `## [X.Y.Z] - YYYY-MM-DD`, open a pull request, merge it.
2. Wait for CI (`ci.yml`) to pass on that commit on `main`.
3. Tag that commit and push the tag:
   ```bash
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z
   ```
4. Approve the `release` environment (and `pypi` / `npm` if publishing is on) in the run.

The `verify` job refuses the tag unless it is a release tag, its commit is on `main`, CI passed
on that exact commit, every version file equals the tag, and the changelog has its section.
A refused or failed build publishes nothing to PyPI or npm and tags no image; images already
pushed stay in GHCR as untagged digests. If a publish job fails after the images were tagged,
fix the cause and release the next patch or `rc` (a published version number is never reused).

## Before the first release: settings only a maintainer can make

The workflow cannot do these; none of them needs a secret to be shared with anyone.

1. **Environments** (Settings > Environments): `release`, `pypi`, `npm`. For each: required
   reviewers, and deployment branches and tags limited to the tag pattern `v*`. Turn on "Prevent
   self-review" once a second maintainer can approve; with one maintainer it would block every
   release. (Configured 2026-12-10: reviewer Viraj281105, self-review allowed, tags `v*`; tag
   ruleset `release-tags` restricts creating, moving and deleting `v*` tags to admins.)
2. **Tag ruleset** (Settings > Rules) on `v*`: restrict creation to maintainers, block updates
   and deletions.
3. **Branch protection on `main`**: pull request and status checks required, no force-push. The
   ancestry check is only as strong as this.
4. **Actions** (Settings > Actions > General): default workflow permissions "Read repository
   contents".
5. **PyPI** (only to publish there): sign in at pypi.org with two-factor authentication, and for
   each of the six names add a *pending trusted publisher*: owner `Viraj281105`, repository
   `Arogyarakshak`, workflow `release.yml`, environment `pypi`. Then set the repository
   variable `PUBLISH_TO_PYPI` to `true`. No token is created or stored: the job proves its
   identity with OIDC. Consider a first `rc` tag to check everything.
6. **npm** (only to publish there): create the `arogyarakshak` organisation on npmjs.com. npm
   trusted publishing can only be configured on a package that exists, so the very first
   publish needs a granular automation token saved as the `npm` environment secret `NPM_TOKEN`.
   After the first release, add the trusted publisher (repository, `release.yml`, environment
   `npm`) to each package and **delete the token**. Then set `PUBLISH_TO_NPM` to `true`.
7. **Android APK** (only to build one): set the repository variable `MOBILE_API_URL` to the
   deployed API's `https://` address. The APK is signed with the build's debug key: fine for
   testing and sideloading, refused by any app store. Store signing needs an upload key that
   the maintainer creates and keeps; it is not part of this workflow.
8. **Images**: after the first release, GHCR packages are private. Make `api` and `web` public
   under the repository's Packages, if they should be pullable without signing in.

## Verifying what was released

```bash
gh attestation verify arogyarakshak_kadi-1.0.0-py3-none-any.whl -R Viraj281105/Arogyarakshak
gh attestation verify oci://ghcr.io/viraj281105/arogyarakshak/api@sha256:<digest> -R Viraj281105/Arogyarakshak
sha256sum -c SHA256SUMS
```

The cosign commands for the image signature and SBOM are in the header of `release.yml` and in
[load-and-chaos.md](../operations/load-and-chaos.md#verifying-a-release-image-by-digest-never-by-tag).
Verify by digest, never by tag.

## Building locally (no publishing)

```bash
python -m build packages/kadi --outdir dist/python      # each package
node scripts/release/build-npm.mjs                      # packages/*/dist
(cd packages/api-client && npm pack --dry-run)
```

Delete `packages/*/build` and `*.egg-info` before a local Python build: a stale `SOURCES.txt`
can put files back into the wheel that the configuration now excludes.

## Tests that guard this

- `scripts/tests/release-version.test.mjs`: tag parsing, version codes, set and check, notes.
- `scripts/tests/release-npm.test.mjs`: manifests, Node can load the build, an outside
  TypeScript project can import all three, and `npm pack` ships only `dist`, README, LICENSE.
- `tests/infrastructure/test_python_packaging.py`: names, licence, every third-party import
  declared, data files shipped, tests not shipped.
- `tests/infrastructure/test_load_and_supply_chain.py`: the workflow's triggers, permissions,
  ordering (scan and sign before tagging), opt-in publishing, SHA pins, no expressions in
  shell code.

None of this has run on GitHub yet: the first tag is the first real run.
