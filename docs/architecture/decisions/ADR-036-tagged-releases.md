# ADR-036: Release only from a version tag, signed, with registries opt-in

- **Status:** Accepted; tested locally, the workflow has not run on GitHub yet
- **Date:** 2026-12-10

## Context
The maintainer asked for "production grade" publishing of images, GitHub Releases, an Android APK
and the PyPI and npm packages, triggered only by a tag. `supply-chain.yml` already signed one
API image from a semver tag on `main`, but its actions were pinned by mutable tags and nothing
else was packaged. The six Python packages had no licence file, a placeholder author address,
and one (`billnyay`) imported `reportlab` without declaring it and did not ship its data files.
`kadi` is taken on PyPI. The three TypeScript packages had no manifest. The web image had the
API address baked in at build time, so one image could serve only one domain.

## Decision
- One workflow, `release.yml` (replaces `supply-chain.yml`), triggered only by
  `vX.Y.Z[-alpha|beta|rc.N]`. A `verify` job refuses the tag unless its commit is on `main`, CI
  passed on that exact commit, every version file equals the tag and `CHANGELOG.md` has its
  section.
- One version for everything (`scripts/release/version.mjs`). Python uses the PEP 440 spelling;
  the Android `versionCode` is derived so pre-releases sort below their release.
- Images are pushed by digest, gated on fixable critical vulnerabilities, signed keylessly with
  a signed SBOM and GitHub provenance, and tagged only afterwards. The web image uses
  `NEXT_PUBLIC_API_URL=same-origin`, so the same image works behind the proxy on any domain.
- Python distributions are named `arogyarakshak-<module>`; import names are unchanged. The
  modules that depend on `kadi` pin it to the same release.
- PyPI and npm publishing are opt-in (`PUBLISH_TO_PYPI`, `PUBLISH_TO_NPM`), each behind its own
  protected environment, with trusted publishing (OIDC) instead of stored tokens. The only
  exception is a one-time npm token for the first publish, deleted afterwards.
- The APK is built only when `MOBILE_API_URL` (https) is set, and is debug-signed and named
  `test-signed`. No signing key is created by the workflow or by an agent.
- Every action is pinned to a full commit SHA, looked up from its release; Dependabot proposes
  updates.

## Consequences
- Keyless signing writes the repository, workflow, ref and commit to the public Rekor log.
- The APK cannot go to an app store; that needs a maintainer-held upload key.
- A failure after the image push leaves a tagged, signed image in GHCR without a GitHub Release;
  the next patch or `rc` supersedes it. Version numbers are never reused.
- Trivy's database (GHCR), Sigstore (Fulcio, Rekor), PyPI and npm are reached from the release
  runner; this is outside the network list in `AGENTS.md`, which governs the application.
- Repository settings (environments, tag ruleset, branch protection) are part of the control and
  must be configured by the maintainer (`docs/development/releasing.md`).
