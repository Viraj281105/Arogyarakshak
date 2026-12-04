# Code Analysis: `apps/web/app`

Run 2026-11-25 on the stabilization branch, first run for the web source. 221 TypeScript files.

| Severity | Count | What |
|---|---|---|
| Error | 1 | Package-level cycle `review` ↔ `review/components`: components import `review/types.ts`, and the page imports the components. No file-level import cycle was reported |
| Warning | 31 | Concentration (15), complex functions (9), hubs (6), one further package cycle |
| Info | 45 | Complex functions, internal imports, concentration |

Nothing was changed in response. A candidate fix for the error is to move `review/types.ts` into a
leaf folder. The analysis is static and says nothing about runtime behaviour.
