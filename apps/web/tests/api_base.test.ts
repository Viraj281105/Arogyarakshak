import assert from "node:assert/strict";
import { test } from "node:test";

import { canonicalPageUrl, resolveApiBase } from "../app/lib/apiBase";

// Opened at 127.0.0.1 with the API at localhost, the browser treats them as different sites:
// the API refuses the origin and the SameSite=Strict session cookie would not be sent.
test("a page opened at 127.0.0.1 moves to localhost when the API is on localhost", () => {
  assert.equal(
    canonicalPageUrl("http://127.0.0.1:47100/register?next=%2Fapp#form", "http://localhost:47101"),
    "http://localhost:47100/register?next=%2Fapp#form",
  );
});

test("a page already on the API's host stays", () => {
  assert.equal(canonicalPageUrl("http://localhost:47100/register", "http://localhost:47101"), null);
  assert.equal(canonicalPageUrl("http://127.0.0.1:47100/", "http://127.0.0.1:47101"), null);
});

test("other hosts are never redirected", () => {
  assert.equal(canonicalPageUrl("https://app.example.org/", "https://api.example.org"), null);
  assert.equal(canonicalPageUrl("http://127.0.0.1:47100/", "https://api.example.org"), null);
});

// A published web image must work on any domain behind the proxy (infrastructure/proxy/Caddyfile
// sends /api to the API on the same site), so it is built with NEXT_PUBLIC_API_URL=same-origin.
test("same-origin means requests go to the page's own site", () => {
  assert.equal(resolveApiBase("same-origin"), "");
  assert.equal(resolveApiBase(" SAME-ORIGIN "), "");
});

test("an explicit API URL is used without a trailing slash, and nothing set means local development", () => {
  assert.equal(resolveApiBase("https://arogya.example.org/"), "https://arogya.example.org");
  assert.equal(resolveApiBase(undefined), "http://localhost:47101");
  assert.equal(resolveApiBase(""), "http://localhost:47101");
});

test("a same-origin page is never redirected", () => {
  assert.equal(canonicalPageUrl("http://127.0.0.1:47100/", ""), null);
});
