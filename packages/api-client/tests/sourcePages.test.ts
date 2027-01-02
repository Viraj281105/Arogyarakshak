import { describe, it } from "node:test";
import assert from "node:assert";
import { pageWarnings, sourceSays } from "../src/sourcePages.ts";

const page = (page_warning: "CHANGED" | "GONE" | "LONG_AGO" | null, last_looked_on: string | null, in_our_words?: Record<string, string>) => ({ page_warning, last_looked_on, in_our_words });

describe("official pages behind an answer", () => {
  it("names each warning once, with the earliest day, the worst first", () => {
    assert.deepEqual(
      pageWarnings([page("LONG_AGO", "2026-12-29"), page("LONG_AGO", "2026-09-13"), page(null, "2027-01-01"), page("CHANGED", "2027-03-01"), null, undefined]),
      [{ warning: "CHANGED", on: "2027-03-01" }, { warning: "LONG_AGO", on: "2026-09-13" }],
    );
  });

  it("says nothing for a server that does not send it yet", () => {
    assert.deepEqual(pageWarnings([{}]), []);
  });

  it("keeps a warning that this version does not know, so the app can say that something is there", () => {
    assert.deepEqual(pageWarnings([{ page_warning: "REPLACED" as never, last_looked_on: "2027-03-01" }]), [{ warning: "REPLACED", on: "2027-03-01" }]);
  });

  it("gives the words in the reader's language, in English when there are none, or nothing", () => {
    const words = { en: "Every family", mr: "प्रत्येक कुटुंब" };
    assert.equal(sourceSays(page(null, null, words), "mr"), "प्रत्येक कुटुंब");
    assert.equal(sourceSays(page(null, null, words), "hi"), "Every family");
    assert.equal(sourceSays(page(null, null), "hi"), null);
  });
});
