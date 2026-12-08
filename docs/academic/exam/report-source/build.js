// ArogyaRakshak C2 preliminary project report (analysis and design), in the department's report format.
// Requires the npm package docx 9.16.2.
// Usage: node build.js <contentDir> <figPngDir> <mockupDir> <logo.png> <out.docx>
const fs = require("fs");
const path = require("path");
const D = require("docx");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, BorderStyle, HeadingLevel, Header, Footer, PageNumber, NumberFormat, TableOfContents, StyleLevel,
  TabStopType, LevelFormat, VerticalAlign, VerticalAlignSection, TableLayoutType, SimpleField, LevelSuffix,
} = D;

const [contentDir, figDir, shotDir, logoFile, outFile] = process.argv.slice(2);
const FONT = "Times New Roman", BLACK = "000000", RULE = "808080", HEAD_FILL = "DCE6F2";
const PAGE_W = 11906, PAGE_H = 16838;
const M = { top: 1000, bottom: 1000, left: 1080, right: 1080, header: 340, footer: 480 };
const TEXT_W = PAGE_W - M.left - M.right;
const CENTER = AlignmentType.CENTER, LEFT = AlignmentType.LEFT, JUST = AlignmentType.JUSTIFIED, RIGHT = AlignmentType.RIGHT;

const TITLE = "ArogyaRakshak: A Multi-Agent AI Decision-Support Platform for Hospital Bill Auditing, Insurance Claim Assistance, Government Scheme Discovery, and Medicine Price Verification";
const TEAM = ["Viraj Jadhao", "Anurag Pawar", "Sanjali Paygude", "Raj Janvekar", "Arya Chandak"];
const ROLL = ["42515", "42540", "42255", "42516", "42507"]; // same order as TEAM
const GUIDE = "Prof. Dr. Deipali V. Gore", HOD = "Prof. Dr. Mrs. S. A. Itkar";
const FOOT = "PESMCOE, Department of Computer Engineering 2026 - 27";

const read = f => fs.readFileSync(path.join(contentDir, f), "utf8").replace(/\r/g, "");
const files = fs.readdirSync(contentDir).filter(f => /^\d\d_.*\.txt$/.test(f)).sort();
const source = files.map(read).join("\n\n");
const refs = new Map(read("refs.txt").split("\n").map(l => l.match(/^\[(\d+)\] (.+)$/)).filter(Boolean).map(m => [+m[1], m[2]]));

// ---------- figure numbers, resolved before layout so text can cite them ----------
const figNo = {};
{
  let ch = 0, n = 0, inShots = false;
  for (const line of source.split("\n")) {
    if (line.startsWith("@chapter")) { ch += 1; n = 0; }
    else if (line.startsWith("!shots")) inShots = true;
    else if (line.startsWith("!endshots")) inShots = false;
    else if (line.startsWith("!figure")) { n += 1; figNo[line.split("|")[0].replace("!figure", "").trim()] = `${ch}.${n}`; }
    else if (inShots && line.includes("|")) { n += 1; figNo[line.split("|")[0].trim()] = `${ch}.${n}`; }
  }
}

// ---------- inline formatting ----------
function runs(text, base = {}) {
  text = text.replace(/\{(\w+)\}/g, (m, k) => { if (!figNo[k]) throw new Error("unknown figure " + k); return figNo[k]; });
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), ...base, italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (text, o = {}) => new Paragraph({ alignment: o.align || JUST, spacing: o.spacing, keepNext: o.keepNext, style: o.style,
  indent: o.indent, pageBreakBefore: o.breakBefore, children: runs(text, o.run || {}) });
const C = (text, size = 24, o = {}) => new Paragraph({ alignment: o.align || CENTER, spacing: { before: o.before || 0, after: o.after || 0, line: 264 },
  children: [new TextRun({ text, size, bold: o.bold, underline: o.underline ? {} : undefined })] });

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function image(file, widthIn, maxHeightIn, alt) {
  const { w, h } = pngSize(file);
  let wpx = widthIn * 96, hpx = wpx * h / w;
  if (maxHeightIn && hpx > maxHeightIn * 96) { hpx = maxHeightIn * 96; wpx = hpx * w / h; }
  return new ImageRun({ type: "png", data: fs.readFileSync(file), transformation: { width: Math.round(wpx), height: Math.round(hpx) },
    altText: { title: alt, description: alt, name: path.basename(file) } });
}
const findImage = name => {
  for (const d of [figDir, shotDir]) { const f = path.join(d, name + ".png"); if (fs.existsSync(f)) return f; }
  throw new Error("missing image " + name);
};

// ---------- captions with automatic numbering ----------
let chapterNo = 0, figN = 0, tabN = 0, eqN = 0, listInstance = 0;
const caption = (kind, n, text, style, o = {}) => new Paragraph({ style, keepNext: o.keepNext, children: [
  new TextRun(kind + " "), new SimpleField("STYLEREF 1 \\s", String(chapterNo)), new TextRun("."),
  new SimpleField(`SEQ ${kind} \\* ARABIC \\s 1`, String(n)), new TextRun(": "), ...runs(text)] });

function figure(name, text, widthIn) {
  figN += 1;
  return [
    new Paragraph({ alignment: CENTER, keepNext: true, spacing: { before: 80, after: 40, line: 240 }, children: [image(findImage(name), widthIn, 8.4, text)] }),
    caption("Figure", figN, text, "FigureCaption"),
  ];
}

const NONE = { style: BorderStyle.NONE, size: 0, color: "auto" };
const NOB = { top: NONE, bottom: NONE, left: NONE, right: NONE };
const TNOB = { ...NOB, insideHorizontal: NONE, insideVertical: NONE };

function shotGrid(items) {
  const half = Math.floor(TEXT_W / 2);
  const rows = [];
  for (let i = 0; i < items.length; i += 2) {
    rows.push(new TableRow({ cantSplit: true, children: items.slice(i, i + 2).map(([name, text]) => {
      figN += 1;
      return new TableCell({ width: { size: half, type: WidthType.DXA }, borders: NOB, margins: { left: 60, right: 60, top: 0, bottom: 0 },
        verticalAlign: VerticalAlign.BOTTOM, children: [
          new Paragraph({ alignment: CENTER, keepNext: true, spacing: { before: 60, after: 40, line: 240 }, children: [image(findImage(name), 3.25, 2.75, text)] }),
          caption("Figure", figN, text, "FigureCaption")] });
    }) }));
  }
  return [new Table({ width: { size: half * 2, type: WidthType.DXA }, columnWidths: [half, half], borders: TNOB, rows, layout: TableLayoutType.FIXED })];
}

function grid(widths, rows, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cw = widths.map(x => Math.floor(TEXT_W * x / total));
  cw[cw.length - 1] += TEXT_W - cw.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: RULE };
  return new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: cw, layout: TableLayoutType.FIXED,
    rows: rows.map((cells, ri) => new TableRow({ tableHeader: o.header && ri === 0, cantSplit: true,
      children: cells.map((txt, ci) => new TableCell({ width: { size: cw[ci], type: WidthType.DXA },
        shading: o.header && ri === 0 ? { type: ShadingType.CLEAR, fill: HEAD_FILL, color: "auto" } : undefined,
        margins: { top: o.pad || 30, bottom: o.pad || 30, left: 90, right: 90 }, verticalAlign: VerticalAlign.CENTER,
        borders: { top: border, bottom: border, left: border, right: border },
        children: [new Paragraph({ alignment: LEFT, keepNext: rows.length <= 12 && ri < rows.length - 1, spacing: { before: 0, after: 0, line: 240 },
          children: runs(txt, { size: 21, bold: o.header && ri === 0 ? true : undefined }) })] })) })) });
}
function tableBlock(text, widths, rows) {
  tabN += 1;
  return [caption("Table", tabN, text, "TableCaption", { keepNext: true }), grid(widths, rows, { header: true }),
    new Paragraph({ spacing: { before: 0, after: 0, line: 200 }, children: [] })];
}

// A long table: header repeats on every page; a cell containing ^ is merged into the cell above it.
function dataTable(text, widths, rows) {
  tabN += 1;
  const total = widths.reduce((a, b) => a + b, 0);
  const cw = widths.map(x => Math.floor(TEXT_W * x / total));
  cw[cw.length - 1] += TEXT_W - cw.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: RULE };
  const span = (r, c) => { let n = 1; while (rows[r + n] && rows[r + n][c] === "^") n++; return n; };
  const table = new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: cw, layout: TableLayoutType.FIXED,
    rows: rows.map((cells, ri) => new TableRow({ tableHeader: ri === 0, cantSplit: true,
      children: cells.flatMap((txt, ci) => txt === "^" ? [] : [new TableCell({ width: { size: cw[ci], type: WidthType.DXA },
        rowSpan: span(ri, ci), shading: ri === 0 ? { type: ShadingType.CLEAR, fill: HEAD_FILL, color: "auto" } : undefined,
        margins: { top: 40, bottom: 40, left: 80, right: 80 }, verticalAlign: VerticalAlign.TOP,
        borders: { top: border, bottom: border, left: border, right: border },
        children: txt.split("<br>").map(t => new Paragraph({ alignment: LEFT, spacing: { before: 0, after: 0, line: 240 },
          // rows of one module stay on one page, so a merged cell is never cut
          keepNext: rows[ri + 1] !== undefined && rows[ri + 1][0] === "^", children: runs(t, { size: 21, bold: ri === 0 ? true : undefined }) })) })]) })) });
  return [caption("Table", tabN, text, "TableCaption", { keepNext: true }), table,
    new Paragraph({ spacing: { before: 0, after: 0, line: 200 }, children: [] })];
}

// ---------- markup ----------
const splitRow = l => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(s => s.trim());
const H = (level, text) => new Paragraph({ heading: level === 1 ? HeadingLevel.HEADING_2 : HeadingLevel.HEADING_3,
  numbering: { reference: "headings", level }, children: runs(text) });

const front = [];       // acknowledgement
const listed = [];      // abstract, lists, abbreviations
const chapters = [];    // { title, body: [] }
let target = null;
const lines = source.split("\n");
let para = [], currentList = null, paperList = null;
const flush = () => { if (para.length) { target.push(P(para.join(" "))); para = []; } };

for (let i = 0; i < lines.length; i++) {
  const line = lines[i].trimEnd();
  let m;
  if (!line.trim()) { flush(); currentList = null; continue; }
  if ((m = line.match(/^@front\s+(.+)$/))) { flush(); target = front; target.push(new Paragraph({ style: "FrontHeading", pageBreakBefore: target.length > 0, children: [new TextRun(m[1])] })); continue; }
  if ((m = line.match(/^@frontlisted\s+(.+)$/))) {
    flush(); target = listed;
    target.push(new Paragraph({ style: "FrontListed", pageBreakBefore: true, children: [new TextRun(m[1])] })); continue;
  }
  if (line === "@lof" || line === "@lot") {
    flush(); target = listed;
    const fig = line === "@lof";
    target.push(new Paragraph({ style: "FrontListed", pageBreakBefore: true, children: [new TextRun(fig ? "List of Figures" : "List of Tables")] }));
    target.push(new TableOfContents(fig ? "Figures" : "Tables", { hyperlink: true, stylesWithLevels: [new StyleLevel(fig ? "Figure Caption" : "Table Caption", 4)] }));
    continue;
  }
  if ((m = line.match(/^@chapter\s+(.+)$/))) {
    flush(); chapterNo += 1; figN = tabN = eqN = 0;
    chapters.push({ title: m[1], body: [] }); target = chapters[chapters.length - 1].body; continue;
  }
  if ((m = line.match(/^### (.+)$/))) { flush(); target.push(H(2, m[1])); continue; }
  if ((m = line.match(/^## (.+)$/))) { flush(); target.push(H(1, m[1])); continue; }
  if ((m = line.match(/^!figure\s+(\S+)\s*\|\s*(.+?)\s*\|\s*([\d.]+)\s*$/))) { flush(); target.push(...figure(m[1], m[2], +m[3])); continue; }
  if (line === "!shots") {
    flush(); const items = [];
    while (lines[++i].trim() !== "!endshots") items.push(splitRow(lines[i]));
    target.push(...shotGrid(items)); continue;
  }
  if ((m = line.match(/^!datatable\s+(.+?)\s*\|\s*([\d,\s]+)$/))) {
    flush(); const rows = [];
    while (i + 1 < lines.length && lines[i + 1].startsWith("|")) rows.push(splitRow(lines[++i]));
    target.push(...dataTable(m[1], m[2].split(",").map(Number), rows)); continue;
  }
  if ((m = line.match(/^!table\s+(.+?)\s*\|\s*([\d,\s]+)$/))) {
    flush(); const rows = [];
    while (i + 1 < lines.length && lines[i + 1].startsWith("|")) rows.push(splitRow(lines[++i]));
    target.push(...tableBlock(m[1], m[2].split(",").map(Number), rows)); continue;
  }
  if ((m = line.match(/^!eq\s+(.+)$/))) {
    flush(); eqN += 1;
    target.push(new Paragraph({ spacing: { before: 40, after: 100 }, keepLines: true, indent: { left: 360 },
      tabStops: [{ type: TabStopType.RIGHT, position: TEXT_W }],
      children: [new TextRun({ text: m[1], size: 22, italics: true }), new TextRun({ text: `\t(${chapterNo}.${eqN})`, size: 22 })] }));
    continue;
  }
  if (line === "!names") {
    flush(); TEAM.forEach((n, k) => target.push(C(n, 24, { align: RIGHT, before: k ? 0 : 360 }))); continue;
  }
  if (line === "!abbr") {
    flush();
    while (i + 1 < lines.length && lines[i + 1].includes("|")) {
      const [term, full] = splitRow(lines[++i]);
      target.push(new Paragraph({ alignment: LEFT, spacing: { before: 0, after: 60, line: 252 },
        tabStops: [{ type: TabStopType.LEFT, position: 3000, leader: "dot" }],
        children: [new TextRun({ text: term, bold: true }), new TextRun("\t "), new TextRun(full)] }));
    }
    continue;
  }
  if ((m = line.match(/^!paper\s+(\d+)\s*\|\s*(.+)$/))) {
    flush();
    if (!refs.has(+m[1])) throw new Error("no reference " + m[1]);
    if (!paperList) paperList = ++listInstance;
    target.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: paperList }, alignment: JUST, keepNext: true,
      spacing: { before: 100, after: 40 }, children: [...runs(refs.get(+m[1])), new TextRun(` (Reference [${m[1]}])`)] }));
    target.push(P("**Summary:** " + m[2], { indent: { left: 540 }, spacing: { before: 0, after: 100 } })); continue;
  }
  if (line === "!blanktable") {
    flush(); const rows = [];
    while (i + 1 < lines.length && lines[i + 1].includes("|")) rows.push([lines[++i].split("|")[0].trim(), ""]);
    target.push(grid([45, 55], rows, { pad: 220 })); continue;
  }
  if (line === "!references") {
    flush();
    for (const [n, t] of refs) target.push(new Paragraph({ alignment: LEFT, spacing: { before: 0, after: 30, line: 228 },
      indent: { left: 620, hanging: 620 }, tabStops: [{ type: TabStopType.LEFT, position: 620 }], children: [new TextRun(`[${n}]\t`), ...runs(t)] }));
    continue;
  }
  if ((m = line.match(/^- (.+)$/))) {
    flush(); target.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, alignment: JUST, spacing: { before: 0, after: 40 }, children: runs(m[1]) })); continue;
  }
  if ((m = line.match(/^(\d+)\) (.+)$/))) {
    flush(); if (currentList === null || m[1] === "1") currentList = ++listInstance;
    target.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: currentList }, alignment: JUST, spacing: { before: 0, after: 40 }, children: runs(m[2]) })); continue;
  }
  para.push(line.trim());
}
flush();

// every reference must be cited, and every citation must exist
{
  const cited = new Set();
  const body = source.replace(/^!paper\s+(\d+).*$/gm, "[$1]");
  for (const m of body.matchAll(/\[(\d+)\](?:–\[(\d+)\])?/g)) {
    const a = +m[1], b = m[2] ? +m[2] : a;
    for (let n = a; n <= b; n++) cited.add(n);
  }
  const uncited = [...refs.keys()].filter(n => !cited.has(n)), unknown = [...cited].filter(n => !refs.has(n));
  if (uncited.length || unknown.length) console.log("uncited:", uncited, "unknown:", unknown);
}

// ---------- cover and certificate ----------
const logo = (before = 0, after = 0) => new Paragraph({ alignment: CENTER, spacing: { before, after, line: 240 },
  children: [image(logoFile, 1.18, null, "P.E.S. Modern College of Engineering logo")] });

// Name and roll number (digits only) in two aligned columns, centred on the page.
function teamTable(size) {
  const w = [2800, 1100];
  return new Table({ alignment: CENTER, width: { size: 3900, type: WidthType.DXA }, columnWidths: w, borders: TNOB,
    rows: TEAM.map((n, i) => new TableRow({ children: [n, ROLL[i]].map((t, k) =>
      new TableCell({ width: { size: w[k], type: WidthType.DXA }, borders: NOB, children: [C(t, size, { align: k ? RIGHT : LEFT })] })) })) });
}

const cover = [
  C("A PRELIMINARY PROJECT REPORT ON", 24, { before: 200, after: 360 }),
  C(TITLE, 34, { bold: true, after: 400 }),
  C("SUBMITTED TO THE SAVITRIBAI PHULE PUNE UNIVERSITY,", 28), C("PUNE IN THE PARTIAL FULFILLMENT OF THE", 28),
  C("REQUIREMENTS FOR THE AWARD OF THE DEGREE", 28), C("OF", 28, { before: 120, after: 120 }),
  C("BACHELOR OF ENGINEERING", 28, { bold: true }), C("(COMPUTER ENGINEERING)", 28, { bold: true, after: 240 }),
  C("SUBMITTED BY", 28, { after: 80 }),
  teamTable(28),
  C("UNDER THE GUIDANCE OF", 28, { before: 300 }), C(GUIDE, 28, { after: 240 }),
  logo(0, 300),
  C("DEPARTMENT OF COMPUTER ENGINEERING", 28), C("P.E.S MODERN COLLEGE OF ENGINEERING", 28), C("PUNE - 411005.", 28),
  C("SAVITRIBAI PHULE PUNE UNIVERSITY", 28, { bold: true }), C("[2026 - 27]", 28),
];

function signatures() {
  const w = [Math.floor(TEXT_W * 0.33), Math.floor(TEXT_W * 0.42), 0];
  w[2] = TEXT_W - w[0] - w[1];
  const cols = [[`(${GUIDE})`, "Internal Guide"], [`(${HOD})`, "Head", "Department of Computer Engineering"], ["External Examiner"]];
  return new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w, borders: TNOB,
    rows: [new TableRow({ cantSplit: true, children: cols.map((c, k) => new TableCell({ width: { size: w[k], type: WidthType.DXA }, borders: NOB,
      children: c.map(t => C(t, 22)) })) })] });
}

const certificate = [
  logo(200, 240),
  C("Progressive Education Society's", 28), C("Modern College of Engineering", 28, { bold: true }),
  C("Department of Computer Engineering", 28), C("Shivajinagar, Pune - 411005.", 28, { after: 480 }),
  C("CERTIFICATE", 28, { bold: true, underline: true, after: 360 }),
  P(`This is to certify that the following students of Final Year Computer Engineering of PES's, Modern College of Engineering have successfully completed the preliminary analysis and design of project entitled **“${TITLE}”** under the guidance of ${GUIDE}.`),
  P("The Group Members are:", { spacing: { before: 120, after: 80 } }),
  teamTable(24),
  P("This is in partial fulfillment of the award of the degree Bachelor of Computer Engineering of Savitribai Phule Pune University.", { spacing: { before: 280, after: 480 } }),
  P("Date:", { spacing: { after: 1100 } }),
  signatures(),
];

const contents = [
  new Paragraph({ style: "FrontHeading", pageBreakBefore: true, children: [new TextRun("Contents")] }),
  new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-3", stylesWithLevels: [new StyleLevel("Front Listed", 1)] }),
];

// ---------- headers, footers, sections ----------
const emptyHeader = () => new Header({ children: [new Paragraph({ spacing: { after: 0 }, children: [] })] });
const emptyFooter = () => new Footer({ children: [new Paragraph({ spacing: { after: 0 }, children: [] })] });
const rule = { style: BorderStyle.SINGLE, size: 4, color: RULE, space: 4 };
const bodyHeader = () => new Header({ children: [new Paragraph({ alignment: LEFT, border: { bottom: rule }, spacing: { after: 0, line: 240 },
  children: [new TextRun({ text: "ArogyaRakshak", bold: true })] })] });
const footCell = (width, align, run) => new TableCell({ width: { size: width, type: WidthType.DXA },
  borders: { ...NOB, top: { style: BorderStyle.SINGLE, size: 4, color: RULE } }, margins: { top: 60, bottom: 0, left: 0, right: 0 },
  verticalAlign: VerticalAlign.CENTER, children: [new Paragraph({ alignment: align, spacing: { before: 0, after: 0, line: 240 }, children: [new TextRun(run)] })] });
const pageFooter = () => {
  const w = [TEXT_W - 900, 900];
  return new Footer({ children: [
    new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w, borders: TNOB, layout: TableLayoutType.FIXED,
      rows: [new TableRow({ cantSplit: true, children: [footCell(w[0], LEFT, { text: FOOT }), footCell(w[1], RIGHT, { children: [PageNumber.CURRENT], bold: true })] })] }),
    new Paragraph({ spacing: { before: 0, after: 0, line: 240 }, run: { size: 2 }, children: [] })] });
};

const size = { width: PAGE_W, height: PAGE_H };
const plain = children => ({ properties: { page: { size, margin: M } }, headers: { default: emptyHeader() }, footers: { default: emptyFooter() }, children });
const box = { style: BorderStyle.DOUBLE, size: 12, color: BLACK, space: 14 };

const chapterSections = chapters.flatMap((c, k) => [
  { properties: { verticalAlign: VerticalAlignSection.BOTTOM,
      page: { size, margin: M, ...(k === 0 ? { pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } : {}),
        borders: { pageBorders: { offsetFrom: "page" }, pageBorderTop: box, pageBorderBottom: box, pageBorderLeft: box, pageBorderRight: box } } },
    headers: { default: emptyHeader() }, footers: { default: pageFooter() },
    children: [
      new Paragraph({ style: "DividerNumber", children: [new SimpleField("SEQ Divider \\* ARABIC", String(k + 1)), new TextRun(".")] }),
      new Paragraph({ heading: HeadingLevel.HEADING_1, numbering: { reference: "headings", level: 0 }, children: [new TextRun(c.title)] }),
    ] },
  { properties: { page: { size, margin: M } }, headers: { default: bodyHeader() }, footers: { default: pageFooter() }, children: c.body },
]);

const style = (id, name, run, paragraph) => ({ id, name, basedOn: "Normal", next: "Normal", quickFormat: true,
  run: { font: FONT, color: BLACK, ...run }, paragraph });
const toc = (n, left, tab, bold, before = 0) => style("TOC" + n, "toc " + n, { size: 22, bold }, {
  spacing: { before, after: 0, line: 240 }, indent: { left },
  tabStops: [...(tab ? [{ type: TabStopType.LEFT, position: tab }] : []), { type: TabStopType.RIGHT, position: TEXT_W, leader: n === 1 ? "none" : "dot" }] });
const bigHeading = (extra = {}) => ({ alignment: CENTER, spacing: { before: 400, after: 480, line: 240 }, keepNext: true, ...extra });

const doc = new Document({
  creator: "ArogyaRakshak Project Group C2", title: "ArogyaRakshak — Preliminary Project Report",
  description: "Preliminary project report, B.E. Computer Engineering, PES MCOE, SPPU, 2026-27",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 24, color: BLACK }, paragraph: { spacing: { after: 100, line: 276, lineRule: "auto" } } } },
    paragraphStyles: [
      style("Heading1", "Heading 1", { size: 50, bold: true }, { alignment: RIGHT, spacing: { before: 0, after: 600, line: 240 }, keepNext: true, outlineLevel: 0 }),
      style("Heading2", "Heading 2", { size: 32, bold: true }, { spacing: { before: 200, after: 120, line: 240 }, keepNext: true, keepLines: true, outlineLevel: 1 }),
      style("Heading3", "Heading 3", { size: 28, bold: true }, { spacing: { before: 140, after: 80, line: 240 }, keepNext: true, keepLines: true, outlineLevel: 2 }),
      style("DividerNumber", "Divider Number", { size: 144, bold: true }, { alignment: RIGHT, spacing: { before: 0, after: 240, line: 240 } }),
      style("FrontHeading", "Front Heading", { size: 50, bold: true }, bigHeading()),
      style("FrontListed", "Front Listed", { size: 50, bold: true }, bigHeading()),
      style("FigureCaption", "Figure Caption", { size: 22 }, { alignment: CENTER, spacing: { before: 0, after: 140, line: 240 } }),
      style("TableCaption", "Table Caption", { size: 22 }, { alignment: CENTER, spacing: { before: 120, after: 80, line: 240 }, keepNext: true }),
      toc(1, 0, 400, true, 140), toc(2, 280, 900, false), toc(3, 900, 1750, false), toc(4, 0, 0, false, 40),
    ],
  },
  numbering: { config: [
    { reference: "headings", levels: [
      // The chapter number is printed large on its own line of the divider page, so the list label itself is hidden there.
      { level: 0, format: LevelFormat.DECIMAL, text: "%1", suffix: LevelSuffix.NOTHING, alignment: LEFT, style: { run: { size: 2, color: "FFFFFF" } } },
      { level: 1, format: LevelFormat.DECIMAL, text: "%1.%2", alignment: LEFT, style: { paragraph: { indent: { left: 720, hanging: 720 } } } },
      { level: 2, format: LevelFormat.DECIMAL, text: "%1.%2.%3", alignment: LEFT, style: { paragraph: { indent: { left: 900, hanging: 900 } } } }] },
    { reference: "bullets", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: LEFT, style: { run: { font: FONT }, paragraph: { indent: { left: 540, hanging: 280 } } } }] },
    { reference: "numbers", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: LEFT, style: { run: { font: FONT }, paragraph: { indent: { left: 540, hanging: 340 } } } }] },
  ] },
  sections: [
    plain(cover),
    plain(certificate),
    // Acknowledgement to the abbreviations: one roman sequence.
    { properties: { page: { size, margin: M, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
      headers: { default: emptyHeader() }, footers: { default: pageFooter() }, children: [...front, ...contents, ...listed] },
    ...chapterSections,
  ],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outFile, buf); console.log("wrote", outFile); });
