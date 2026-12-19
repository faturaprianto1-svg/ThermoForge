import { test } from "node:test";
import assert from "node:assert/strict";
import bridge from "../app/ui/session.mjs";
import { labCloud } from "../app/studios/lab/cloud.mjs";

const cloud = { url: "https://test.example.org", key: "sb_publishable_test", user_id: "user" };
const key = "thermoforge:auth:v2:" + cloud.url;
const session = {
  access_token: "access",
  refresh_token: "refresh",
  expires_at: Date.now() / 1000 + 3600,
  user_id: "user",
};
const pid = "a".repeat(32);
function storage(t) {
  globalThis.window = new EventTarget();
  globalThis.localStorage = {
    getItem(k) {
      return this[k] ?? null;
    },
    setItem(k, v) {
      this[k] = v;
    },
    removeItem(k) {
      delete this[k];
    },
  };
  const original = globalThis.fetch;
  t.after(() => {
    globalThis.fetch = original;
    delete globalThis.window;
    delete globalThis.localStorage;
  });
}
test("the browser restores only the access token, rotates on expiry and clears on logout", async (t) => {
  storage(t);
  const events = [];
  function mount(mode, fields = {}) {
    return bridge({
      parentElement: { querySelector: () => ({}) },
      data: { ...cloud, mode, ...fields },
      setTriggerValue: (...args) => events.push(args),
    });
  }
  mount("login", { session, current: "access" })();
  assert.deepEqual(events, []);
  mount("restore")();
  assert.deepEqual(events.pop(), ["access", "access"]);
  localStorage.setItem(key, JSON.stringify({ ...session, expires_at: 1 }));
  globalThis.fetch = async (url, req) => {
    assert.equal(JSON.parse(req.body).refresh_token, "refresh");
    assert.ok(url.endsWith("grant_type=refresh_token"));
    return Response.json({
      ...session,
      access_token: "rotated",
      refresh_token: "next",
      user: { id: "user" },
    });
  };
  const dispose = mount("restore");
  await new Promise((resolve) => setImmediate(resolve));
  dispose();
  assert.deepEqual(events.pop(), ["access", "rotated"]);
  assert.equal(JSON.parse(localStorage.getItem(key)).refresh_token, "next");
  mount("clear")();
  assert.equal(localStorage.getItem(key), null);
});

function client(t, fetch) {
  storage(t);
  localStorage.setItem(key, JSON.stringify(session));
  globalThis.fetch = fetch;
  const controller = new AbortController();
  t.after(() => controller.abort());
  const statuses = [],
    conflicts = [];
  const store = labCloud({
    cloud,
    valid: () => true,
    receive: () => {},
    status: (s) => statuses.push(s),
    conflict: (...args) => conflicts.push(args),
    signal: controller.signal,
    newId: () => "b".repeat(32),
  });
  return { store, statuses, conflicts };
}
const flush = () => new Promise((resolve) => setImmediate(resolve));
test("pending writes survive a failure and use only the owner's JWT", async (t) => {
  let attempts = 0;
  const { store, statuses } = client(t, async (url, req) => {
    assert.equal(req.headers.Authorization, "Bearer access");
    if (req.method === "GET") return Response.json([]);
    assert.equal(req.method, "POST");
    if (++attempts === 1) throw Error("offline");
    return Response.json([{ revision: JSON.parse(req.body).revision }], { status: 201 });
  });
  await store.sync();
  store.edit(pid, { id: pid });
  await flush();
  assert.match(statuses.at(-1), /Belum tersinkron/);
  assert.ok(Object.keys(localStorage).some((k) => k.endsWith(pid)));
  await store.sync();
  assert.equal(attempts, 2);
  assert.equal(statuses.at(-1), "Tersimpan di Supabase");
  assert.ok(!Object.keys(localStorage).some((k) => k.endsWith(pid)));
});
test("a concurrent edit preserves both projects, a stale delete never retries unconditionally", async (t) => {
  const writes = [];
  const { store, conflicts } = client(t, async (url, req) => {
    if (req.method === "GET")
      return Response.json([
        { id: pid, revision: "existing", payload: { id: pid, name: "remote" } },
      ]);
    writes.push(req.method);
    if (req.method === "POST") return Response.json([{ revision: JSON.parse(req.body).revision }]);
    assert.equal(new URL(url).searchParams.get("revision"), "eq.existing");
    return Response.json([]);
  });
  await store.sync();
  store.edit(pid, { id: pid, name: "local" });
  await flush();
  assert.equal(conflicts[0][1].name, "remote");
  assert.equal(conflicts[0][2].name, "local (salinan)");
  store.edit(pid, null);
  await flush();
  assert.deepEqual(writes, ["PATCH", "POST", "DELETE"]);
  assert.equal(conflicts[1][2], null);
});
