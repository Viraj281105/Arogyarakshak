// Taking a dispute letter out of the app: the person's name is filled in here, in the browser, and is never sent.
import type { Language } from "../shared/i18n/types";

export type LetterStep = "gro" | "bimabharosa" | "ombudsman" | "reply";

const NAME_PLACEHOLDER = /\[POLICYHOLDER NAME\]|\[पॉलिसीधारक का नाम\]|\[पॉलिसीधारकाचे नाव\]/g;
const FILE: Record<LetterStep, string> = {
  gro: "letter-1-insurer.txt",
  bimabharosa: "letter-2-bima-bharosa.txt",
  ombudsman: "letter-3-ombudsman.txt",
  reply: "letter-reply-to-insurer.txt",
};

export function withName(letter: string, name: string): string {
  const clean = name.trim();
  return clean ? letter.replace(NAME_PLACEHOLDER, () => clean) : letter;
}

/** Plain text, marked as UTF-8 so Hindi and Marathi open correctly in Windows Notepad. */
export function letterFile(step: LetterStep, letter: string): { blob: Blob; filename: string } {
  return { blob: new Blob(["\uFEFF", letter], { type: "text/plain;charset=utf-8" }), filename: FILE[step] };
}

export const escapeHtml = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** A bare page holding only the letter, for the browser's own print dialog (which also saves a PDF). */
export function printableLetter(letter: string, lang: Language): string {
  return (
    `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>Letter</title>` +
    `<style>body{font:12pt/1.6 serif;margin:20mm;white-space:pre-wrap;color:#000;background:#fff}</style></head>` +
    `<body>${escapeHtml(letter)}</body></html>`
  );
}

/** Opens the page in its own window and asks the browser to print it. False when the browser blocked the window. */
export function printPage(html: string): boolean {
  const page = window.open("", "_blank");
  if (!page) return false;
  page.opener = null;
  page.document.write(html);
  page.document.close();
  page.focus();
  page.print();
  return true;
}
