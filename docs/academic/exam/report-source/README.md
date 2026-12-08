# Sources of the C2 preliminary project report

The report follows `docs/academic/Project_Report_Term_I.pdf` and covers **analysis and design only**
(group decision, 7 December 2026): no test results or defect lists.

The sources now build `ArogyaRakshak_C2_Project_Report_Final.docx`/`.pdf` (8 December 2026): no UI
mockups, no data-flow diagrams, roll numbers as digits only, and a section "Module-Wise Datasets and Outcomes"
that states what the working prototype produces. `ArogyaRakshak_C2_Project_Report.docx`/`.pdf` is the
earlier version, kept unchanged; the current sources no longer rebuild it. The counts and byte sizes in
that section are typed into `content-prelim/06_test.txt`; recheck them if a data file changes.

Used by the build: `build.js`, `word_export.ps1`, `content-prelim/`, `figures/figs.py`,
`logo.png` (taken from the department template). The older `content/`, `screenshots/` and
`figures/svglib.py` belong to the 5 December version, and `mockups/` to the 7 December one; none is used.
(`build.js` still takes the mockup folder as an argument.)

From this folder, with `docx@9.16.2` installed, Microsoft Edge and Microsoft Word available, and
`<tmp>` a scratch folder:

```
python figures/figs.py <tmp>/fig
node build.js content-prelim <tmp>/fig/png mockups logo.png <tmp>/raw.docx
powershell -File word_export.ps1 <full path>\raw.docx <full path>\report.docx <full path>\report.pdf
```

Word needs full Windows paths. The export prints the page count (limit: 60; currently 50).
