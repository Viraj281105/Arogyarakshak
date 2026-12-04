// ArogyaRakshak C2 Partial Project Report — DOCX builder.
// Requires the npm package docx 9.16.2. Figures: python figures/figs.py <outDir>; Word export: word_export.ps1.
// Usage: node build.js <contentDir> <figPngDir> <shotsDir> <out.docx>
const fs = require("fs");
const path = require("path");
const D = require("docx");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, BorderStyle, HeadingLevel, PageBreak, Header, Footer, PageNumber, NumberFormat,
  TableOfContents, StyleLevel, TabStopType, LevelFormat, VerticalAlign, TableLayoutType, SectionType,
} = D;

const [contentDir, figDir, shotDir, outFile] = process.argv.slice(2);

// All text is black Times New Roman (user instruction; overrides the work book's Arial/Garamond).
const BLACK = "000000", HEAD_FILL = "E7E6E6", RULE = "808080";
const FONT = "Times New Roman";
const PAGE_W = 11906, PAGE_H = 16838;
// Work book Annexure V: top 1in, bottom 1in, inside 1.25in, outside 1in (mirrored in word_export.ps1).
const M = { top: 1440, bottom: 1440, left: 1800, right: 1440, header: 720, footer: 720 };
const TEXT_W = PAGE_W - M.left - M.right;
const HEAD_TITLE = "ArogyaRakshak";
const FOOT = "Department of Computer Engineering, PES MCOE, PUNE";

// ---------- inline formatting ----------
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

// ---------- counters ----------
let chapter = 0, figN = 0, tabN = 0, eqN = 0, listInstance = 0;
const appendixMode = { on: false };

function p(text, opts = {}) {
  return new Paragraph({ children: runs(text, opts.run || {}), alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: opts.spacing, style: opts.style, keepNext: opts.keepNext, indent: opts.indent });
}

function chapterHeading(num, title) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
    children: [new TextRun({ text: (num ? num + ". " : "") + title })] });
}

function figure(file, caption, widthIn) {
  let fp = path.join(figDir, file);
  if (!fs.existsSync(fp)) fp = path.join(shotDir, file);
  if (!fs.existsSync(fp)) throw new Error("missing figure " + file);
  const { w, h } = pngSize(fp);
  const wpx = Math.round(widthIn * 96), hpx = Math.round(wpx * h / w);
  figN += 1;
  const label = appendixMode.on ? `Figure ${appendixMode.letter}.${figN}` : `Figure ${chapter}.${figN}`;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync(fp), transformation: { width: wpx, height: hpx },
        altText: { title: label, description: caption, name: file } })] }),
    new Paragraph({ style: "FigureCaption", children: runs(label + ": " + caption) }),
  ];
}

function tableBlock(caption, widths, rows, compact = false) {
  tabN += 1;
  const label = appendixMode.on ? `Table ${appendixMode.letter}.${tabN}` : `Table ${chapter}.${tabN}`;
  const total = widths.reduce((a, b) => a + b, 0);
  const cw = widths.map(x => Math.floor(TEXT_W * x / total));
  cw[cw.length - 1] += TEXT_W - cw.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: RULE };
  const trs = rows.map((cells, ri) => new TableRow({
    tableHeader: ri === 0, cantSplit: true,
    children: cells.map((txt, ci) => new TableCell({
      width: { size: cw[ci], type: WidthType.DXA },
      shading: ri === 0 ? { type: ShadingType.CLEAR, fill: HEAD_FILL, color: "auto" } : undefined,
      margins: compact ? { top: 15, bottom: 15, left: 90, right: 90 } : { top: 50, bottom: 50, left: 90, right: 90 },
      verticalAlign: VerticalAlign.CENTER,
      borders: { top: border, bottom: border, left: border, right: border },
      children: txt.split(" // ").map(seg => new Paragraph({ alignment: AlignmentType.LEFT, keepNext: rows.length <= 16 && ri < rows.length - 1, spacing: { before: 0, after: 0, line: compact ? 228 : 240 },
        children: runs(seg, { size: 20, bold: ri === 0 ? true : undefined }) })),
    })),
  }));
  return [
    new Paragraph({ style: "TableCaption", keepNext: true, children: runs(label + ": " + caption) }),
    new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: cw, rows: trs, layout: TableLayoutType.FIXED }),
    new Paragraph({ spacing: { before: 0, after: 80 }, children: [] }),
  ];
}

function equation(expr) {
  eqN += 1;
  const num = `(${appendixMode.on ? appendixMode.letter : chapter}.${eqN})`;
  return new Paragraph({ spacing: { before: 60, after: 100 }, keepLines: true,
    tabStops: [{ type: TabStopType.RIGHT, position: TEXT_W }],
    indent: { left: 360 },
    children: [new TextRun({ text: expr, size: 22 }), new TextRun({ text: "\t" + num, size: 22 })] });
}

// ---------- markup parser ----------
function parseFile(text) {
  const out = [];
  const lines = text.replace(/\r/g, "").split("\n");
  let para = [];
  const flush = () => { if (para.length) { out.push(p(para.join(" "))); para = []; } };
  let currentList = null;
  for (let i = 0; i < lines.length; i++) {
    const raw = lines[i];
    const line = raw.trimEnd();
    if (line.startsWith("%")) continue; // comment
    if (!line.trim()) { flush(); currentList = null; continue; }
    let m;
    if ((m = line.match(/^@chapter\s+(\d+)\s*\|\s*(.+)$/))) {
      flush(); chapter = +m[1]; figN = tabN = eqN = 0; appendixMode.on = false;
      out.push(chapterHeading(chapter, m[2].trim())); continue;
    }
    if ((m = line.match(/^@unnumbered\s+(.+)$/))) { flush(); out.push(chapterHeading(null, m[1].trim())); continue; }
    if ((m = line.match(/^@appendix\s+([A-Z])\s*\|\s*(.+)$/))) {
      flush(); appendixMode.on = true; appendixMode.letter = m[1]; figN = tabN = eqN = 0;
      out.push(chapterHeading(null, `Appendix ${m[1]}: ${m[2].trim()}`)); continue;
    }
    if ((m = line.match(/^### (.+)$/))) { flush(); out.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: runs(m[1]) })); continue; }
    if ((m = line.match(/^## (.+)$/))) { flush(); out.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(m[1]) })); continue; }
    if ((m = line.match(/^!figure\s+(\S+)\s*\|\s*(.+?)\s*\|\s*([\d.]+)\s*$/))) { flush(); out.push(...figure(m[1], m[2], +m[3])); continue; }
    if ((m = line.match(/^!eq\s+(.+)$/))) { flush(); out.push(equation(m[1])); continue; }
    if ((m = line.match(/^!phase\s+(.+)$/))) { flush(); out.push(new Paragraph({ style: "PhaseHeading", children: runs(m[1]) })); continue; }
    if (line.startsWith("!pagebreak")) { flush(); out.push(new Paragraph({ children: [new PageBreak()] })); continue; }
    if ((m = line.match(/^\[(\d+)\] (.+)$/))) {
      flush();
      out.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 0, after: 80, line: 240 },
        indent: { left: 620, hanging: 620 }, tabStops: [{ type: TabStopType.LEFT, position: 620 }],
        children: [new TextRun({ text: `[${m[1]}]\t` }), ...runs(m[2])] }));
      continue;
    }
    if ((m = line.match(/^!plaintable\s*\|\s*([\d,\s]+)$/))) {
      flush(); const rows = [];
      while (i + 1 < lines.length && lines[i + 1].trim().startsWith("|")) {
        rows.push(lines[++i].trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(s => s.trim()));
      }
      const blk = tableBlock("", m[1].split(",").map(Number), rows, true); tabN -= 1;
      out.push(...blk.slice(1)); continue;
    }
    if ((m = line.match(/^!table\s+(.+?)\s*\|\s*([\d,\s]+)$/))) {
      flush(); const rows = [];
      while (i + 1 < lines.length && lines[i + 1].trim().startsWith("|")) {
        const r = lines[++i].trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(s => s.trim());
        rows.push(r);
      }
      out.push(...tableBlock(m[1], m[2].split(",").map(Number), rows)); continue;
    }
    if ((m = line.match(/^(\s*)- (.+)$/))) {
      flush(); const lvl = m[1].length >= 2 ? 1 : 0;
      out.push(new Paragraph({ numbering: { reference: "bullets", level: lvl }, alignment: AlignmentType.JUSTIFIED,
        spacing: { before: 0, after: 40 }, children: runs(m[2]) })); continue;
    }
    if ((m = line.match(/^(\d+)\) (.+)$/))) {
      flush(); if (currentList === null || m[1] === "1") { listInstance += 1; currentList = listInstance; }
      out.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: currentList }, alignment: AlignmentType.JUSTIFIED,
        spacing: { before: 0, after: 40 }, children: runs(m[2]) })); continue;
    }
    para.push(line.trim());
  }
  flush();
  return out;
}

// ---------- front matter ----------
const CC = AlignmentType.CENTER;
function cp(text, size = 24, opts = {}) {
  return new Paragraph({ alignment: CC, spacing: { before: opts.before || 0, after: opts.after || 0, line: opts.line || 276 },
    children: [new TextRun({ text, size, bold: opts.bold })] });
}

// Two exam numbers are not recorded anywhere in the source: left blank to be written in.
const team = [["Viraj Jadhao", "45515"], ["Anurag Pawar", "42520"], ["Sanjali Paygude", "__________"], ["Raj Janvekar", "__________"], ["Arya Chandak", "42507"]];
const GUIDE = "Prof. Dr. Deipali V. Gore";
const HOD = "Prof. Dr. Mrs. S. A. Itkar";
const TITLE = "ArogyaRakshak: A Multi-Agent AI Decision-Support Platform for Hospital Bill Auditing, Insurance Claim Assistance, Government Scheme Discovery, and Medicine Price Verification";
const YEAR = "2026 – 27";

const NONE = { style: BorderStyle.NONE, size: 0, color: "auto" };
const NOB = { top: NONE, bottom: NONE, left: NONE, right: NONE };

function teamLines() { return team.map(([n, r]) => cp(`${n} (Exam No: ${r})`, 26)); }

function coverPage() {
  return [
    cp("PARTIAL PROJECT REPORT", 28, { bold: true, after: 200 }),
    cp("On", 24, { after: 200 }),
    cp(TITLE, 30, { bold: true, after: 400, line: 300 }),
    cp("by", 24, { after: 160 }),
    ...teamLines(),
    cp("Group ID: C2", 24, { before: 160, after: 500 }),
    cp("Under the guidance of", 24, { after: 100 }),
    cp(GUIDE, 28, { bold: true, after: 1100 }),
    cp("Department of Computer Engineering", 26, { bold: true }),
    cp("Progressive Education Society's", 24),
    cp("Modern College of Engineering, Pune – Pin 411 005", 24, { after: 240 }),
    cp("SAVITRIBAI PHULE PUNE UNIVERSITY", 28, { bold: true }),
    cp(YEAR, 24, { before: 80 }),
  ];
}

function sigTable(cols) {
  const w = Math.floor(TEXT_W / cols.length);
  return new Table({ width: { size: w * cols.length, type: WidthType.DXA }, columnWidths: cols.map(() => w),
    borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE },
    rows: [new TableRow({ cantSplit: true, children: cols.map(lines => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: NOB,
      children: [cp("____________________", 22), ...lines.map((l, i) => cp(l, 22, { bold: i === 0 }))] })) })] });
}

function collegeBlock() {
  return [cp("Progressive Education Society's", 26), cp("Modern College of Engineering", 30, { bold: true }),
    cp("Department of Computer Engineering", 26), cp("Shivajinagar, Pune – Pin 411 005", 26, { after: 300 })];
}

function certificatePage() {
  return [
    ...collegeBlock(),
    cp("CERTIFICATE", 32, { bold: true, after: 300 }),
    p("This is to certify that the following students of Final Year Computer Engineering have completed the partial (Semester I) project work entitled **“" + TITLE + "”** under the guidance of " + GUIDE + ".", { spacing: { after: 200 } }),
    ...teamLines(),
    p("This report is submitted in partial fulfilment of the requirements for the degree of Bachelor of Engineering (Computer Engineering) of Savitribai Phule Pune University for the academic year 2026-27.", { spacing: { before: 200, after: 360 } }),
    p("Date: ____________", { spacing: { after: 700 } }),
    sigTable([[GUIDE, "Internal Guide"], [HOD, "Head of Department", "Computer Engineering"], ["External Examiner"]]),
  ];
}

function approvalPage() {
  return [
    new Paragraph({ pageBreakBefore: true, alignment: CC, children: [new TextRun({ text: "PROJECT APPROVAL SHEET", bold: true, size: 32 })], spacing: { after: 300 } }),
    cp("A", 24), cp("Project", 24), cp("on", 24, { after: 200 }),
    cp(TITLE, 26, { bold: true, after: 300 }),
    cp("Is successfully completed by", 24, { after: 200 }),
    ...teamLines(),
    cp("at", 24, { before: 200, after: 200 }),
    cp("Department of Computer Engineering", 26, { bold: true }),
    cp("Modern College of Engineering, Pune – Pin 411 005", 24),
    cp("Savitribai Phule Pune University", 24),
    cp(YEAR, 24, { after: 1100 }),
    sigTable([[GUIDE, "Project Guide"], [HOD, "Head", "Department of Computer Engg."]]),
  ];
}

function frontHeading(t) {
  return new Paragraph({ style: "FrontHeading", pageBreakBefore: true, children: [new TextRun(t)] });
}
const frontText = file => parseFile(fs.readFileSync(path.join(contentDir, file), "utf8"));

// ---------- header / footer ----------
const bodyHeader = new Header({ children: [new Paragraph({ spacing: { after: 0, line: 240 },
  tabStops: [{ type: TabStopType.CENTER, position: Math.round(TEXT_W / 2) }, { type: TabStopType.RIGHT, position: TEXT_W }],
  children: [new TextRun({ text: "\t" + HEAD_TITLE, size: 22 }), new TextRun({ children: ["\t", PageNumber.CURRENT], size: 22 })] })] });
const makeFooter = () => new Footer({ children: [new Paragraph({ alignment: CC, spacing: { after: 0, line: 240 },
  children: [new TextRun({ text: FOOT, size: 20 })] })] });
const emptyHeader = () => new Header({ children: [new Paragraph({ children: [] })] });

// ---------- assemble ----------
const page = (extra = {}) => ({ page: { size: { width: PAGE_W, height: PAGE_H }, margin: M, ...extra } });

const frontChildren = [
  ...certificatePage(),
  ...approvalPage(),
  frontHeading("Acknowledgements"), ...frontText("00_ack.txt"),
  frontHeading("Abstract"), ...frontText("00_abstract.txt"),
  frontHeading("Contents"),
  new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2", useAppliedParagraphOutlineLevel: true }),
  frontHeading("List of Figures"),
  new TableOfContents("Figures", { hyperlink: true, stylesWithLevels: [new StyleLevel("Figure Caption", 1)] }),
  frontHeading("List of Tables"),
  new TableOfContents("Tables", { hyperlink: true, stylesWithLevels: [new StyleLevel("Table Caption", 1)] }),
  frontHeading("List of Abbreviations"), ...frontText("00_abbrev.txt"),
];

const bodyFiles = fs.readdirSync(contentDir).filter(f => /^\d\d_.*\.txt$/.test(f) && !f.startsWith("00_")).sort();
const bodyChildren = [];
for (const f of bodyFiles) bodyChildren.push(...parseFile(fs.readFileSync(path.join(contentDir, f), "utf8")));

const heading = (id, name, size, bold, extra = {}) => ({ id, name, basedOn: "Normal", next: "Normal", quickFormat: true,
  run: { font: FONT, size, bold, italics: false, color: BLACK, ...(extra.run || {}) }, paragraph: extra.paragraph });
const tocStyle = (id, name, left, bold) => ({ id, name, basedOn: "Normal", next: "Normal",
  run: { font: FONT, size: 22, bold, color: BLACK },
  paragraph: { spacing: { before: 0, after: 20, line: 240 }, indent: { left }, tabStops: [{ type: TabStopType.RIGHT, position: TEXT_W, leader: "dot" }] } });
const caption = (id, name, extra) => ({ id, name, basedOn: "Normal", next: "Normal",
  run: { font: FONT, size: 22, bold: true, color: BLACK }, paragraph: { alignment: CC, ...extra } });

const doc = new Document({
  creator: "ArogyaRakshak Project Group C2", title: "ArogyaRakshak — Partial Project Report",
  description: "Partial Project Report, B.E. Computer Engineering, PES MCOE, SPPU, 2026-27",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 24, color: BLACK }, paragraph: { spacing: { after: 100, line: 360 } } } },
    paragraphStyles: [
      heading("Heading1", "Heading 1", 32, true, { run: { allCaps: true }, paragraph: { alignment: CC, spacing: { before: 0, after: 240 }, keepNext: true, outlineLevel: 0 } }),
      heading("Heading2", "Heading 2", 24, true, { paragraph: { spacing: { before: 160, after: 80 }, keepNext: true, keepLines: true, outlineLevel: 1 } }),
      heading("Heading3", "Heading 3", 24, false, { paragraph: { spacing: { before: 120, after: 60 }, keepNext: true, keepLines: true, outlineLevel: 2 } }),
      heading("PhaseHeading", "Phase Heading", 28, true, { paragraph: { spacing: { before: 120, after: 100 }, keepNext: true, outlineLevel: 1 } }),
      heading("FrontHeading", "Front Heading", 32, true, { run: { allCaps: true }, paragraph: { alignment: CC, spacing: { before: 0, after: 280 } } }),
      caption("FigureCaption", "Figure Caption", { spacing: { before: 0, after: 160, line: 240 } }),
      caption("TableCaption", "Table Caption", { spacing: { before: 120, after: 80, line: 240 }, keepNext: true }),
      tocStyle("TOC1", "toc 1", 0, true),
      tocStyle("TOC2", "toc 2", 280, false),
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { run: { font: FONT }, paragraph: { indent: { left: 540, hanging: 280 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { run: { font: FONT }, paragraph: { indent: { left: 1000, hanging: 280 } } } }] },
    { reference: "numbers", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { run: { font: FONT }, paragraph: { indent: { left: 540, hanging: 340 } } } }] },
  ] },
  sections: [
    { properties: page(), children: coverPage() },
    { properties: page(), headers: { default: emptyHeader() }, footers: { default: makeFooter() }, children: frontChildren },
    { properties: page({ pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } }),
      headers: { default: bodyHeader }, footers: { default: makeFooter() }, children: bodyChildren },
  ],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outFile, buf); console.log("wrote", outFile); });
