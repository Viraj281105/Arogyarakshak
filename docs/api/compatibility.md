# API contract and compatibility

The reviewed contract is `docs/api/openapi.json`. `apps/api/tests/test_openapi_contract.py`
fails when the live schema differs from it, and separately (with a "Breaking change" message)
when an operation disappears.

## Making a change

1. Change the route / model.
2. `PYTHONPATH=apps/api python scripts/export_openapi.py`
3. Review the diff of `docs/api/openapi.json` in the PR.

| Change | Compatible? | What to do |
|---|---|---|
| New route, new optional request field, new response field | Yes | Regenerate and commit |
| Removing or renaming a route, response field or enum value | **No** | Add the new shape alongside, migrate web (`apps/web/app`) and mobile (`apps/mobile/src/api`), release, then remove the old one in a later change |
| Making a request field required, narrowing a type | **No** | Same: accept both, migrate clients, then tighten |
| Error payloads | Keep `{"detail": ..., "message": ...}` (string details) and `{"detail", "error_id"}` for 500s | — |

Both clients call the API directly; there is no API gateway and no generated client today, so
a breaking change has to be found in `apps/web/app` and `apps/mobile/src/api` by hand.

## Versioning

All routes are under `/api/v1`. A `/api/v2` is introduced only for a change that cannot be made
additively; `/api/v1` then stays until both clients have moved.

## Change log of contract-affecting framework updates

- 2026-10-19, FastAPI 0.148: file upload fields are described with OpenAPI 3.1
  `contentMediaType` instead of `format: binary`; `ValidationError` gained optional `input` and
  `ctx`. No operation, request field or response field changed. Added `/health/live` and
  `/health/ready`.
- 2026-11-23, accounts (ADR-026): added `/api/v1/kadi/auth/*`, `GET /api/v1/kadi/cases` and
  `POST /api/v1/kadi/cases/{case_id}/claim`. `CaseCreatedResponse.access_token` became nullable
  and gained `owned`: it is `null` only when the request carried a valid account session, so
  existing guest clients (which send no session) always still receive a string. Owned cases
  refuse case tokens on every case route (`403`), which guest clients never meet.
- 2026-11-25, **breaking** (ADR-029): every patient route now requires a session, `access_token`
  from case creation is always `null`, case tokens are accepted only by the claim route, and
  `?access_token=` was removed. Made within `/api/v1` because both first-party clients moved in the
  same change and no third-party client exists. Additive: `GET /api/v1/kadi/auth/config`, the case
  action routes, `is_demo` and `display_name` on the account.
- 2026-12-09, contract matches behaviour: every `/api/v1` operation declares the `ErrorResponse`
  envelope (`default` and 422); file and stream routes declare their media types; timestamps in the
  account and case-action responses end in `Z`. Narrowed on purpose within `/api/v1`, because neither
  first-party client sends these values: `consent_opt_in` must be a JSON boolean; `true`/`false` is
  refused where a number is expected; income-trend years are limited to 1900-2200 and incomes to 1e10.
- 2026-12-11, audit fixes (v1.1.0). Additive: `insurer_reply_date` (optional) on
  `POST /api/v1/bimanyay/timeline`; `letter_kind` on the BillNyay appeal response;
  `conflicting_procedures` and the status value `mixed` on the BillNyay ICD-10 audit. Narrowed on
  purpose within `/api/v1`: first-party clients send these values only when the user types an
  impossible figure, which now gets an error instead of an appeal letter. `/bimanyay/analyze` refuses (422) a tenure outside 0-100 years, a claimed amount of 0 or less, a
  negative denied amount, more denied than claimed, and NaN/infinity; `/bimanyay/timeline` refuses a
  date that is not a real `YYYY-MM-DD` date, a reply date in the future and an unknown
  `current_tier`, where it used to fall back to today.
