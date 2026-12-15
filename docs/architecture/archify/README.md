# Archify diagrams

Native diagrams (system overview, rejected-claim workflows, letter-read sequence, telemetry dataflow, dispute lifecycle,
core-table ERD, letter-reader class diagram, repository tree, project timeline) and one explainer
(`stress-findings.archify.md`), generated 2026-12-15 with the Archify skill. The `.json` and `.md` files are the sources;
the `.html` outputs and receipts are git-ignored and shown in the hub (`/diagrams/`).

Rebuild one (the update ping is switched off, nothing leaves the machine):

```powershell
$env:ARCHIFY_UPDATE_CHECK_DISABLED = "1"
node "$HOME\.claude\skills\archify\bin\archify.mjs" finalize architecture system-architecture.json system-architecture.html --quality showcase --json
```

Use the diagram type of the file (`architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`, `erd`, `class`, `tree`,
`timeline`) and `--quality standard` for `data-model-erd.json`; the explainer uses `finalize explainer <file>.md <file>.html`.
The diagrams were drawn from the project's own documents and tables, not traced line by line, so no source-evidence
references are attached. The timeline's clock times are placeholders; only the dates come from `PROJECT_CONTEXT.md`.
Not made: a waterfall (nothing measured per request), a guided story or video, and a pull-request review.
