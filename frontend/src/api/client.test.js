import assert from "node:assert/strict";
import test from "node:test";
import { request } from "./client.js";

test("sends bearer credentials and reads the documented response", async () => {
  const fetcher = async (url, options) => {
    assert.equal(url, "http://localhost:8000/api/auth/me");
    assert.equal(options.headers.Authorization, "Bearer abc");
    return new Response(JSON.stringify({ role: "auditor" }));
  };
  assert.deepEqual(await request("/api/auth/me", { token: "abc", fetcher }), { role: "auditor" });
});

test("reports errors safely and handles empty logout responses", async () => {
  await assert.rejects(
    request("/api/users", { fetcher: async () => new Response("bad gateway", { status: 502 }) }),
    /Request failed/
  );
  assert.equal(await request("/api/auth/logout", {
    fetcher: async () => new Response(null, { status: 204 })
  }), null);
});
