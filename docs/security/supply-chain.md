# Supply-chain and dependency security

Workflow: `.github/workflows/security.yml` (pull requests, pushes to `main`, weekly).

## Policy

| Check | Tool | Blocking? | Rationale |
|---|---|---|---|
| Committed secrets | gitleaks (full history) | **Yes** | A leaked key must be rotated, not merged. `scripts/ci_guardrails.py` also blocks Groq-style keys in the CI job. |
| API Python dependencies | pip-audit on `apps/api/requirements.txt` | **Yes, any known vulnerability** | Was clean after the 2026-10-19 upgrade, so a new advisory is a real change. |
| Everything the API image installs (requirements, six packages, `kadi[semantic]`, CPU constraints) | pip-audit on a freeze of the installed environment (`package-dependencies`), with `--all` and the `+cpu` label stripped | **Yes, any known vulnerability** | Added 2026-12-10: auditing `requirements.txt` alone missed sentence-transformers 4.1.0 (CVE-2026-68770, critical), which the release scan caught instead. Auditing the live environment would still skip `torch 2.7.1+cpu` (a local version, "not found on PyPI") and leave out setuptools; the freeze closes both. The first run found setuptools 79.0.1, seeded into the image's venv by `python -m venv` (PYSEC-2026-3447, GHSA-xmj3-9gf7-h52w), now raised to >= 84.1.0 in `requirements.txt`. |
| Web production dependencies | `npm audit --omit=dev --audit-level=high` | **Yes, high/critical** | Same. |
| Mobile dependencies | `npm audit --omit=dev` | Report only | 56 known advisories (2 critical) on 2026-10-19; after the SDK 58 upgrade (2026-12-09) 3 moderate remained, all `minimatch` inside Expo's tooling. Those were cleared on 2026-12-16 by an override; the last one (`semver`, GHSA-rfgr-cjwv-66j6) was cleared the same day by a lockfile update, so `npm audit` reports none. |
| API image | Trivy (HIGH/CRITICAL, fixed only) + CycloneDX SBOM artifact | Report only | Base-image CVEs often have no fix; review the artifact each run. |
| Release images (API, web) | Trivy in `release.yml` | **Yes, critical with a fix** | Blocks the release before any version tag points at the image; the high/critical report is attached to the GitHub Release. |

Release images are signed (keyless cosign) with a signed SPDX SBOM and GitHub build provenance;
wheels, npm tarballs and the APK get provenance attestations; every action in `release.yml` is
pinned by commit SHA (`docs/development/releasing.md`, ADR-036). Not yet in place: SAST
(Semgrep); SHA pins in the other workflows, which still use major version tags.

Network note: Trivy downloads its vulnerability database from GitHub Container Registry and
gitleaks/Trivy actions come from GitHub — outside the project's usual "Groq + Postgres +
package registries" boundary, CI-only.

## Accepted advisories (temporary)

One. An advisory may be accepted only with an `--ignore-vuln` line in the `package-dependencies`
job and a row here giving the advisory, the version that fixes it and the reason; a test keeps the
two identical.

| Advisory | Fixed in | What it is, and why it is accepted for now |
|---|---|---|
| `GHSA-rr9w-vmjp-9cg9` | Pillow 13.1.0, not released on 2026-12-22 | A crafted TIFF can crash an app that divides with Pillow's `ImageMath`. Nothing in the built API image uses `ImageMath` outside Pillow itself (searched 2026-12-22), and TIFF is not an accepted upload type. Older Pillow versions have dozens of other advisories. **Remove this row and both `--ignore-vuln` flags when 13.1.0 is out.** The `python-dependencies` job has the same flag, because Pillow comes in through reportlab. |

Nine torch 2.7.1 advisories (among them PYSEC-2026-2286, a `weights_only` unpickler bypass) were
accepted from 2026-12-10 and cleared on 2026-12-11 by moving `constraints-cpu.txt` to torch
2.14.1 / torchvision 0.29.1.

## Remediation

1. A blocking finding fails the PR. Upgrade to the fixed version, run the full test suite,
   regenerate `docs/api/openapi.json` if the framework changed it, and review the diff.
2. If no fix exists or the upgrade is unsafe, record an exception in this file (advisory id,
   affected path, why it is not exploitable here or the compensating control, review date) and
   use the tool's ignore mechanism for that id only.

## History

- 2026-10-19: FastAPI 0.115.12 → 0.148.0 with Starlette 0.46.2 → 1.9.0 (pinned explicitly;
  form-parsing DoS PYSEC-2026-249 / -1941 affected the upload routes, plus Host/path URL
  reconstruction and Range-header advisories), python-multipart 0.0.12 → 0.0.32 (7 advisories).
  Next.js 16.3.4 → 16.4.2 (critical `next/og` RCE and cache-poisoning advisories) and
  transitive `sharp` / `source-map-js`. pip-audit and `npm audit --omit=dev` (web) both clean
  afterwards. Full backend suite, web lint/typecheck/tests/build re-run green.
