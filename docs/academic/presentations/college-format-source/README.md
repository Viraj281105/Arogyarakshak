# Sources of the college-format exam deck

Builds `../ArogyaRakshak_BE_Exam_Presentation_College_Format.pptx`, which follows the department
template `docs/academic/PPT_Term_I.pdf` (4:3, title band, three-part footer, fifteen sections).
It is a **Stage-I, pre-implementation** deck (group decision, 8 December 2026), worded like the preliminary
report: proposed design, planned tests and targets, interface mockups; no results, status or defects.
The content comes from `../ArogyaRakshak_BE_Exam_Presentation.pptx` (never modified) and the preliminary report.
`../ArogyaRakshak_BE_Exam_Presentation_College_Format_With_Results.pptx` is a saved copy of the earlier version
that shows implementation results; these sources no longer build it.

| File | What it is |
|---|---|
| `prepare.py` | Copies logos and interface mockups into `assets/` |
| `notes.js` | Speaker notes, one per slide, in order |
| `lib.js` | Template frames and drawing helpers |
| `build.js` | One block per slide, in order |

From `docs/academic`:

```
python presentations/college-format-source/prepare.py
```

Then, from `docs/academic/presentations`, with `pptxgenjs`, `react-icons`, `react`, `react-dom` and `sharp`
from npm on `NODE_PATH`. The second argument is a module exporting `applyTheme(file, theme)`, which writes
the theme colours into the saved deck (the `apply_theme.js` script of Claude's pptx skill):

```
node college-format-source/build.js ArogyaRakshak_BE_Exam_Presentation_College_Format.pptx <path to apply_theme.js>
```

The PDF is exported with Microsoft PowerPoint (File > Export > PDF).

Rules for edits: keep the proposal wording (targets are not results, screens are mockups), and claim nothing as
published. If the `.pptx` is edited by hand in PowerPoint, rebuilding overwrites those edits.
