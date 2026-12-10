# Supply-chain and dependency security

Workflow: `.github/workflows/security.yml` (pull requests, pushes to `main`, weekly).

## Policy

| Check | Tool | Blocking? | Rationale |
|---|---|---|---|
| Committed secrets | gitleaks (full history) | **Yes** | A leaked key must be rotated, not merged. `scripts/ci_guardrails.py` also blocks Groq-style keys in the CI job. |
| API Python dependencies | pip-audit on `apps/api/requirements.txt` | **Yes, any known vulnerability** | Was clean after the 2026-10-19 upgrade, so a new advisory is a real change. |
| Everything the API image installs (requirements, six packages, `kadi[semantic]`, CPU constraints) | pip-audit on a freeze of the installed environment (`package-dependencies`), with `--all` and the `+cpu` label stripped | **Yes, any known vulnerability**, except the torch advisories listed below | Added 2026-12-10: auditing `requirements.txt` alone missed sentence-transformers 4.1.0 (CVE-2026-68770, critical), which the release scan caught instead. Auditing the live environment would still skip `torch 2.7.1+cpu` (a local version, "not found on PyPI") and leave out setuptools; the freeze closes both. The first run found setuptools 79.0.1, seeded into the image's venv by `python -m venv` (PYSEC-2026-3447, GHSA-xmj3-9gf7-h52w), now raised to >= 84.1.0 in `requirements.txt`. |
| Web production dependencies | `npm audit --omit=dev --audit-level=high` | **Yes, high/critical** | Same. |
| Mobile dependencies | `npm audit --omit=dev` | Report only | 56 known advisories (2 critical) on 2026-10-19; after the SDK 58 upgrade (2026-12-09) 3 moderate remain, all `minimatch` inside Expo's tooling. |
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

`torch` is pinned to 2.7.1 (CPU) in `apps/api/constraints-cpu.txt` as a matched pair with
torchvision for EasyOCR. Upgrading needs a new pair and a check that EasyOCR still reads the same
text, so it is its own task. Until then these torch advisories are ignored by the
`package-dependencies` audit, and only these. Remove each line when torch is upgraded past it.

| Advisory | Fixed in | What it is, and why it is accepted for now |
|---|---|---|
| `PYSEC-2026-2286` (CVE-2026-24747) | 2.10.0 | `weights_only` unpickler bypass. **The most relevant:** EasyOCR weights are baked into the image at build time from EasyOCR's release, and the optional IndicSBERT model (off by default) loads `pytorch_model.bin` from the Hugging Face Hub. No user-supplied file is ever unpickled. First item for the upgrade. |
| `GHSA-rrmf-rvhw-rf47` (CVE-2025-3000) | 2.13.0 | Memory corruption in `torch.jit.script`; the app does not script models. |
| `GHSA-qfhq-4f3w-5fph` (CVE-2025-3001) | 2.10.0 | Memory corruption in `torch.lstm_cell` with crafted arguments; inputs are OCR image tensors, not attacker-chosen arguments. |
| `GHSA-vgrw-7cvw-pwgx` (CVE-2025-2999) | 2.9.1 | Memory corruption in `torch.nn.utils.rnn.unpack_sequence` with crafted arguments; same reason. |
| `PYSEC-2026-1970` (CVE-2025-3730) | 2.8.0 | Denial of service in `torch.nn.functional.ctc_loss`; not used at inference. |
| `PYSEC-2025-203` (CVE-2025-55551) | 2.9.0 | Denial of service in `torch.linalg.lu`; not used. |
| `PYSEC-2025-204` (CVE-2025-55552) | 2.9.0 | Unexpected results from `torch.rot90` with `torch.randn_like`; not used together. |
| `PYSEC-2025-206` (CVE-2025-55554) | 2.9.0 | Integer overflow in `torch.nan_to_num(...).long()`; not used. |
| `PYSEC-2026-139` (CVE-2026-4538) | none yet | pt2 loading handler; the app loads no pt2 archives. |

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
