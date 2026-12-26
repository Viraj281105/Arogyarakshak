# ADR-057: One bundled font and text shaping for every PDF

- **Status:** Accepted (2026-12-26). The maintainer approved the font and the library.

## Context
Up to v1.2.0 the PDFs used ReportLab's built-in Helvetica. It has no Devanagari and no "₹": every Hindi or Marathi letter was a page of black squares, and amounts in English letters lost their sign. DaaviSetu's
information sheet had the same fault. A font alone is not enough: Devanagari letters join and change places, and without shaping "विषय" is printed as "वषिय".

## Decision
1. **Noto Sans Devanagari, regular and bold, is part of `kadi`** (`kadi/fonts`, SIL Open Font License 1.1, about 217 KB each). It also has the Latin letters and "₹", so a letter needs one font. Source: the npm package
   `@expo-google-fonts/noto-sans-devanagari` 0.4.2, checked against the checksum of the registry.
2. **`uharfbuzz` is a new dependency** (Apache 2.0). ReportLab uses it for shaping from version 4.4.0. If it is missing, no PDF is made: a misspelt letter is worse than an error.
3. **`kadi/pdf_text.py` is the only way to put text in a PDF.** `Text` replaces ReportLab's `Paragraph`. It shapes a paragraph that has Devanagari and stores the real words behind it (/ActualText), because
   shaped letters cannot be copied or read aloud. With Chrome's PDF engine all 52 test words were copied correctly, against 18 without this.
4. **PDFs are made one at a time** (`BUILD_LOCK`), because shaping adds glyphs to fonts that the whole process shares.

## Consequences
- A letter is about 20 to 35 KB; the font is embedded as a subset.
- PyMuPDF breaks some words when it extracts Hindi text from these PDFs.
- Other scripts (Tamil, Bengali and so on) and emoji are still printed as empty boxes.
- A filled-in form of an insurer keeps the font of that form; `fill_validation.py` warns about characters it cannot draw.

## Alternatives rejected
- **PyMuPDF with its built-in Noto font:** no new dependency, but the layout would have to be rewritten, the test page was 567 KB, and copied text was garbled.
