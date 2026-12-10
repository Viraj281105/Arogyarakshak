# ADR-037: Relicense future versions from MIT to AGPL-3.0-only

- **Status:** Accepted by all five members (consent recorded by the maintainer, 2026-12-10); takes
  effect with the first release after 1.0.0-rc.3
- **Date:** 2026-12-10

## Context
The repository has been public under the MIT License since 14 July 2026. MIT lets anyone take the
code, change it and run or sell it as a closed product. The team plans to pitch the platform to
government health bodies and may form a startup, and wants to stop a third party from taking the
work private. Open source should stay: government policy in India favours open-source software,
and the project's credibility rests on its code being inspectable.

All human-authored commits come from the five group members; the only other committer is
Dependabot (dependency version bumps, no copyrightable authorship). The members, as the copyright
holders, consented to the change.

## Decision
- Versions after 1.0.0-rc.3 are licensed **AGPL-3.0-only**: the root `LICENSE` and every package's
  `LICENSE` carry the unmodified AGPL-3.0 text; `pyproject.toml` / `package.json` declare
  `AGPL-3.0-only`; the image label, README, package READMEs and the web app's footer and
  disclaimer say AGPL-3.0.
- A root `NOTICE` holds the copyright line, the warranty disclaimer and the licence history.
- Earlier releases are not changed: copies already distributed under MIT stay MIT.
- Translations of the changed UI strings (Hindi, Marathi) change only the licence name and await
  human review like other copy.

## Consequences
- Anyone who modifies the platform and offers it as a network service must publish their changes
  under AGPL. Closed forks are no longer allowed for new code.
- Some companies avoid AGPL dependencies; reuse of the packages by closed products becomes
  unlikely. The team, as owners, can still grant separate licences (for example to a government
  partner) by unanimous decision under the members' ownership agreement.
- **It also fixes an existing conflict.** `kadi` requires **PyMuPDF**, which is licensed
  AGPL-3.0 (or an Artifex commercial licence). The API image therefore already shipped AGPL code
  in a network service while the project claimed MIT. Under AGPL-3.0 the combined work is
  consistent.
- Dependency licences checked on 2026-12-10 (lockfiles and the local virtualenv): mostly MIT, BSD,
  ISC and Apache-2.0, plus LGPL (libvips via `sharp`, `psycopg2-binary`, `python-bidi`), MPL-2.0
  (`certifi`, `tqdm`, some mobile packages) and `node-forge` (BSD-3-Clause or GPL-2.0, BSD
  chosen). All are compatible with AGPL-3.0. `sentry` (FSL-1.1) is a root dev dependency only and
  is not distributed. Re-check when adding a dependency.
- Future outside contributors will need to agree that their contributions are AGPL-3.0 (and,
  if the team wants to keep the option of dual licensing, sign a contributor licence agreement).
- Registering copyright and the trademark are separate steps, kept outside the repository.
