// Builds the college-format deck. See README.md in this folder.
// Usage: node build.js <output.pptx> <path to the pptx skill's apply_theme.js>
const L = require("./lib");
const { pres, THEME, COL, GREY, LINE, MID, text, box, line, badge, icon, picture, browser, lead, caption, table, ladder, legend } = L;
const NOTES = require("./notes");

const [OUT, APPLY_THEME] = process.argv.slice(2);
if (!OUT || !APPLY_THEME) throw new Error("usage: node build.js <output.pptx> <apply_theme.js>");

// The fifteen sections of the college template, in its order.
const SEC = [
  "Introduction", "Literature Review", "Need / Objective and Scope", "Problem Statement",
  "Architectural Diagram/s", "Mathematical Model with formula", "Features (Functionality, details of Algorithm)",
  "Use Case Diagram", "Class Diagram", "System Specification", "Data Sets", "Expected Results",
  "Conclusion", "Paper Published", "References",
].map((title, i) => ({ n: i + 1, title }));
const S = (n) => SEC[n - 1];

const builders = [];
const add = (section, fn) => builders.push({ section, fn });
const firstSlideOf = (n) => builders.findIndex((b) => b.section === n) + 1;

// ================= Title =================
add(0, async () => {
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Title and contents" });
  box(s, 0.25, 0.28, 9.5, 1.55, "", { shape: "roundRect", radius: 0.1, fill: COL.blue, line: "none", shadow: true });
  box(s, 0.45, 0.52, 1.05, 1.05, "", { shape: "ellipse", fill: COL.white, line: "none" });
  picture(s, "app_logo", 0.55, 0.62, 0.85, 0.85, "ArogyaRakshak project logo");
  text(s, "ArogyaRakshak", 1.7, 0.4, 7.85, 0.55, { fontSize: 30, bold: true, color: COL.white, align: "center", valign: "middle" });
  text(s, "A Multi-Agent AI Decision-Support Platform for Hospital Bill Auditing, Insurance Claim Assistance, Government Scheme Discovery, and Medicine Price Verification",
    1.7, 0.98, 7.85, 0.76, { fontSize: 13, color: COL.white, align: "center", valign: "middle" });

  const members = [["Name of Student", "Roll No.", "PRN"], ["Viraj Jadhao", "42515", "72311928H"], ["Anurag Pawar", "42540", "72312281E"],
    ["Sanjali Paygude", "42255", "72312308L"], ["Raj Janvekar", "42516", "72311969E"], ["Arya Chandak", "42507", "72311658L"]];
  s.addTable(members.map((r, i) => r.map((c) => ({ text: c, options: i === 0 ? { bold: true, color: COL.blue } : {} }))), {
    x: 2.3, y: 2.02, w: 5.4, colW: [2.6, 1.2, 1.6], rowH: 0.255, fontSize: 13, color: COL.ink, align: "center", valign: "middle",
    border: { type: "none" }, margin: 0,
  });
  text(s, [{ text: "Guide - ", options: {} }, { text: "Prof. Dr. Deipali V. Gore", options: { bold: true } }], 0.5, 3.68, 9, 0.34, { fontSize: 16, align: "center", valign: "middle" });
  text(s, "Project Stage-I", 0.5, 4.1, 9, 0.28, { fontSize: 13, bold: true, color: COL.blue, align: "center" });
  picture(s, "college_logo", 4.35, 4.68, 1.3, 1.4, "PES Modern College of Engineering, Pune - official logo");
  text(s, "PES Modern College of Engineering, Pune\nDepartment of Computer Engineering\nSavitribai Phule Pune University, 2026-27",
    0.5, 6.18, 9, 0.84, { fontSize: 13, align: "center", valign: "middle" });
});

// ================= Contents =================
add(0, async () => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Title and contents" });
  s.addText("Contents", { placeholder: "title" });
  SEC.forEach((sec, i) => {
    const col = i < 8 ? 0 : 1;
    const x = col ? 5.2 : 0.45, y = 1.15 + (i - col * 8) * 0.72;
    const target = firstSlideOf(sec.n);
    box(s, x, y, 4.35, 0.56, "", { shape: "roundRect", fill: COL.paper, line: "none" });
    box(s, x + 0.1, y + 0.08, 0.4, 0.4, String(sec.n), { shape: "ellipse", fill: COL.blue, line: "none", color: COL.white, bold: true, fontSize: 12, margin: 0 });
    s.addText([{ text: sec.title, options: { hyperlink: { slide: target } } }], { x: x + 0.62, y, w: 3.2, h: 0.56, fontSize: 12, color: COL.ink, valign: "middle", margin: 0, isTextBox: true });
    text(s, String(target), x + 3.82, y, 0.4, 0.56, { fontSize: 11, color: GREY, align: "right", valign: "middle" });
  });
  text(s, "Slide numbers on the right; each title is a link.", 5.2, 6.4, 4.35, 0.5, { fontSize: 10, color: GREY, align: "center", valign: "middle" });
});

// ================= 1 Introduction =================
add(1, async () => {
  const s = L.slide("Introduction", S(1));
  lead(s, "One patient journey: five questions, one module for each");
  const steps = [
    ["FaIndianRupeeSign", "Before admission", "Am I covered?", "SchemeSetu", COL.teal],
    ["FaFileLines", "Pre-authorisation", "Is the request complete?", "DaaviSetu", COL.purple],
    ["FaCapsules", "Pharmacy", "Above the ceiling price?", "DawaCheck", COL.blue],
    ["FaReceipt", "Discharge", "Does the bill differ from reference?", "BillNyay", COL.green],
    ["FaShieldHalved", "Claim denied", "Is there a ground to dispute?", "BimaNyay", COL.amber],
  ];
  line(s, 1.25, 2.0, 8.75, 2.0, { color: LINE, width: 3, arrow: false });
  for (let i = 0; i < steps.length; i++) {
    const [ic, when, q, mod, color] = steps[i];
    const x = 0.35 + i * 1.87;
    await badge(s, ic, x + 0.52, 1.6, 0.8, color);
    box(s, x, 2.6, 1.8, 1.75, "", { shape: "roundRect", fill: COL.paper, line: "none" });
    text(s, when, x, 2.72, 1.8, 0.3, { bold: true, fontSize: 12.5, align: "center" });
    text(s, q, x + 0.1, 3.07, 1.6, 0.65, { fontSize: 12, align: "center", color: GREY, valign: "middle" });
    box(s, x + 0.18, 3.85, 1.44, 0.34, mod, { shape: "roundRect", radius: 0.17, fill: color, line: "none", color: COL.white, bold: true, fontSize: 11.5 });
    line(s, x + 0.9, 4.35, x + 0.9, 4.75, { color: LINE });
  }
  box(s, 0.35, 4.77, 9.3, 0.62, "Kadi, the shared case layer, links all five modules (read, redact, extract, resolve, consent)", { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, fontSize: 13.5, bold: true });
  box(s, 0.35, 5.65, 2.5, 1.2, "~43.4%", { shape: "roundRect", fill: COL.teal, tint: 88, line: "none", color: COL.teal, bold: true, fontSize: 34 });
  text(s, "of India's total health expenditure was paid out of pocket (National Health Accounts 2022-23). The rules that protect the patient are public, but scattered.", 3.05, 5.65, 6.6, 1.2, { fontSize: 14, valign: "middle" });
});

add(1, async () => {
  const s = L.slide("Introduction", S(1));
  lead(s, "Why such a system is needed");
  const cards = [
    ["FaMagnifyingGlass", "Information gap", "Rates, ceiling prices and claim rules sit in separate government documents.", COL.green],
    ["FaFileLines", "Hard documents", "Bills and denial letters are itemised, abbreviated and legalistic.", COL.blue],
    ["FaLink", "Fragmented tools", "Each portal answers one question and does not read the patient's papers.", COL.amber],
    ["FaLock", "Privacy risk", "Medical documents should not be kept just because they were checked.", COL.red],
  ];
  for (let i = 0; i < 4; i++) {
    const [ic, h, body, color] = cards[i];
    const x = 0.35 + (i % 2) * 4.72, y = 1.55 + Math.floor(i / 2) * 1.95;
    box(s, x, y, 4.58, 1.75, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    await badge(s, ic, x + 0.22, y + 0.28, 0.66, color);
    text(s, h, x + 1.1, y + 0.28, 3.3, 0.35, { fontSize: 16, bold: true });
    text(s, body, x + 1.1, y + 0.7, 3.25, 0.9, { fontSize: 13, color: GREY });
  }
  box(s, 0.35, 5.7, 9.3, 1.1, "Proposed idea: upload your own document once, get an explained check with its source, and a next step. When the evidence is missing, the system says so.",
    { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 15, color: COL.navy, bold: true, margin: 12 });
});

// ================= 2 Literature review =================
const LIT_HEAD = ["No.", "Title", "Authors, publication, year", "Technique / method", "Remark"];
const LIT_W = [0.5, 2.55, 2.15, 2.0, 2.1];
const LIT = [
  ["1†", "AI in healthcare: Simplifying medical reports for enhanced patient comprehension", "Rahulprasath et al., ETCC 2025 (base paper)", "OCR, retrieval and LLM summaries of reports", "English, one document, passive"],
  ["2", "AI-backed OCR in healthcare", "D. Gîfu, Procedia Computer Science 207, 2022", "OCR on handwritten medical notes", "No patient advocacy"],
  ["3", "A comparative analysis of OCR models for extracting and classifying texts in natural scenes", "Prakash et al., IAES IJ-AI 14(2), 2025", "Compares OCR models for scene text", "Not medical bills; no rule checks"],
  ["4", "Medical prescription classification: a NLP-based approach", "Carchiolo et al., FedCSIS 2019", "NLP classification of prescriptions", "Classification only; no price check"],
  ["5", "Fraud detection in healthcare claims using ML: a systematic review", "du Preez et al., AI in Medicine 160, 2025", "Review of machine learning for claim fraud", "Payer side, institutional data"],
  ["6", "Fraud detection in healthcare billing and claims", "Azad and William, IJSRA 13(02), 2024", "Fraud detection in billing and claims", "Not a tool for the patient"],
  ["7", "LLMs vs human for classifying clinical documents", "Mustafa et al., Int. J. Medical Informatics 195, 2025", "LLMs against humans on clinical documents", "LLM output needs checking"],
  ["8", "Analyzing health insurance claims on different timescales to predict days in hospital", "Xie et al., J. Biomedical Informatics 60, 2016", "Predicts hospital days from claims", "Needs structured insurer data"],
  ["9", "A survey on NLP and applications in insurance", "Ly et al., preprint, 2020", "Survey of NLP in insurance", "Insurer-side processes"],
  ["10", "L3Cube-IndicSBERT", "Deode et al., PACLIC 2023", "Sentence embeddings for Indian languages", "A component; thresholds need care"],
  ["11", "Aksharantar", "Madhani et al., arXiv, 2022", "Indic transliteration data and models", "Candidate for later transliteration"],
];

add(2, async () => {
  const s = L.slide("Literature Survey (1/2)", S(2));
  lead(s, "Common gap: work serves hospitals or insurers, one document type, mostly English");
  table(s, [LIT_HEAD, ...LIT.slice(0, 6)], 0.35, 1.45, LIT_W, { fontSize: 11, rowH: [0.45, 0.76, 0.7, 0.76, 0.7, 0.7, 0.7], highlight: [1] });
  caption(s, "Table 1: Literature survey.   † Base paper (DOI 10.1109/ETCC65847.2025.11108371): record not yet confirmed on IEEE Xplore.");
});

add(2, async () => {
  const s = L.slide("Literature Survey (2/2)", S(2));
  lead(s, "Claims analytics, language models and Indian-language components");
  table(s, [LIT_HEAD, ...LIT.slice(6)], 0.35, 1.45, LIT_W, { fontSize: 11, rowH: [0.45, 0.76, 0.76, 0.7, 0.7, 0.7] });
  box(s, 0.35, 5.8, 9.3, 0.8, "What we take from the survey: extract first and ground every statement; keep OCR and model uncertainty visible; compare with published rates instead of learning from institutional data.",
    { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 12.5, margin: 10 });
  caption(s, "Table 2: Literature survey (continued)");
});

add(2, async () => {
  const s = L.slide("Literature Review: Existing Systems", S(2));
  lead(s, "Each existing service answers one part of the journey");
  const heads = ["Reads my documents", "Bill audit", "Pre-auth", "Denial check", "Scheme check", "Medicine price", "Hindi / Marathi"];
  const rows = [
    ["PM-JAY beneficiary portal", "----Y-H"], ["IRDAI Bima Bharosa", "---H--H"], ["NPPA Pharma Sahi Daam", "-----Y-"],
    ["Jan Aushadhi Sugam", "-----HH"], ["E-pharmacy apps", "H----HH"], ["Insurer / TPA apps", "H-YH--H"],
    ["Payer billing analytics", "HH-----"], ["ArogyaRakshak (proposed)", "YHYYYYH"],
  ];
  const mark = (c) => c === "Y" ? { text: "●", options: { color: COL.green, fontSize: 17 } }
    : c === "H" ? { text: "◐", options: { color: COL.amber, fontSize: 17 } } : { text: "–", options: { color: GREY } };
  const data = [["", ...heads].map((t) => ({ text: t, options: { bold: true, color: COL.white, fill: { color: COL.blue }, fontSize: 10.5 } }))];
  rows.forEach(([name, flags], i) => {
    const ours = i === rows.length - 1;
    const fill = { color: ours ? "DCEFE3" : i % 2 ? "F3F4FB" : "FFFFFF" };
    data.push([{ text: name, options: { bold: true, align: "left", fill } },
      ...[...flags].map((c) => { const m = mark(c); return { text: m.text, options: { ...m.options, fill } }; })]);
  });
  s.addTable(data, { x: 0.35, y: 1.45, w: 9.3, colW: [2.38, 1.06, 0.97, 0.97, 0.97, 0.97, 0.99, 0.99], rowH: [0.6, ...Array(8).fill(0.54)], fontSize: 12, color: COL.ink, align: "center", valign: "middle", border: { type: "solid", pt: 0.75, color: LINE }, margin: 4 });
  caption(s, "● yes    ◐ partial or small subset    – no.    Public descriptions as surveyed on 4 November 2026; not re-tested.", 6.62);
});

// ================= 3 Need / objective / scope =================
add(3, async () => {
  const s = L.slide("Need / Objective and Scope", S(3));
  lead(s, "Need: turn public rules into an explained check on the patient's own document");
  const objectives = [
    "Read documents without keeping the file", "Link entities across documents; ask if unsure",
    "Compare bills and prices with public data", "Check denials and schemes with cited rules",
    "Draft letters and forms for human review", "Measure the pipelines with repeatable tests",
    "Offer web and mobile clients with Hindi and Marathi text",
  ];
  text(s, "Objectives", 0.35, 1.45, 5, 0.3, { fontSize: 15, bold: true });
  objectives.forEach((o, i) => {
    const y = 1.85 + i * 0.72;
    box(s, 0.35, y + 0.08, 0.44, 0.44, String(i + 1), { shape: "ellipse", fill: COL.blue, line: "none", color: COL.white, bold: true, fontSize: 13, margin: 0 });
    box(s, 0.95, y, 4.55, 0.6, o, { shape: "roundRect", fill: COL.paper, line: "none", align: "left", fontSize: 12.5, margin: 9 });
  });
  const scope = async (y, h, ic, color, title, items) => {
    box(s, 5.75, y, 3.9, h, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    await badge(s, ic, 5.92, y + 0.14, 0.42, color);
    text(s, title, 6.45, y + 0.14, 3, 0.42, { fontSize: 15, bold: true, color, valign: "middle" });
    text(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })), 5.92, y + 0.68, 3.65, h - 0.76, { fontSize: 12, paraSpaceAfter: 3 });
  };
  await scope(1.45, 2.75, "FaCheck", COL.green, "In scope", ["Bill audit against a CGHS subset", "Medicine price against NPPA ceilings", "Pre-authorisation preparation", "Denial check and draft letters", "PM-JAY and MJPJAY rules", "Web app and mobile client"]);
  await scope(4.4, 2.45, "FaXmark", COL.red, "Out of scope", ["Diagnosis or treatment advice", "Legal advice, or filing with insurers or portals", "A health record vault", "Final claim or eligibility decisions", "Other health schemes"]);
});

// ================= 4 Problem statement =================
add(4, async () => {
  const s = L.slide("Problem Statement", S(4));
  lead(s, "One platform, five connected concerns, no finding without evidence");
  box(s, 0.35, 1.45, 9.3, 2.35, "", { shape: "roundRect", fill: COL.paper, line: "3333B2", lineW: 1.5 });
  text(s, "To design and develop a decision-support platform that reads a signed-in person's own healthcare documents once, without retaining the files, and, with the person's consent, produces evidence-grounded outputs on five concerns. Every finding states the rule and data behind it, and no finding is produced when the evidence does not support one.",
    0.6, 1.6, 8.8, 2.05, { fontSize: 16, valign: "middle", color: COL.navy });
  const five = [
    ["FaReceipt", "Bill audit", "Line by line against dated CGHS rates", COL.green],
    ["FaFileLines", "Pre-authorisation", "Readiness of the cashless request", COL.purple],
    ["FaShieldHalved", "Claim denial", "IRDAI Master Circular provisions, drafted escalations", COL.amber],
    ["FaUsers", "Scheme eligibility", "Provisional PM-JAY and MJPJAY assessment", COL.teal],
    ["FaCapsules", "Medicine price", "Per unit against NPPA ceilings", COL.blue],
  ];
  for (let i = 0; i < 5; i++) {
    const [ic, h, body, color] = five[i];
    const x = 0.35 + i * 1.88;
    box(s, x, 4.1, 1.78, 2.05, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    await badge(s, ic, x + 0.62, 4.24, 0.54, color);
    text(s, h, x + 0.05, 4.86, 1.68, 0.32, { fontSize: 12, bold: true, align: "center", color });
    text(s, body, x + 0.1, 5.22, 1.58, 0.85, { fontSize: 11, align: "center", color: GREY });
  }
  box(s, 0.35, 6.35, 9.3, 0.55, "Today the user would face five separate tools and retype the same facts five times.", { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, fontSize: 13 });
});

// ================= 5 Architecture =================
add(5, async () => {
  const s = L.slide("Architectural Diagram/s (1/2)", S(5));
  lead(s, "Layered architecture: thin clients, one API, independent domain packages");
  const band = (y, h, label) => box(s, 0.35, y, 1.45, h, label, { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, bold: true, fontSize: 12 });
  band(1.45, 0.65, "Clients");
  box(s, 1.95, 1.45, 3.8, 0.65, "Web: Next.js 16, React 19", { fill: COL.blue, tint: 90, line: "3333B2", fontSize: 13 });
  box(s, 5.85, 1.45, 3.8, 0.65, "Mobile: Expo SDK 52", { fill: COL.blue, tint: 90, line: "3333B2", fontSize: 13 });
  line(s, 3.85, 2.12, 3.85, 2.52); line(s, 7.75, 2.12, 7.75, 2.52);
  text(s, "HTTPS, JSON, server-sent events", 4.25, 2.18, 3.1, 0.25, { fontSize: 10.5, color: GREY, align: "center" });
  band(2.54, 0.95, "FastAPI\n(one process)");
  [["Access gate", "session, owner, consent"], ["Routes", "/api/v1/<module>"], ["Services", "shared use cases"], ["Jobs", "processing, progress"]].forEach(([a, b], i) =>
    box(s, 1.95 + i * 1.94, 2.54, 1.86, 0.95, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 10.5, color: GREY } }], { line: "5B5E70", fontSize: 12.5 }));
  line(s, 5.8, 3.5, 5.8, 3.82);
  band(3.84, 0.85, "Domain\npackages");
  [["BillNyay", "audit, appeal", COL.green], ["DawaCheck", "price", COL.blue], ["DaaviSetu", "pre-auth", COL.purple], ["BimaNyay", "denial", COL.amber], ["SchemeSetu", "eligibility", COL.teal]].forEach(([a, b, color], i) =>
    box(s, 1.95 + i * 1.55, 3.84, 1.5, 0.85, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 10.5 } }], { fill: color, line: "none", color: COL.white, fontSize: 12.5 }));
  line(s, 5.8, 4.7, 5.8, 5.02);
  band(5.04, 0.75, "Shared layer");
  box(s, 1.95, 5.04, 7.7, 0.75, "Kadi: text and OCR, redaction, extraction, entity resolution, case context", { fill: COL.navy, tint: 90, line: "19195A", bold: true, fontSize: 13 });
  line(s, 5.8, 5.8, 5.8, 6.1);
  band(6.12, 0.62, "Data");
  box(s, 1.95, 6.12, 3.8, 0.62, "PostgreSQL 16", { shape: "can", fill: COL.green, tint: 88, line: "2E7D4F", fontSize: 12.5 });
  box(s, 5.85, 6.12, 3.8, 0.62, "Packaged public reference data", { shape: "can", fill: COL.green, tint: 88, line: "2E7D4F", fontSize: 12.5 });
  caption(s, "Figure 1: Proposed system architecture");
});

add(5, async () => {
  const s = L.slide("Architectural Diagram/s (2/2)", S(5));
  lead(s, "Deployment and data boundary: what runs where, and what may leave the machine");
  box(s, 0.35, 1.45, 5.9, 4.55, "", { shape: "roundRect", radius: 0.1, fill: COL.paper, line: "3333B2", lineW: 1.5 });
  text(s, "Local machine: Docker Compose", 0.55, 1.55, 5.5, 0.3, { fontSize: 13, bold: true, color: COL.blue });
  const node = (y, title, sub, color) => box(s, 0.75, y, 3.0, 0.95, [{ text: title, options: { bold: true, breakLine: true } }, { text: sub, options: { fontSize: 10.5 } }], { shape: "roundRect", fill: color, line: "none", color: COL.white, fontSize: 13, shadow: true });
  node(2.0, "web container", "Next.js 16", COL.blue);
  node(3.4, "api container (1 process)", "FastAPI + domain packages + Kadi", COL.navy);
  node(4.8, "postgres container", "PostgreSQL 16", COL.green);
  line(s, 2.25, 2.95, 2.25, 3.4); line(s, 2.25, 4.35, 2.25, 4.8);
  const keeps = ["File read in memory, then dropped", "Stored excerpt is masked", "Checks run on local data", "IndicSBERT local, off by default"];
  for (let i = 0; i < keeps.length; i++) {
    await badge(s, "FaCheck", 4.0, 2.1 + i * 0.9, 0.34, COL.green);
    text(s, keeps[i], 4.45, 2.0 + i * 0.9, 1.7, 0.55, { fontSize: 11.5, valign: "middle" });
  }
  box(s, 7.0, 2.2, 2.65, 1.65, [{ text: "Groq API (optional)", options: { bold: true, breakLine: true } }, { text: "openai/gpt-oss-120b. Identifiers must be masked before text is sent.", options: { fontSize: 11 } }], { shape: "roundRect", fill: COL.amber, tint: 88, line: "A86A12", dash: true, fontSize: 13, margin: 7 });
  box(s, 7.0, 4.15, 2.65, 1.25, [{ text: "Gmail API (optional)", options: { bold: true, breakLine: true } }, { text: "Account mail only.", options: { fontSize: 11 } }], { shape: "roundRect", fill: COL.amber, tint: 88, line: "A86A12", dash: true, fontSize: 13, margin: 7 });
  line(s, 6.25, 3.0, 7.0, 3.0, { dash: true }); line(s, 6.25, 4.78, 7.0, 4.78, { dash: true });
  text(s, "only if key set", 6.3, 3.08, 0.68, 0.4, { fontSize: 9.5, color: GREY, align: "center" });
  box(s, 0.35, 6.18, 9.3, 0.52, "Default configuration: no external service is needed.", { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, fontSize: 13 });
  caption(s, "Figure 2: Deployment architecture");
});

// ================= 6 Mathematical model =================
// "x_{i}" marks a subscript.
function eq(str, o = {}) {
  const runs = [];
  str.split(/(_\{[^}]*\})/).filter(Boolean).forEach((part) => {
    if (part.startsWith("_{")) runs.push({ text: part.slice(2, -1), options: { fontFace: "Cambria", subscript: true, ...o } });
    else runs.push({ text: part, options: { fontFace: "Cambria", ...o } });
  });
  return runs;
}

add(6, async () => {
  const s = L.slide("Mathematical Model (1/2)", S(6));
  lead(s, "The system as a set of inputs, outputs, functions and constraints");
  text(s, eq("S = { I, O, F, C }"), 0.35, 1.42, 9.3, 0.55, { fontSize: 28, bold: true, align: "center", color: COL.navy });
  const cols = [
    ["I", "Inputs", ["d : uploaded documents", "q : facts the user enters", "R : dated reference tables", "Ω : rules"], COL.blue],
    ["O", "Outputs", ["E : linked entities", "A : audit findings", "V : verdicts", "L : draft letters", "X : explanations"], COL.green],
    ["F", "Functions", ["f_{1} : extract", "f_{2} : resolve", "f_{3} : audit", "f_{4} : price", "f_{5} : denial", "f_{6} : scheme", "f_{7} : draft"], COL.navy],
    ["C", "Constraints", ["consent before sharing", "file never retained", "abstain without evidence", "case expires in 90 days"], COL.amber],
  ];
  cols.forEach(([k, h, items, color], i) => {
    const x = 0.35 + i * 2.35;
    box(s, x, 2.15, 2.22, 3.35, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    box(s, x + 0.83, 2.3, 0.56, 0.56, k, { shape: "ellipse", fill: color, line: "none", color: COL.white, bold: true, fontSize: 18, margin: 0 });
    text(s, h, x, 2.94, 2.22, 0.32, { fontSize: 14, bold: true, align: "center" });
    const runs = [];
    items.forEach((it, j) => {
      const r = eq(it);
      if (j < items.length - 1) r[r.length - 1].options.breakLine = true;
      runs.push(...r);
    });
    text(s, runs, x + 0.1, 3.35, 2.02, 2.05, { fontSize: 12.5, align: "center" });
  });
  box(s, 0.35, 5.7, 4.58, 1.1, [{ text: "Success", options: { bold: true, color: COL.green, breakLine: true } }, { text: "A finding with a cited source, or an explicit abstention." }], { shape: "roundRect", fill: COL.green, tint: 90, line: "none", fontSize: 13, margin: 8 });
  box(s, 5.07, 5.7, 4.58, 1.1, [{ text: "Complexity", options: { bold: true, color: COL.blue, breakLine: true } }, { text: "All operations are polynomial (the problem is in class P)." }], { shape: "roundRect", fill: COL.blue, tint: 90, line: "none", fontSize: 13, margin: 8 });
});

add(6, async () => {
  const s = L.slide("Mathematical Model (2/2)", S(6));
  lead(s, "Formulae used by the checks");
  const rows = [
    ["Similarity", "sim = 1 − d_{Lev}(a, b) / max(|a|, |b|)", "normalised names"],
    ["Match confidence", "c = 1 − Π (1 − w_{i} s_{i}),   w = (0.9, 0.7, 0.5)", "noisy-OR: lexical, phonetic, semantic"],
    ["Reference amount", "R_{j} = rate_{j} × q_{j}", "q must be stated for per-day, per-visit"],
    ["Line deviation", "δ_{j} = (charged_{j} − R_{j}) / R_{j} × 100", "per compared line"],
    ["Above reference", "S = max(Σ charged − Σ R, 0)", "compared lines only"],
    ["Price flag", "u = amount / n;  flag iff u > round(1.05 · c, 2)", "c is the NPPA ceiling price"],
    ["Ground A (moratorium)", "g_{1} = PED ∧ (cover ≥ 60 months) ∧ ¬fraud", "BimaNyay"],
    ["Ground B (no term cited)", "g_{2} = ¬clause_cited", "BimaNyay"],
    ["Draft score", "(fact + cite + logic + tone − halluc) / 4", "clamped; approve at 80 or more"],
    ["Evaluation metrics", "P = TP/(TP+FP)   R = TP/(TP+FN)   F1 = 2PR/(P+R)", "used in evaluation"],
  ];
  rows.forEach(([name, formula, note], i) => {
    const y = 1.45 + i * 0.525;
    box(s, 0.35, y, 9.3, 0.47, "", { shape: "roundRect", fill: i % 2 ? "FFFFFF" : "F3F4FB", line: LINE });
    text(s, name, 0.5, y, 1.95, 0.47, { fontSize: 12, bold: true, color: COL.blue, valign: "middle" });
    text(s, eq(formula), 2.5, y, 4.55, 0.47, { fontSize: 13.5, valign: "middle" });
    text(s, note, 7.1, y, 2.45, 0.47, { fontSize: 10, color: GREY, valign: "middle" });
  });
});

// ================= 7 Features and algorithms =================
add(7, async () => {
  const s = L.slide("Features: Functionality and Algorithms", S(7));
  lead(s, "Features of the proposed system, and what is left for later");
  const done = [
    ["Document reading", "PDF text layer; EasyOCR for images"], ["Entity resolution", "lexical, phonetic, optional semantic"],
    ["Bill matching and audit", "whole words, synonyms, rate basis"], ["Medicine price check", "name phonetics, unit-price basis"],
    ["Denial rules and tracker", "two cited grounds, deadlines"], ["Scheme eligibility", "rules with a reasoning trace"],
    ["Appeal drafting chain", "five agents; templates without a key"], ["Security and privacy", "password hashing, masking, PDF HMAC"],
  ];
  const todo = [
    ["Analysis of the insurer's reason", "free text of the denial letter"], ["Devanagari OCR on real documents", "with measured error rates"],
    ["Full CGHS and NPPA ingestion", "beyond the curated subsets"], ["Layout-aware bill extraction", "needs labelled bills"],
    ["Policy retrieval", "cited passages in answers"], ["IndicXlit transliteration", "cross-script name matching"],
    ["Verified insurer forms", "only from verified copies"], ["Voice intake", "regional languages"],
  ];
  const column = async (x, title, ic, color, items) => {
    box(s, x, 1.45, 4.58, 5.0, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    await badge(s, ic, x + 0.18, 1.58, 0.44, color);
    text(s, title, x + 0.75, 1.58, 3.6, 0.44, { fontSize: 15, bold: true, color, valign: "middle" });
    items.forEach(([a, b], i) => {
      const y = 2.15 + i * 0.52;
      box(s, x + 0.12, y, 4.34, 0.47, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { color: GREY, fontSize: 10 } }], { shape: "roundRect", fill: color, tint: 92, line: "none", align: "left", fontSize: 11.5, margin: 6 });
    });
  };
  await column(0.35, "In this project", "FaCheck", COL.green, done);
  await column(5.07, "Later scope", "FaClock", COL.amber, todo);
  caption(s, "No model is trained by the team: pre-trained OCR, an optional language model and optional sentence embeddings.", 6.66);
});

add(7, async () => {
  const s = L.slide("Algorithm 1: Document Ingestion", S(7));
  lead(s, "One upload: validate, de-duplicate, read, extract, resolve, check");
  ladder(s, [
    { q: "Signed in, own case, allowed type and size?", exit: "401 / 403 / 415 / 413", on: "no", kind: "stop", next: "yes" },
    { q: "Same file digest already in this case?", exit: "“Duplicate”: not re-processed", on: "yes", next: "no" },
    { q: "Text found (PDF text layer, or image OCR)?", exit: "Job FAILED with the reason", on: "no", kind: "stop", next: "yes" },
    { q: "Groq key set and its reply valid?", exit: "Local heuristic parser", on: "no", next: "yes / continue" },
    { step: "Resolve entities; keep a masked excerpt, not the file", exit: "Ask the user", on: "unsure", kind: "ask" },
    { q: "OCR confidence too low?", exit: "A person transcribes it", on: "yes", kind: "ask", next: "no" },
    { q: "Consent stored on the case?", exit: "Module checks not run", on: "no", next: "yes" },
    { end: "Run audit, price and scheme checks; job COMPLETED" },
  ], 1.42, { rowH: 0.44, gap: 0.17 });
  legend(s, 6.42);
});

add(7, async () => {
  const s = L.slide("Algorithm 2: Entity Resolution (Kadi)", S(7));
  lead(s, "Is this mention something the case already holds? Merge, ask, or keep apart");
  ladder(s, [
    { q: "Candidate of the same type in this case?", exit: "NEW entity", on: "no", next: "yes" },
    { q: "Conflict (e.g. 500 mg against 650 mg)?", exit: "NEW: kept apart", on: "yes", next: "no" },
    { q: "c ≥ 0.90 and all three guards pass?", exit: "MERGE and keep the alias", on: "yes", kind: "ok", next: "no" },
    { q: "c ≥ 0.70, or high semantic, weak structure?", exit: "ASK the user", on: "yes", kind: "ask", next: "no" },
    { end: "NEW entity" },
  ], 1.45, { rowH: 0.5, gap: 0.22 });
  box(s, 0.35, 5.1, 9.3, 0.62, eq("c = 1 − (1 − 0.9·lexical)(1 − 0.7·phonetic)(1 − 0.5·semantic)", { color: COL.white }), { shape: "roundRect", fill: COL.navy, line: "none", fontSize: 17 });
  [["Guard 1", "structural support ≥ 0.75"], ["Guard 2", "c without semantic ≥ 0.90"], ["Guard 3", "no second candidate ≥ 0.90"]].forEach(([a, b], i) =>
    box(s, 0.35 + i * 3.14, 5.86, 3.02, 0.72, [{ text: a, options: { bold: true, color: COL.blue, breakLine: true } }, { text: b }], { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 12 }));
});

add(7, async () => {
  const s = L.slide("Algorithm 3: Hospital Bill Audit (BillNyay)", S(7));
  lead(s, "Matching will refuse far more readily than it guesses");
  ladder(s, [
    { q: "Exact or whole-word match to a CGHS row?", exit: "NOT BENCHMARKED", on: "no", next: "yes" },
    { q: "Best rows agree on rate, unit and bundling?", exit: "Refuse: ambiguous", on: "no", kind: "stop", next: "yes" },
    { q: "Item normally included in a package?", exit: "FLAG: whole charge", on: "yes", kind: "ask", next: "no" },
    { q: "Needed count (days, visits) stated?", exit: "NOT BENCHMARKED", on: "no", next: "yes / not needed" },
    { q: "Charged more than rate × count?", exit: "FLAG: difference + source", on: "yes", kind: "ask", next: "no" },
    { end: "Within benchmark" },
  ], 1.45, { rowH: 0.5, gap: 0.22 });
  box(s, 0.35, 5.82, 9.3, 0.74, "Totals use compared lines only. “Above reference” is not a finding of overcharging: CGHS rates are a reference, not a cap on private hospitals.", { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 12.5, margin: 8 });
});

add(7, async () => {
  const s = L.slide("Algorithm 4: Five-Agent Appeal Chain", S(7));
  lead(s, "Separate agents pass typed objects; a judge may ask for revision");
  const agents = [["Auditor", "denial facts", "LLM"], ["Clinician", "necessity rationale", "LLM"], ["Regulatory", "law library", "rules"], ["Barrister", "draft letter", "LLM"], ["Judge", "score and critique", "rules"]];
  agents.forEach(([a, b, kind], i) => {
    const x = 0.35 + i * 1.91;
    box(s, x + 0.57, 1.55, 0.52, 0.52, String(i + 1), { shape: "ellipse", fill: COL.blue, line: "none", color: COL.white, bold: true, fontSize: 15, margin: 0 });
    box(s, x, 2.25, 1.66, 1.1, [{ text: a, options: { bold: true, fontSize: 15, breakLine: true } }, { text: b, options: { fontSize: 11, color: GREY } }], { shape: "roundRect", line: "3333B2", lineW: 1.5, shadow: true });
    box(s, x + 0.33, 3.5, 1.0, 0.32, kind, { shape: "roundRect", radius: 0.16, fill: kind === "LLM" ? COL.purple : COL.teal, line: "none", color: COL.white, bold: true, fontSize: 11 });
    if (i < 4) line(s, x + 1.66, 2.8, x + 1.91, 2.8);
  });
  L.path(s, [[8.82, 3.85], [8.82, 4.15], [6.9, 4.15], [6.9, 3.85]], { color: "A86A12" });
  text(s, "revise, at most 2 times", 6.6, 4.2, 2.6, 0.26, { fontSize: 11, bold: true, color: COL.amber, align: "center" });
  line(s, 3.09, 3.85, 3.09, 4.55);
  box(s, 0.35, 4.57, 5.5, 0.55, "Consensus vote over agents 1-3 (shown, does not block)", { shape: "roundRect", fill: COL.blue, tint: 88, line: "3333B2", fontSize: 12.5 });
  L.path(s, [[9.45, 3.66], [9.75, 3.66], [9.75, 5.25], [1.9, 5.25], [1.9, 5.55]]);
  box(s, 0.35, 5.57, 3.35, 0.7, "Human clinician statement annexed verbatim (if any)", { line: "5B5E70", fontSize: 12 });
  box(s, 4.0, 5.57, 2.3, 0.7, "PDF compiled", { line: "5B5E70", fontSize: 12.5 });
  box(s, 6.6, 5.57, 3.05, 0.7, "SHA-256 + HMAC; saved", { shape: "roundRect", fill: COL.green, tint: 82, line: "2E7D4F", fontSize: 12.5, bold: true });
  line(s, 3.7, 5.92, 4.0, 5.92); line(s, 6.3, 5.92, 6.6, 5.92);
  text(s, "Without a model key, letter templates will be used; the user reviews every draft.", 0.35, 6.42, 9.3, 0.28, { fontSize: 11.5, color: GREY, align: "center" });
});

add(7, async () => {
  const s = L.slide("Algorithms 5-8: The Other Four Modules", S(7));
  lead(s, "Each module: what it checks, what it gives, and when it stops or asks");
  const rows = [
    ["DawaCheck", COL.blue, "Match name, strength and form", "Work out what the amount pays for", "Unit price against ceiling + GST", "Medicine or price basis unknown"],
    ["BimaNyay", COL.amber, "User states the denial facts", "Apply two cited grounds", "Verdict, drafts and deadlines", "A needed fact is missing"],
    ["SchemeSetu", COL.teal, "Consent and a medical need", "PM-JAY and MJPJAY rules", "Verdict with reasoning trace", "PM-JAY: verification needed"],
    ["DaaviSetu", COL.purple, "Fields typed or extracted", "Readiness checklist", "PDF and ZIP for review", "Fields or clinical facts missing"],
  ];
  ["Module", "Takes", "Checks", "Gives", "Stops or asks when"].forEach((h, i) =>
    text(s, h, [0.35, 2.0, 3.93, 5.86, 7.82][i], 1.48, [1.4, 1.65, 1.65, 1.7, 1.83][i], 0.3, { fontSize: 12, bold: true, align: "center", color: i === 4 ? COL.red : COL.navy }));
  rows.forEach(([name, color, a, b, c, stop], i) => {
    const y = 1.88 + i * 1.19;
    box(s, 0.35, y, 1.4, 0.98, name, { shape: "roundRect", fill: color, line: "none", color: COL.white, bold: true, fontSize: 13 });
    box(s, 2.0, y, 1.65, 0.98, a, { line: "5B5E70", fontSize: 11.5 });
    box(s, 3.93, y, 1.65, 0.98, b, { line: "5B5E70", fontSize: 11.5 });
    box(s, 5.86, y, 1.7, 0.98, c, { shape: "roundRect", fill: COL.green, tint: 85, line: "2E7D4F", fontSize: 11.5, bold: true });
    box(s, 7.82, y, 1.83, 0.98, stop, { shape: "roundRect", fill: COL.amber, tint: 87, line: "A86A12", fontSize: 11.5 });
    [[1.75, 2.0], [3.65, 3.93], [5.58, 5.86]].forEach(([x1, x2]) => line(s, x1, y + 0.49, x2, y + 0.49));
    line(s, 7.56, y + 0.49, 7.82, y + 0.49, { dash: true, color: "A86A12" });
  });
});

// ================= 8 Use case =================
add(8, async () => {
  const s = L.slide("Use Case Diagram", S(8));
  lead(s, "The patient is the main actor; a reviewer handles what a machine should not decide");
  box(s, 1.55, 1.42, 6.9, 5.35, "", { line: "19195A", fill: COL.white });
  text(s, "ArogyaRakshak", 1.55, 1.46, 6.9, 0.24, { fontSize: 11, bold: true, align: "center", color: COL.navy });
  const uc = (x, y, label, rev) => box(s, x, y, 2.35, 0.5, label, { shape: "ellipse", fontSize: 11, fill: rev ? COL.teal : COL.blue, tint: rev ? 85 : 92, line: rev ? "0E7C7B" : "3333B2", margin: 0 });
  const left = ["Sign up / sign in", "Create case, consent", "Upload document", "Audit hospital bill", "Check medicine price", "Check scheme", "Delete case / account"];
  const right = ["Check claim denial", "Draft appeal / grievance", "Prepare pre-auth form", "Track actions", "Confirm clinical facts", "Transcribe unclear text", "Approve safety rules"];
  const actor = (x, y, name) => {
    s.addShape(pres.ShapeType.ellipse, { x: x - 0.13, y, w: 0.26, h: 0.26, line: { color: "15161F", width: 1.5 }, fill: { color: "FFFFFF" } });
    const o = { arrow: false, color: "15161F", width: 1.5 };
    line(s, x, y + 0.26, x, y + 0.66, o); line(s, x - 0.22, y + 0.38, x + 0.22, y + 0.38, o);
    line(s, x, y + 0.66, x - 0.2, y + 0.98, o); line(s, x, y + 0.66, x + 0.2, y + 0.98, o);
    text(s, name, x - 0.65, y + 1.02, 1.3, 0.25, { fontSize: 12, bold: true, align: "center" });
  };
  const assoc = { arrow: false, color: "8A8DA6", width: 0.9 };
  left.forEach((t, i) => { const y = 1.82 + i * 0.7; uc(1.75, y, t); line(s, 4.1, y + 0.25, 4.78, 3.9, assoc); });
  right.forEach((t, i) => {
    const y = 1.82 + i * 0.7, rev = i >= 4;
    uc(5.9, y, t, rev);
    if (!rev) line(s, 5.9, y + 0.25, 5.22, 3.9, assoc);
    else line(s, 8.25, y + 0.25, 9.0, 5.2, assoc);
  });
  actor(5.0, 3.4, "Patient");
  actor(9.25, 4.75, "Reviewer");
  const ext = (x, y, label) => box(s, x, y, 1.15, 0.62, label, { dash: true, line: "A86A12", fill: COL.amber, tint: 90, fontSize: 11 });
  ext(0.25, 1.75, "«actor»\nGmail (optional)");
  ext(8.7, 2.3, "«actor»\nGroq LLM (optional)");
  line(s, 1.4, 2.06, 1.75, 2.07, { ...assoc, dash: true });
  line(s, 8.25, 2.77, 8.7, 2.61, { ...assoc, dash: true });
  caption(s, "Figure 3: UML use case diagram");
});

add(8, async () => {
  const s = L.slide("Sequence Diagram: Upload and Processing", S(8));
  lead(s, "The upload returns at once; a background job does the work");
  const X = [1.15, 3.1, 5.05, 7.0, 8.85];
  ["Patient app", "FastAPI route", "Background job", "Kadi / package", "PostgreSQL"].forEach((n, i) => {
    box(s, X[i] - 0.8, 1.45, 1.6, 0.5, n, { shape: "roundRect", fill: [COL.blue, COL.navy, COL.purple, COL.teal, COL.green][i], line: "none", color: COL.white, bold: true, fontSize: 12 });
    line(s, X[i], 1.95, X[i], 6.75, { arrow: false, dash: true, color: "A9ACC4" });
  });
  const msg = [
    [0, 1, "POST .../upload"], [1, 4, "check owner, digest; save job"], [1, 0, "202 + job id", true], [1, 2, "start job"],
    [0, 1, "GET .../stream (SSE)"], [2, 3, "parse_document, extract"], [3, 2, "text, entities", true], [2, 3, "resolve and attach"],
    [2, 4, "save entities, digest; drop file"], [2, 3, "run auto triggers"], [1, 0, "progress, completed", true],
  ];
  msg.forEach(([a, b, label, ret], i) => {
    const y = 2.35 + i * 0.41;
    line(s, X[a], y, X[b], y, { dash: !!ret, color: "15161F", width: 1 });
    const mid = a === 1 && b === 4 ? (X[2] + X[3]) / 2 : a === 2 && b === 4 ? (X[2] + X[4]) / 2 : (X[a] + X[b]) / 2;
    const w = Math.max(Math.abs(X[b] - X[a]) - 0.1, 1.85);
    text(s, label, mid - w / 2, y - 0.23, w, 0.2, { fontSize: 10.5, align: "center" });
  });
  caption(s, "Figure 4: UML sequence diagram. The file exists only in memory.");
});

// ================= 9 Class diagram =================
add(9, async () => {
  const s = L.slide("Class Diagram: Core Persistent Classes", S(9));
  lead(s, "A case is the centre: owner, documents, entities and module records");
  const cls = (x, y, w, name, attrs, color) => {
    box(s, x, y, w, 0.38, name, { fill: color, line: "none", color: COL.white, bold: true, fontSize: 11.5 });
    box(s, x, y + 0.38, w, 0.22 * attrs.length + 0.1, attrs.join("\n"), { line: "8A8DA6", align: "left", valign: "top", fontSize: 10.5, margin: 5 });
  };
  cls(0.35, 1.5, 2.2, "kadi_users", ["+ id : PK", "+ email", "+ password_hash"], COL.navy);
  cls(3.75, 1.5, 2.5, "kadi_cases", ["+ id : PK", "+ owner_user_id : FK", "+ consent_opt_in", "+ expires_at", "+ total_charged"], COL.blue);
  cls(7.35, 1.5, 2.3, "kadi_entities", ["+ id : PK", "+ type, name, value", "+ meta : JSON"], COL.teal);
  cls(0.35, 3.35, 2.2, "kadi_sessions", ["+ user_id : FK", "+ token_hash", "+ expires_at"], COL.navy);
  cls(7.35, 3.05, 2.3, "kadi_case_documents", ["+ case_id : FK", "+ sha256", "+ extension"], COL.teal);
  cls(7.35, 4.55, 2.3, "kadi_resolution_decisions", ["+ case_id : FK", "+ action", "+ confidence"], COL.teal);
  cls(0.35, 5.45, 2.3, "billnyay_appeals", ["+ case_id : FK", "+ sha256_hash", "+ hmac_signature"], COL.green);
  cls(2.9, 5.45, 2.1, "daavisetu_claims", ["+ case_id : FK", "+ diagnosis", "+ estimated_cost"], COL.purple);
  cls(5.2, 5.45, 1.95, "bimanyay_cases", ["+ case_id : FK", "+ outcome", "+ primary_grounds"], COL.amber);
  const o = { arrow: false, color: "15161F", width: 1.1 };
  const card = (str, x, y) => text(s, str, x, y, 0.5, 0.2, { fontSize: 10.5, bold: true, align: "center" });
  line(s, 2.55, 1.9, 3.75, 1.9, o); card("1", 2.55, 1.66); card("0..*", 3.22, 1.66);
  line(s, 1.45, 2.64, 1.45, 3.35, o); card("1", 1.45, 2.68); card("0..*", 1.45, 3.1);
  line(s, 6.25, 1.9, 7.35, 1.9, o); card("*", 6.25, 1.66); card("*", 6.9, 1.66);
  text(s, "via" + String.fromCharCode(10) + "kadi_case_" + String.fromCharCode(10) + "entities", 6.3, 1.96, 1.0, 0.5, { fontSize: 9.5, color: GREY, align: "center" });
  L.path(s, [[6.25, 2.5], [6.9, 2.5], [6.9, 3.5], [7.35, 3.5]], o); card("1", 6.22, 2.53); card("0..*", 6.9, 3.26);
  L.path(s, [[6.9, 3.5], [6.9, 5.0], [7.35, 5.0]], o); card("0..*", 6.9, 4.76);
  line(s, 4.6, 3.1, 4.6, 5.05, o); card("1", 4.6, 3.16);
  line(s, 1.5, 5.05, 6.15, 5.05, o);
  [1.5, 3.95, 6.15].forEach((x) => { line(s, x, 5.05, x, 5.45, o); card("0..*", x, 5.18); });
  caption(s, "Figure 7: Class / entity-relationship diagram (core classes)", 6.86);
});

// ================= 10 System specification =================
add(10, async () => {
  const s = L.slide("System Specifications", S(10));
  lead(s, "Proposed environment: software with versions, and hardware");
  table(s, [
    ["Software", "Technology and version"],
    ["Operating system", "Windows 10/11, Ubuntu 22.04+, macOS"],
    ["Backend", "Python 3.11, FastAPI 0.148.0, Uvicorn 0.34.3, Pydantic ≥ 2.0"],
    ["Database", "PostgreSQL 16, SQLAlchemy 2.0.38 (async), Alembic 1.14.0"],
    ["Documents", "PyMuPDF ≥ 1.23, EasyOCR ≥ 1.7.1, ReportLab ≥ 4.0, pypdf"],
    ["AI (optional)", "Groq openai/gpt-oss-120b; sentence-transformers 4.x (IndicSBERT)"],
    ["Web", "Node 20 LTS, Next.js 16.4.6, React 19.2.4, TypeScript 5"],
    ["Mobile", "Expo SDK 52, React Native 0.76.7, React 18.3.1"],
    ["DevOps", "Docker Compose v2, Kustomize, GitHub Actions"],
    ["Quality", "pytest, ESLint 9, Ruff, import-linter, tsc"],
  ], 0.35, 1.45, [2.0, 7.3], { fontSize: 12, rowH: Array(10).fill(0.37), boldFirst: true });
  [["8 GB", "RAM minimum (16 advised)", COL.blue], ["4", "CPU cores minimum (8 advised)", COL.teal], ["15 GB", "disk (30 GB SSD advised)", COL.amber], ["0", "GPUs required", COL.green]].forEach(([v, l, color], i) => {
    const x = 0.35 + i * 2.35;
    box(s, x, 5.35, 2.22, 1.05, "", { shape: "roundRect", fill: color, tint: 90, line: "none" });
    text(s, v, x, 5.4, 2.22, 0.55, { fontSize: 26, bold: true, color, align: "center", valign: "middle" });
    text(s, l, x, 5.98, 2.22, 0.3, { fontSize: 10.5, align: "center" });
  });
  caption(s, "User side: modern browser (320 px+) or Android / iOS with camera.  Hardware figures are estimates.", 6.65);
});

// ================= 11 Data sets =================
const DATA_W = [2.45, 2.75, 1.0, 1.9, 1.2];
const DATA_HEAD = ["Data set", "File / source", "Type", "Records", "Size"];

add(11, async () => {
  const s = L.slide("Data Sets (1/3): Reference Data", S(11));
  lead(s, "Government data the system compares against");
  table(s, [DATA_HEAD,
    ["CGHS rate schedule (MoHFW, 3 Oct 2025) [14]", "cghs_rates.pdf", "PDF", "332 pages", "6.12 MB"],
    ["CGHS benchmark rows (NABH, Tier I)", "cghs_rates.json, selected from the schedule", "JSON", "48 rate rows", "20.9 KB"],
    ["NPPA ceiling prices, S.O. 1575(E) [15]", "reference_data.py", "Python table", "11 formulations", "15.0 KB"],
    ["Law library (IRDAI and related provisions)", "law_library.json", "JSON", "5 provisions", "5.0 KB"],
    ["Bill wording synonyms (team-written)", "matcher_synonyms.json", "JSON", "7 synonyms, 18 modifiers", "2.2 KB"],
  ], 0.35, 1.45, DATA_W, { fontSize: 12, rowH: [0.45, 0.7, 0.7, 0.62, 0.62, 0.62], boldFirst: true });
  [["332", "pages in the CGHS source", COL.blue], ["48", "benchmark rate rows", COL.green], ["11", "medicine formulations", COL.teal], ["2", "schemes: PM-JAY, MJPJAY", COL.purple]].forEach(([v, l, color], i) => {
    const x = 0.35 + i * 2.35;
    box(s, x, 5.45, 2.22, 1.2, "", { shape: "roundRect", fill: color, tint: 90, line: "none" });
    text(s, v, x, 5.5, 2.22, 0.62, { fontSize: 28, bold: true, color, align: "center", valign: "middle" });
    text(s, l, x, 6.15, 2.22, 0.36, { fontSize: 11, align: "center" });
  });
  caption(s, "Anything outside this data is reported as “not benchmarked”, never estimated.", 6.78);
});

add(11, async () => {
  const s = L.slide("Data Sets (2/3): Public Document Sets", S(11));
  lead(s, "Documents collected for work on text and image reading");
  table(s, [DATA_HEAD,
    ["Invoices and receipts (general, not hospital bills)", "Hugging Face: mychen76/ invoices-and-receipts_ocr_v1", "CSV", "50 records", "34.19 MB"],
    ["Medical prescriptions (computer-rendered, fictional names)", "Hugging Face: chinmays18/ medical-prescription-dataset", "PNG + JSON", "5 images, 5 label files", "2.84 MB"],
    ["Hindi and Marathi government documents", "Official Government of India and Maharashtra websites", "PDF", "6 documents, 43 pages", "7.29 MB"],
  ], 0.35, 1.45, DATA_W, { fontSize: 12, rowH: [0.45, 0.95, 0.95, 0.95], boldFirst: true });
  [["50", "invoice records", COL.blue], ["5", "prescription images", COL.green], ["43", "pages of Indian-language text", COL.amber]].forEach(([v, l, color], i) => {
    const x = 0.35 + i * 3.14;
    box(s, x, 4.95, 3.02, 1.2, "", { shape: "roundRect", fill: color, tint: 90, line: "none" });
    text(s, v, x, 5.0, 3.02, 0.62, { fontSize: 28, bold: true, color, align: "center", valign: "middle" });
    text(s, l, x, 5.65, 3.02, 0.36, { fontSize: 11, align: "center" });
  });
  caption(s, "No real patient record is used.", 6.5);
});

add(11, async () => {
  const s = L.slide("Data Sets (3/3): Labelled Evaluation Sets", S(11));
  lead(s, "Synthetic, team-written test data in JSON Lines (.jsonl), one record per line");
  table(s, [["Evaluation set", "File", "Records", "Size"],
    ["Bill line to rate mapping", "bma_synthetic.jsonl", "78 bill lines", "9.6 KB"],
    ["Billing anomalies", "billing_anomaly_synthetic.jsonl", "39 bills, 70 lines", "9.4 KB"],
    ["Procedure and medicine extraction", "pea_synthetic.jsonl", "28 bills", "8.7 KB"],
    ["Medicine name mapping", "dawacheck_mapping_synthetic.jsonl", "52 queries", "8.6 KB"],
    ["Claim denial scenarios", "crma_synthetic.jsonl", "25 cases", "13.2 KB"],
    ["Entity pairs (Latin and Devanagari)", "entity_pairs_curated_synthetic.jsonl", "100 pairs", "21.3 KB"],
    ["Letter grounding", "letter_grounding_synthetic.jsonl", "18 cases", "22.0 KB"],
    ["Policy retrieval queries", "retrieval_queries / heldout .jsonl", "63 + 20 queries", "14.7 KB"],
    ["Policy passages", "retrieval_corpus_synthetic.jsonl", "27 passages", "10.8 KB"],
    ["Prompt-injection strings", "injection_redteam_synthetic.jsonl", "259 strings", "40.8 KB"],
    ["OCR text pairs", "ocr_wer_synthetic.jsonl", "15 pairs", "2.5 KB"],
    ["Devanagari reference lines", "devanagari_ocr_corpus.jsonl", "24 lines", "4.9 KB"],
  ], 0.35, 1.42, [3.1, 3.45, 1.65, 1.1], { fontSize: 11, rowH: Array(13).fill(0.39), boldFirst: true });
  caption(s, "Record counts exclude each file's header line. Real documents will be added only with consent and de-identification.", 6.75);
});

// ================= 12 Expected results =================
add(12, async () => {
  const s = L.slide("Expected Results: Module Outputs", S(12));
  lead(s, "Each module is expected to give a sourced finding, or say what it cannot determine");
  table(s, [
    ["Module", "Input", "Expected output", "When evidence is missing"],
    ["BillNyay", "Itemised hospital bill", "Line-by-line difference from CGHS reference; draft dispute letter", "“Not benchmarked”"],
    ["DawaCheck", "Medicine, amount and unit count", "Per-unit price against NPPA ceiling; generic alternative", "“Cannot compare”"],
    ["DaaviSetu", "Case documents and typed fields", "Readiness checklist, filled request form, PDF and ZIP", "Item marked missing"],
    ["BimaNyay", "Denial facts", "Ground with cited paragraph; drafts and escalation dates", "“Needs more information”"],
    ["SchemeSetu", "Consent, medical need, state", "Provisional eligibility with reasoning trace", "“Verification needed”"],
    ["Kadi", "Any uploaded document", "Entities linked across documents of one case", "Asks the user"],
  ], 0.35, 1.45, [1.5, 2.2, 3.55, 2.05], { fontSize: 12, rowH: [0.45, 0.7, 0.7, 0.7, 0.7, 0.7, 0.6], boldFirst: true });
  box(s, 0.35, 6.2, 9.3, 0.6, "Every output is a finding or a draft for the person to act on; the system submits nothing.", { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, fontSize: 13 });
});

// One slide per module: what goes in, what comes out, and the expected output screen.
const MOCK = "Expected output screen (UI mockup, sample data)";
function moduleSlide(title, color, headline, input, outcomes, missing, screens) {
  add(12, async () => {
    const s = L.slide(title, S(12));
    lead(s, headline);
    const head = (str, y) => text(s, str, 0.35, y, 3.55, 0.28, { fontSize: 13, bold: true, color });
    head("Input", 1.45);
    box(s, 0.35, 1.76, 3.55, 0.72, input, { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 12, align: "left", margin: 8 });
    head("Outcome", 2.68);
    box(s, 0.35, 2.99, 3.55, 2.65, "", { shape: "roundRect", fill: color, tint: 92, line: "none" });
    text(s, outcomes.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < outcomes.length - 1 } })), 0.47, 3.12, 3.35, 2.45, { fontSize: 12.5, paraSpaceAfter: 6 });
    head("When information is missing", 5.82);
    box(s, 0.35, 6.13, 3.55, 0.72, missing, { shape: "roundRect", fill: COL.amber, tint: 88, line: "none", fontSize: 12, align: "left", margin: 8 });
    if (screens.length === 1) browser(s, screens[0], 4.15, 1.7, 5.45, MOCK);
    else {
      browser(s, screens[0], 4.8, 1.42, 4.2, MOCK);
      browser(s, screens[1], 4.3, 4.3, 5.2, "Line-by-line view (UI mockup, sample data)");
    }
  });
}

moduleSlide("Module Outcome: Kadi (Shared Layer)", COL.blue, "One reading of a document, shared by all five modules",
  "Bill, prescription or insurer letter (PDF, image or text)",
  ["Text read once from the document", "Hospital, diagnosis, procedures, medicines and amounts picked out", "The same item linked across documents", "Case overview with the next steps", "Original file discarded after reading"],
  "Asks the user, or sends unclear text to a person", ["screen_case"]);

moduleSlide("Module Outcome: BillNyay (Bill Audit)", COL.green, "Which bill lines differ from the government reference rate",
  "Itemised hospital bill",
  ["Total billed amount", "CGHS reference for the lines compared", "Amount above the reference", "Each flagged line with its reason and source", "Draft dispute letter (PDF)"],
  "The line is shown as “not benchmarked”", ["screen_bill", "screen_lines"]);

moduleSlide("Module Outcome: DaaviSetu (Pre-Authorisation)", COL.purple, "Is the cashless request complete before it is sent",
  "Case documents and typed fields (policy, diagnosis, cost)",
  ["Checklist of documents found and missing", "Items that need a doctor's confirmation", "Filled pre-authorisation request form", "PDF and ZIP package for review"],
  "The item stays marked missing; software never confirms a clinical fact", ["screen_daavi"]);

moduleSlide("Module Outcome: BimaNyay (Claim Denial)", COL.amber, "Is there a ground to dispute the insurer's denial",
  "Denial facts: reason, years of cover, fraud alleged, clause cited",
  ["Grounds found, none found, or more information needed", "IRDAI paragraph that each ground rests on", "Draft appeal, or written questions to the insurer", "Follow-up dates up to the Ombudsman"],
  "“Needs more information”, with the exact questions", ["screen_bima"]);

moduleSlide("Module Outcome: SchemeSetu (Schemes)", COL.teal, "Could PM-JAY or MJPJAY cover this family",
  "Consent, medical need and state of residence",
  ["Provisional result for PM-JAY and MJPJAY", "Reasoning: what was and was not evaluated", "Official source cited", "Steps to verify with the scheme"],
  "“Verification needed”, never a refusal by guess", ["screen_scheme"]);

moduleSlide("Module Outcome: DawaCheck (Medicine Price)", COL.blue, "Is the medicine priced above the legal ceiling",
  "Medicine and strength, amount paid, number of units",
  ["Price paid per tablet or unit", "NPPA ceiling including 5% GST", "Percentage above the ceiling, if any", "Generic alternative", "Short summary that can be read aloud"],
  "“Cannot compare” when the unit count is unknown", ["screen_dawa"]);

add(12, async () => {
  const s = L.slide("Expected Results: Common Screens", S(12));
  lead(s, "Proposed interface shared by all modules");
  browser(s, "screen_landing", 0.8, 1.42, 3.5, "UI mockup: landing page");
  browser(s, "screen_dashboard", 5.7, 1.42, 3.5, "UI mockup: my cases");
  browser(s, "screen_reports", 0.8, 4.55, 3.5, "UI mockup: Claim Pack download");
  browser(s, "screen_marathi", 5.7, 4.3, 3.5, "UI mockup: Marathi interface");
});

add(12, async () => {
  const s = L.slide("Expected Results: Planned Test Cases", S(12));
  lead(s, "Testing is planned in layers: unit, API, fault-injection, client, static and live checks");
  table(s, [
    ["ID", "Input and action", "Expected result"],
    ["T1", "Open a case without a session", "Refused with status 401"],
    ["T2", "Open another user's case", "Refused"],
    ["T3", "Bill line “Appendectomy”", "Never priced at the protective-kit rate"],
    ["T4", "Medicine price with unknown unit basis", "“Cannot compare”; no percentage shown"],
    ["T5", "Pre-existing-disease denial after 60 months, no fraud", "Grounds found (moratorium)"],
    ["T6", "Denial with unknown facts", "Needs more information"],
    ["T7", "Delete a case", "All derived records removed"],
    ["T8", "Restart while a document is processing", "Job marked interrupted"],
    ["T9", "Upload any document", "No copy of the file on disk or in the database"],
    ["T10", "Two mentions differing only in strength", "Kept as separate entities"],
  ], 0.35, 1.45, [0.7, 4.5, 4.1], { fontSize: 12, rowH: Array(11).fill(0.46), boldFirst: true });
  caption(s, "Table: Planned test cases", 6.75);
});

add(12, async () => {
  const s = L.slide("Expected Results: Evaluation Measures", S(12));
  lead(s, "How the system will be measured, and the targets set for it");
  table(s, [
    ["Measure", "What it will assess"],
    ["Benchmark mapping accuracy", "Each bill line matched to the correct reference row, or correctly left unmatched"],
    ["Extraction F1", "Completeness and correctness of extracted procedures and medicines"],
    ["Billing anomaly F1", "Detection of lines above reference, per line and per bill"],
    ["Denial scenario accuracy", "Correct outcome and cited provision"],
    ["Entity resolution precision, recall", "False merges and silent misses across spellings and scripts"],
    ["Letter grounding precision, recall", "Statements not supported by case facts"],
    ["Character and word error rate", "Text recognition on scanned documents"],
    ["Response time", "From upload to result on the reference hardware"],
  ], 0.35, 1.45, [3.0, 6.3], { fontSize: 12, rowH: [0.4, ...Array(8).fill(0.42)], boldFirst: true });
  [["< 10 s", "result for a typical text document", COL.blue], ["> 95%", "of draft statements grounded in case facts", COL.green], ["< 2%", "hallucinated statements in drafts", COL.amber]].forEach(([v, l, color], i) => {
    const x = 0.35 + i * 3.14;
    box(s, x, 5.42, 3.02, 1.2, "", { shape: "roundRect", fill: color, tint: 90, line: "none" });
    text(s, v, x, 5.47, 3.02, 0.62, { fontSize: 28, bold: true, color, align: "center", valign: "middle" });
    text(s, l, x + 0.1, 6.12, 2.82, 0.4, { fontSize: 11, align: "center" });
  });
  caption(s, "Targets, not measured results.", 6.76);
});

add(12, async () => {
  const s = L.slide("Advantages, Limitations and Applications", S(12));
  lead(s, "What the proposed design gives, and where it stops");
  const column = async (x, title, ic, color, items) => {
    box(s, x, 1.45, 4.58, 3.85, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    await badge(s, ic, x + 0.18, 1.58, 0.44, color);
    text(s, title, x + 0.75, 1.58, 3.6, 0.44, { fontSize: 15, bold: true, color, valign: "middle" });
    text(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })), x + 0.18, 2.2, 4.25, 3.0, { fontSize: 12.5, paraSpaceAfter: 7 });
  };
  await column(0.35, "Advantages", "FaCheck", COL.green, ["One reading of a document serves five checks", "Every finding names its rule, date and inputs", "Refuses instead of guessing", "Files are not retained; cases can be erased", "Rule checks can run without a language model"]);
  await column(5.07, "Limitations", "FaTriangleExclamation", COL.amber, ["A curated subset of rates, prices and two schemes", "Rules need review by domain professionals", "Accuracy depends on scan quality", "Redaction is not anonymisation", "The system drafts and explains; it does not submit or decide"]);
  box(s, 0.35, 5.5, 9.3, 1.25, [{ text: "Applications", options: { bold: true, color: COL.blue, breakLine: true } }, { text: "Patients and caregivers questioning a bill  •  hospital help desks preparing cashless requests  •  legal-aid volunteers and patient-support organisations" }], { shape: "roundRect", fill: COL.paper, line: "none", fontSize: 13, margin: 10 });
});

add(12, async () => {
  const s = L.slide("Future Scope", S(12));
  lead(s, "Beyond the present project");
  [["Near term", COL.green, ["Wider CGHS and NPPA coverage", "OCR measurement on consented, de-identified documents", "Professional review of rules and translations"]],
    ["Medium term", COL.blue, ["Analysis of the insurer's reason text", "Verified insurer form templates", "Digital health mission sandbox integration", "IndicXlit transliteration", "Hosted deployment after a data-protection review"]],
    ["Long term", COL.purple, ["Privacy-preserving consent across institutions", "Voice intake in regional languages", "Outcome base rates from cited dispute data"]],
  ].forEach(([h, color, items], i) => {
    const x = 0.35 + i * 3.14;
    box(s, x, 1.7, 3.02, 0.7, h, { shape: "homePlate", fill: color, line: "none", color: COL.white, bold: true, fontSize: 16 });
    box(s, x, 2.6, 2.9, 3.9, "", { shape: "roundRect", fill: COL.white, line: LINE, shadow: true });
    text(s, items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })), x + 0.12, 2.8, 2.68, 3.55, { fontSize: 13, paraSpaceAfter: 8 });
  });
});

// ================= 13 Conclusion =================
add(13, async () => {
  const s = L.slide("Conclusion", S(13));
  lead(s, "In simple words");
  const rows = [
    ["FaTriangleExclamation", "The problem", COL.amber, "Hospital bills and insurance letters are hard to understand. The rules that protect patients are public, but few people can find and use them."],
    ["FaLightbulb", "Our solution", COL.blue, "One app where a patient uploads a document. It checks bills, medicine prices, claim denials and government schemes, and shows where each answer comes from."],
    ["FaShieldHalved", "Our promise", COL.green, "The uploaded file is not kept. If the app is not sure, it says so instead of guessing. The patient makes the final decision."],
    ["FaArrowRight", "What comes next", COL.purple, "Build the design, test it, measure how accurate it is, and ask experts to check the rules."],
  ];
  for (let i = 0; i < rows.length; i++) {
    const [ic, h, color, body] = rows[i];
    const y = 1.45 + i * 1.1;
    box(s, 0.35, y, 9.3, 0.98, "", { shape: "roundRect", fill: COL.paper, line: "none" });
    await badge(s, ic, 0.55, y + 0.22, 0.54, color);
    text(s, h, 1.3, y, 1.9, 0.98, { fontSize: 15, bold: true, color, valign: "middle" });
    text(s, body, 3.3, y, 6.15, 0.98, { fontSize: 14, valign: "middle" });
  }
  box(s, 0.35, 5.95, 9.3, 0.85, "ArogyaRakshak helps patients understand their papers and act on them.", { shape: "roundRect", fill: COL.navy, line: "none", color: COL.white, fontSize: 17, bold: true, margin: 12 });
});

// ================= 14 Paper published =================
add(14, async () => {
  const s = L.slide("Paper Published", S(14));
  lead(s, "Publication status as on 10 December 2026");
  await badge(s, "FaFilePen", 4.5, 1.9, 1.0, COL.blue);
  box(s, 1.2, 3.2, 7.6, 1.4, "No paper has been published or presented yet.", { shape: "roundRect", fill: COL.paper, line: "3333B2", lineW: 1.5, fontSize: 22, bold: true, color: COL.navy });
  text(s, "A research paper is in preparation. It has not been submitted or accepted.", 1.2, 4.85, 7.6, 0.4, { fontSize: 15, align: "center", color: GREY });
});

// ================= 15 References =================
const REFS = [
  "Rahulprasath, Pranav Harshan, Kabilash, Lakshithraj, Sreemathy, “AI in healthcare: Simplifying medical reports for enhanced patient comprehension,” ETCC 2025, doi 10.1109/ETCC65847.2025.11108371. †",
  "D. Gîfu, “AI-backed OCR in healthcare,” Procedia Computer Science, 207, 1134–1143, 2022.",
  "Prakash and Yeliyur Hanumanthaiah, “A comparative analysis of OCR models for extracting and classifying texts in natural scenes,” IAES Int. J. Artificial Intelligence, 14(2), 1290–1301, 2025.",
  "Carchiolo, Longheu, Reitano, Zagarella, “Medical prescription classification: a NLP-based approach,” FedCSIS 2019, doi 10.15439/2019F197.",
  "du Preez, Bhattacharya, Beling, Bowen, “Fraud detection in healthcare claims using ML: a systematic review,” Artificial Intelligence in Medicine, 160, 103061, 2025.",
  "Azad and William, “Fraud detection in healthcare billing and claims,” Int. J. Science and Research Archive, 13(02), 3376–3395, 2024.",
  "Mustafa, Naseem, Rahimi Azghadi, “LLMs vs human for classifying clinical documents,” Int. J. Medical Informatics, 195, 105800, 2025.",
  "Xie et al., “Analyzing health insurance claims on different timescales to predict days in hospital,” J. Biomedical Informatics, 60, 187–196, 2016.",
  "Ly, Uthayasooriyar, Wang, “A survey on NLP and applications in insurance,” preprint, 2020.",
  "Deode et al., “L3Cube-IndicSBERT,” PACLIC 2023, arXiv:2304.11434.",
  "Madhani et al., “Aksharantar,” arXiv:2205.03018, 2022.",
  "IRDAI, Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024, 29 May 2024.",
  "Government of India, Insurance Ombudsman Rules, 2017.",
  "MoHFW, CGHS rate OM F.No.5-16/CGHS(HQ)/HEC/2024(PartI), 3 October 2025.",
  "NPPA, S.O. 1575(E), 25 March 2026; Drugs (Prices Control) Order, 2013.",
  "National Health Accounts Estimates for India, 2022–23.",
];
const refSlide = (title, from, to, foot) => add(15, async () => {
  const s = L.slide(title, S(15));
  const items = REFS.slice(from, to);
  items.forEach((r, i) => {
    const h = 5.6 / 8;
    const y = 1.08 + i * h;
    text(s, `[${from + i + 1}]`, 0.35, y, 0.5, h, { fontSize: 13, bold: true, color: COL.blue });
    text(s, r, 0.9, y, 8.75, h, { fontSize: 13 });
  });
  if (foot) caption(s, foot);
});
refSlide("References I", 0, 8, "† Not yet confirmed on IEEE Xplore.");
refSlide("References II", 8, 16);

// ================= Thank you =================
add(0, async () => {
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Close" });
  box(s, 0.25, 0.3, 9.5, 4.2, "", { shape: "roundRect", radius: 0.14, fill: COL.blue, line: "none", shadow: true });
  text(s, "Thank you...", 0.25, 1.35, 9.5, 1.1, { fontSize: 54, bold: true, italic: true, color: COL.white, align: "center", valign: "middle" });
  text(s, "Questions and suggestions are welcome", 0.25, 2.65, 9.5, 0.45, { fontSize: 18, color: COL.white, align: "center" });
  picture(s, "college_logo", 4.3, 4.75, 1.4, 1.45, "PES Modern College of Engineering, Pune - official logo");
  text(s, "ArogyaRakshak  |  Group C2  |  Guide: Prof. Dr. Deipali V. Gore", 0.5, 6.35, 9, 0.35, { fontSize: 13, align: "center", color: COL.navy });
});

(async () => {
  if (NOTES.length !== builders.length) throw new Error(`${NOTES.length} notes for ${builders.length} slides`);
  L.defineLayouts(builders.length);
  pres.addSection({ title: "Title and contents" });
  let current = "Title and contents";
  const added = [];
  const addSlide = pres.addSlide.bind(pres);
  pres.addSlide = (o) => { const s = addSlide(o); added.push(s); return s; };
  for (const [i, b] of builders.entries()) {
    const name = b.section ? S(b.section).title : i < 2 ? "Title and contents" : "Close";
    if (name !== current) { pres.addSection({ title: name }); current = name; }
    await b.fn();
    added[i].addNotes(NOTES[i]);
  }
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(APPLY_THEME);
  await applyTheme(OUT, THEME);
  console.log(`${builders.length} slides -> ${OUT}`);
})().catch((e) => { console.error(e); process.exit(1); });
