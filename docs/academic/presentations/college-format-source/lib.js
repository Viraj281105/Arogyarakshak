// Drawing helpers and the college template's slide frames.
// Layout reference: docs/academic/PPT_Term_I.pdf (4:3, title band, three-part footer).
const path = require("path");
const fs = require("fs");
const PptxGenJS = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const ASSETS = path.join(__dirname, "assets");
const THEME = {
  name: "PES MCOE Project",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "15161F", lt1: "FFFFFF", dk2: "19195A", lt2: "F3F4FB",
    accent1: "3333B2", accent2: "0E7C7B", accent3: "2E7D4F",
    accent4: "A86A12", accent5: "B03A48", accent6: "6B4EA2",
    hlink: "3333B2", folHlink: "6B4EA2",
  },
};

const W = 10, H = 7.5;
const FOOT_Y = 7.16;
const TOTAL = { n: 0 };

const pres = new PptxGenJS();
pres.defineLayout({ name: "COLLEGE_4x3", width: W, height: H });
pres.layout = "COLLEGE_4x3";
pres.theme = { headFontFace: "Arial", bodyFontFace: "Arial" };
pres.title = "ArogyaRakshak - BE Project Stage-I";
pres.author = "Group C2, PES Modern College of Engineering";

const C = pres.SchemeColor;
const COL = {
  ink: C.text1, navy: C.text2, white: C.background1, paper: C.background2,
  blue: C.accent1, teal: C.accent2, green: C.accent3, amber: C.accent4, red: C.accent5, purple: C.accent6,
};
const GREY = "5B5E70", LINE = "C9CCE0", MID = "262686";

function footer(total) {
  const seg = (x, w, color) => ({ rect: { x, y: FOOT_Y, w, h: H - FOOT_Y, fill: { color } } });
  const label = (x, w, text, align) => ({
    text: { text, options: { x, y: FOOT_Y, w, h: H - FOOT_Y, fontSize: 9, color: COL.white, align, valign: "middle", margin: 6, isTextBox: true } },
  });
  return [
    seg(0, 3.34, COL.navy), seg(3.34, 3.33, MID), seg(6.67, 3.33, COL.blue),
    label(0, 3.34, "Dept of Comp Engg, PES,MCOE,Pune", "center"),
    label(3.34, 3.33, "ArogyaRakshak  |  Group C2", "center"),
    label(6.72, 2.0, "10-December-2026", "center"),
    { text: { text: `/ ${total}`, options: { x: 9.25, y: FOOT_Y, w: 0.6, h: H - FOOT_Y, fontSize: 9, color: COL.white, align: "left", valign: "middle", margin: 0, isTextBox: true } } },
  ];
}
const slideNo = () => ({ x: 8.72, y: FOOT_Y, w: 0.58, h: H - FOOT_Y, fontSize: 9, color: COL.white, align: "right", valign: "middle" });

function defineLayouts(total) {
  TOTAL.n = total;
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: "FFFFFF" },
    objects: [
      { rect: { x: 0, y: 0, w: W, h: 0.82, fill: { color: COL.blue } } },
      { placeholder: { options: { name: "title", type: "title", x: 0.25, y: 0.1, w: 8.7, h: 0.62, fontSize: 24, color: COL.white, align: "left", valign: "middle", margin: 0 }, text: "" } },
      ...footer(total),
    ],
    slideNumber: slideNo(),
  });
  pres.defineSlideMaster({ title: "COVER", background: { color: "FFFFFF" }, objects: footer(total), slideNumber: slideNo() });
}

// ---------- primitives ----------
function text(s, str, x, y, w, h, o = {}) {
  s.addText(str, { x, y, w, h, fontSize: 12, color: COL.ink, margin: 0, valign: "top", align: "left", isTextBox: true, ...o });
}

function box(s, x, y, w, h, str, o = {}) {
  const { fill = COL.white, tint, line = LINE, lineW = 1, shape = "rect", shadow, radius, dash, ...rest } = o;
  const opts = {
    x, y, w, h, fontSize: 12, color: COL.ink, align: "center", valign: "middle", margin: 3,
    fill: tint === undefined ? { color: fill } : { color: fill, transparency: tint },
    line: line === "none" ? { type: "none" } : { color: line, width: lineW, ...(dash ? { dashType: "dash" } : {}) },
    shape: pres.ShapeType[shape],
    ...rest,
  };
  if (shape === "roundRect") opts.rectRadius = radius === undefined ? 0.06 : radius;
  if (shadow) opts.shadow = { type: "outer", color: "6B6F8F", blur: 5, offset: 2, angle: 90, opacity: 0.22 };
  s.addText(str || "", opts);
}

function line(s, x1, y1, x2, y2, o = {}) {
  const { color = "5B5E70", width = 1.25, arrow = true, dash = false } = o;
  s.addShape(pres.ShapeType.line, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color, width, ...(arrow ? { endArrowType: "triangle" } : {}), ...(dash ? { dashType: "dash" } : {}) },
  });
}

const path_ = (s, pts, o = {}) => {
  for (let i = 0; i < pts.length - 1; i++) {
    line(s, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], { ...o, arrow: i === pts.length - 2 && o.arrow !== false });
  }
};

const iconCache = new Map();
async function iconPng(name, hex) {
  const key = name + hex;
  if (!iconCache.has(key)) {
    if (!fa[name]) throw new Error(`unknown icon ${name}`);
    const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { size: "256", color: `#${hex}` }));
    const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
    iconCache.set(key, "image/png;base64," + png.toString("base64"));
  }
  return iconCache.get(key);
}

// Icon inside a filled circle.
async function badge(s, name, x, y, d, color) {
  s.addShape(pres.ShapeType.ellipse, { x, y, w: d, h: d, fill: { color }, line: { type: "none" } });
  s.addImage({ data: await iconPng(name, "FFFFFF"), x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5, altText: "" });
}

async function icon(s, name, hex, x, y, d) {
  s.addImage({ data: await iconPng(name, hex), x, y, w: d, h: d, altText: "" });
}

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

// Place a picture inside a box without stretching it; returns the drawn rectangle.
function picture(s, name, x, y, w, h, alt, o = {}) {
  const file = path.join(ASSETS, `${name}.png`);
  const px = pngSize(file);
  const k = Math.min(w / px.w, h / px.h);
  const dw = px.w * k, dh = px.h * k;
  const dx = x + (o.left ? 0 : (w - dw) / 2), dy = y + (o.top ? 0 : (h - dh) / 2);
  s.addImage({ path: file, x: dx, y: dy, w: dw, h: dh, altText: alt });
  return { x: dx, y: dy, w: dw, h: dh };
}

// Screenshot in a plain browser window, with a caption below.
function browser(s, name, x, y, w, caption) {
  const file = path.join(ASSETS, `${name}.png`);
  const px = pngSize(file);
  const h = (w * px.h) / px.w;
  box(s, x - 0.03, y, w + 0.06, h + 0.25, "", { shape: "rect", fill: "E8E9F2", line: LINE, shadow: true });
  ["E0665C", "E5B23C", "4FA866"].forEach((c, i) =>
    s.addShape(pres.ShapeType.ellipse, { x: x + 0.06 + i * 0.14, y: y + 0.07, w: 0.08, h: 0.08, fill: { color: c }, line: { type: "none" } }));
  s.addImage({ path: file, x, y: y + 0.22, w, h, altText: caption });
  text(s, caption, x, y + h + 0.3, w, 0.22, { fontSize: 10, color: GREY, align: "center" });
}

function slide(title, section, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section.title });
  s.addText(title, { placeholder: "title" });
  box(s, 9.2, 0.17, 0.48, 0.48, String(section.n), { shape: "ellipse", fill: COL.white, line: "none", color: COL.blue, bold: true, fontSize: 15, margin: 0 });
  if (notes) s.addNotes(notes);
  return s;
}

// One-line message of the slide, under the title band.
function lead(s, str) {
  text(s, str, 0.35, 0.96, 9.3, 0.34, { fontSize: 15, bold: true, color: COL.teal, valign: "middle" });
}

function caption(s, str, y = 6.84) {
  text(s, str, 0.35, y, 9.3, 0.24, { fontSize: 10, color: GREY, align: "center", valign: "middle" });
}

function table(s, rows, x, y, colW, o = {}) {
  const { fontSize = 11, headFill = COL.blue, rowH, highlight = [], boldFirst = false } = o;
  const data = rows.map((r, i) => r.map((c, j) => ({
    text: c,
    options: i === 0
      ? { bold: true, color: COL.white, fill: { color: headFill } }
      : {
        fill: { color: highlight.includes(i) ? "FBF0DA" : i % 2 ? "FFFFFF" : "F3F4FB" },
        bold: boldFirst && j === 0,
      },
  })));
  s.addTable(data, {
    x, y, w: colW.reduce((a, b) => a + b, 0), colW, fontSize, color: COL.ink, valign: "middle",
    border: { type: "solid", pt: 0.75, color: LINE }, margin: [3, 5, 3, 5], ...(rowH ? { rowH } : {}),
  });
}

// Decision ladder: each row is a question (or step) on the left and its exit on the right.
const KIND = {
  ok: { fill: COL.green, line: "2E7D4F" }, ask: { fill: COL.amber, line: "A86A12" },
  stop: { fill: COL.red, line: "B03A48" }, note: { fill: COL.blue, line: "3333B2" },
};
function ladder(s, rows, y0, o = {}) {
  const { rowH = 0.46, gap = 0.19, x = 0.45, w = 5.1, ex = 6.35, ew = 3.2, fontSize = 12 } = o;
  rows.forEach((r, i) => {
    const y = y0 + i * (rowH + gap);
    if (r.q) box(s, x, y, w, rowH, r.q, { shape: "hexagon", fill: COL.blue, tint: 90, line: "3333B2", fontSize });
    else if (r.end) box(s, x, y, w, rowH, r.end, { shape: "roundRect", fill: COL.green, tint: 82, line: "2E7D4F", fontSize, bold: true });
    else box(s, x, y, w, rowH, r.step, { fontSize, line: "5B5E70" });
    if (r.exit) {
      const k = KIND[r.kind || "note"];
      box(s, ex, y, ew, rowH, r.exit, { shape: "roundRect", fill: k.fill, tint: 85, line: k.line, fontSize });
      line(s, x + w, y + rowH / 2, ex, y + rowH / 2);
      text(s, r.on, x + w, y + rowH / 2 - 0.22, ex - x - w, 0.2, { fontSize: 10, bold: true, align: "center", color: GREY });
    }
    if (i < rows.length - 1) {
      line(s, x + w / 2, y + rowH, x + w / 2, y + rowH + gap);
      if (r.next) text(s, r.next, x + w / 2 + 0.08, y + rowH - 0.005, 1.4, gap, { fontSize: 9.5, bold: true, color: GREY, valign: "middle" });
    }
  });
}

function legend(s, y) {
  const items = [["Decision", COL.blue, 90], ["Result", COL.green, 82], ["Asks a person", COL.amber, 85], ["Refusal / failure", COL.red, 85], ["Other path", COL.blue, 85]];
  items.forEach(([label, fill, tint], i) => {
    const x = 0.7 + i * 1.8;
    box(s, x, y + 0.03, 0.26, 0.17, "", { shape: i === 0 ? "hexagon" : "roundRect", radius: 0.04, fill, tint, line: GREY });
    text(s, label, x + 0.33, y, 1.4, 0.23, { fontSize: 10, color: GREY, valign: "middle" });
  });
}

module.exports = {
  pres, THEME, C, COL, GREY, LINE, MID, ASSETS, FOOT_Y, TOTAL,
  defineLayouts, text, box, line, path: path_, badge, icon, picture, browser,
  slide, lead, caption, table, ladder, legend,
};
