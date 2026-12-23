import { describe, it } from "node:test";
import assert from "node:assert";
import { BIG_CITIES, OTHER_PLACE, SECOND_TIER_CITIES, cityLabel, findCities, hospitalChanges, hospitalForm, nothingSaid } from "../src/hospital";

const used = { city: "Nashik", tier: "II" as const, accreditation: "NABH" as const, ward: null };

describe("which hospital the CGHS rates are for", () => {
  it("finds a city by the name in the document or the one used today", () => {
    assert.deepStrictEqual(findCities("prayag"), ["Allahabad"]);
    assert.deepStrictEqual(findCities("Gurugram"), ["Gurgaon"]);
    assert.strictEqual(cityLabel("Mysore"), "Mysore (Mysuru)");
    assert.strictEqual(cityLabel("Pune"), "Pune");
  });

  it("puts names that start with the typed letters first and ignores case, spaces and hyphens", () => {
    assert.strictEqual(findCities("na")[0], "Nagpur");
    assert.deepStrictEqual(findCities("vasai virar"), ["Vasai-Virar"]);
    assert.deepStrictEqual(findCities("  "), []);
    assert.deepStrictEqual(findCities("zzz"), []);
  });

  it("names no city twice", () => {
    const all = [...BIG_CITIES, ...SECOND_TIER_CITIES];
    assert.strictEqual(new Set(all).size, all.length);
    for (const old of all) assert.ok(findCities(old).includes(old), old);
  });

  it("saves only what changed and removes what is now unknown", () => {
    assert.deepStrictEqual(hospitalChanges(used, { city: OTHER_PLACE, accreditation: "", ward: "PRIVATE" }), {
      save: [{ key: "hospital_city", value: OTHER_PLACE, source: "typed" }, { key: "ward_type", value: "PRIVATE", source: "typed" }],
      remove: ["hospital_accreditation"],
    });
    assert.deepStrictEqual(hospitalChanges(used, hospitalForm(used)), { save: [], remove: [] });
  });

  it("knows when nothing was said", () => {
    assert.ok(nothingSaid(undefined) && nothingSaid({ tier: "I" }));
    assert.ok(!nothingSaid(used));
  });
});
