import { test } from "node:test";
import assert from "node:assert/strict";
import bridge from "../app/ui/session.mjs";
import watchSignup from "../app/ui/signup_wait.mjs";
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

const intent = "thermoforge:signup:" + cloud.url;
const fragment = "#type=signup&access_token=linkAccess&refresh_token=linkRefresh";
const verified = { id: "user", email: "test@example.org", email_confirmed_at: "2026-01-01" };

function callback(t, hash = fragment, mode = "restore") {
  storage(t);
  window.parent = new EventTarget();
  window.parent.PopStateEvent = Event;
  for (const frame of [window, window.parent]) {
    frame.location = new URL("https://example.org/?page=calculation" + hash);
    frame.history = {
      replaceState(_state, _title, path) {
        frame.location = new URL(path, frame.location);
      },
    };
  }
  localStorage.setItem(intent, JSON.stringify({ id: "user", until: Date.now() + 60000 }));
  const events = [];
  return async (fetch) => {
    globalThis.fetch = fetch;
    const dispose = bridge({
      parentElement: { querySelector: () => ({}) },
      data: { ...cloud, mode, current: mode === "active" ? session.access_token : "" },
      setTriggerValue: (...args) => events.push(args),
    });
    await flush();
    dispose();
    for (const frame of [window, window.parent]) {
      assert.equal(frame.location.href, "https://example.org/?page=calculation");
    }
    return events;
  };
}

test("confirmation removes both fragments, verifies the email and rotates the session", async (t) => {
  const run = callback(t);
  const requests = [];
  const events = await run(async (url, req) => {
    requests.push([url, req]);
    if (url.endsWith("/user")) return Response.json(verified);
    return Response.json({ ...session, user: verified });
  });
  assert.equal(requests.length, 2);
  assert.equal(requests[0][0], cloud.url + "/auth/v1/user");
  assert.equal(requests[0][1].headers.Authorization, "Bearer linkAccess");
  assert.equal(requests[1][0], cloud.url + "/auth/v1/token?grant_type=refresh_token");
  assert.deepEqual(JSON.parse(requests[1][1].body), { refresh_token: "linkRefresh" });
  assert.deepEqual(events, [["confirmation", { outcome: "signup", access: "access" }]]);
  assert.deepEqual(JSON.parse(localStorage.getItem(key)), session);
  assert.equal(localStorage.getItem(intent), null);
});

for (const [reason, hash, outcome] of [
  ["expired link", "#error=access_denied&error_code=otp_expired", "expired"],
  ["wrong flow", fragment.replace("signup", "recovery"), "failed"],
  ["partial callback", "#type=signup&access_token=incomplete", "failed"],
]) {
  test(reason + " cannot initiate a session", async (t) => {
    const run = callback(t, hash);
    const fetch = t.mock.fn();
    assert.deepEqual(await run(fetch), [["confirmation", { outcome, access: "" }]]);
    assert.equal(fetch.mock.callCount(), 0);
    assert.equal(localStorage.getItem(key), null);
  });
}

test("a fragment mirrored by the host on navigation never repeats sign-in", async (t) => {
  const run = callback(t, fragment, "active");
  const fetch = t.mock.fn();
  localStorage.setItem(key, JSON.stringify(session));
  let hostLocation;
  window.parent.addEventListener("popstate", () => {
    hostLocation = window.parent.location.href;
  });
  assert.deepEqual(await run(fetch), []);
  assert.equal(hostLocation, "https://example.org/?page=calculation");
  assert.equal(fetch.mock.callCount(), 0);
  assert.deepEqual(JSON.parse(localStorage.getItem(key)), session);
});

test("a link cannot replace another member's active session", async (t) => {
  const run = callback(t);
  localStorage.setItem(key, JSON.stringify(session));
  const fetch = t.mock.fn(async () => Response.json({ ...verified, id: "other" }));
  assert.deepEqual(await run(fetch), [["confirmation", { outcome: "conflict", access: "access" }]]);
  assert.equal(fetch.mock.callCount(), 1);
  assert.deepEqual(JSON.parse(localStorage.getItem(key)), session);
});

for (const [reason, identity, count] of [
  ["unconfirmed email", { ...verified, email_confirmed_at: null }, 1],
  ["refresh token for another account", verified, 2],
]) {
  test(reason + " fails without saving credentials", async (t) => {
    const run = callback(t);
    const fetch = t.mock.fn(async (url) =>
      Response.json(url.endsWith("/user") ? identity : { ...session, user: { id: "other" } }),
    );
    assert.deepEqual(await run(fetch), [["confirmation", { outcome: "failed", access: "" }]]);
    assert.equal(fetch.mock.callCount(), count);
    assert.equal(localStorage.getItem(key), null);
  });
}

function waitingTab(t, remaining = 600000) {
  storage(t);
  globalThis.document = new EventTarget();
  document.visibilityState = "visible";
  t.after(() => delete globalThis.document);
  const events = [];
  const dispose = watchSignup({
    parentElement: { querySelector: () => ({}) },
    data: { ...cloud, id: "user", proof: "c".repeat(64), remaining },
    setTriggerValue: (key, value) => events.push(value),
  });
  t.after(dispose);
  const check = async () => {
    document.dispatchEvent(new Event("visibilitychange"));
    await flush();
  };
  return { events, dispose, check };
}

test("phone confirmation only wakes the waiting tab once, without sending a password", async (t) => {
  const { events, check } = waitingTab(t);
  const calls = [];
  globalThis.fetch = async (url, req) => {
    calls.push([url, JSON.parse(req.body)]);
    return Response.json(calls.length === 2);
  };
  await check();
  assert.deepEqual(events, []);
  await check();
  await check();
  assert.equal(calls.length, 2);
  for (const [url, body] of calls) {
    assert.equal(url, cloud.url + "/rest/v1/rpc/thermoforge_signup_confirmed");
    assert.deepEqual(body, { signup_id: "user", proof: "c".repeat(64) });
  }
  assert.equal(events.length, 1);
  assert.equal(events[0].outcome, "ready");
  assert.equal(localStorage.getItem(key), null);
  assert.deepEqual(Object.keys(JSON.parse(localStorage.getItem(intent))).sort(), ["id", "until"]);
});

test("stop waiting even if the status request is already in flight", async (t) => {
  const { events, check, dispose } = waitingTab(t);
  let done;
  globalThis.fetch = () =>
    new Promise((resolve) => {
      done = resolve;
    });
  await check();
  dispose();
  done(Response.json(true));
  await flush();
  assert.deepEqual(events, []);
});

test("an expired wait never polls", async (t) => {
  const { events, check } = waitingTab(t, 0);
  globalThis.fetch = t.mock.fn();
  await check();
  assert.equal(events[0].outcome, "expired");
  assert.equal(fetch.mock.callCount(), 0);
});

for (const [id, outcome] of [
  ["user", "shared"],
  ["someone else", "conflict"],
]) {
  test("another tab signing in ends the wait with " + outcome, async (t) => {
    const { events, check } = waitingTab(t);
    globalThis.fetch = t.mock.fn();
    localStorage.setItem(key, JSON.stringify({ ...session, user_id: id }));
    window.dispatchEvent(Object.assign(new Event("storage"), { key }));
    await check();
    assert.equal(events[0].outcome, outcome);
    assert.equal(events[0].access, outcome === "shared" ? "access" : undefined);
    assert.equal(fetch.mock.callCount(), 0);
  });
}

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
