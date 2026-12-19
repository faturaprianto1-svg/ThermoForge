// Optimistic writes use a new revision for each edit. A lost reply can be
// reconciled on reload without inserting a duplicate or reviving a deletion.
export function labCloud({ cloud, valid, status, receive, conflict, signal, newId }) {
  const prefix = "thermoforge:pending:v2:" + cloud.user_id + ":";
  const revisions = new Map(),
    pending = new Map();
  let loaded = false,
    running = false,
    retry,
    storageOK = true;
  const authKey = "thermoforge:auth:v2:" + cloud.url;
  async function request(method, filters, body) {
    let session;
    try {
      session = JSON.parse(localStorage.getItem(authKey));
    } catch {
      session = window[authKey];
    }
    if (!session?.access_token || session.user_id !== cloud.user_id) throw Error("session");
    const params = new URLSearchParams({ user_id: "eq." + cloud.user_id, ...filters });
    const response = await fetch(cloud.url + "/rest/v1/thermoforge_lab_projects?" + params, {
      method,
      headers: {
        apikey: cloud.key,
        Authorization: "Bearer " + session.access_token,
        "Content-Type": "application/json",
        Prefer: "return=representation",
      },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(18000),
    });
    if (response.status === 409 && method === "POST") return [];
    if (!response.ok) throw Error("sync");
    return response.json();
  }
  function persist(pid, edit) {
    try {
      const key = prefix + pid;
      if (edit) localStorage.setItem(key, JSON.stringify(edit));
      else if (JSON.parse(localStorage.getItem(key))?.next === pending.get(pid)?.next)
        localStorage.removeItem(key);
    } catch {
      storageOK = false;
    }
    if (edit) pending.set(pid, edit);
    else pending.delete(pid);
  }
  try {
    for (const key of Object.keys(localStorage).filter((k) => k.startsWith(prefix))) {
      const edit = JSON.parse(localStorage.getItem(key));
      const pid = key.slice(prefix.length);
      if (
        /^[0-9a-f]{32}$/.test(pid) &&
        typeof edit?.next === "string" &&
        (edit.payload === null || (valid(edit.payload) && edit.payload.id === pid))
      )
        pending.set(pid, edit);
    }
  } catch {
    storageOK = false;
  }
  async function load() {
    const projects = new Map();
    for (let offset = 0; ; offset += 100) {
      const rows = await request("GET", {
        select: "id,revision,payload",
        order: "updated_at.desc,id",
        limit: 100,
        offset,
      });
      if (signal.aborted) return;
      for (const { id, revision, payload } of rows) {
        if (!valid(payload) || payload.id !== id) continue;
        projects.set(id, payload);
        revisions.set(id, revision);
      }
      if (rows.length < 100) break;
    }
    for (const [pid, edit] of pending) {
      if (edit.next === revisions.get(pid) || (!edit.payload && !projects.has(pid))) {
        persist(pid, null);
      } else if (edit.payload) projects.set(pid, edit.payload);
      else projects.delete(pid);
    }
    loaded = true;
    receive([...projects.values()]);
  }
  async function saveOne(pid, edit) {
    const { base, next, payload } = edit;
    const filter = { select: "revision" };
    if (base) Object.assign(filter, { id: "eq." + pid, revision: "eq." + base });
    // A local insert can be cancelled while waiting for another write.
    if (!payload && !base) {
      persist(pid, null);
      return;
    }
    const rows = await request(
      !payload ? "DELETE" : base ? "PATCH" : "POST",
      filter,
      payload ? { ...(!base && { id: pid }), payload, revision: next } : undefined,
    );
    if (signal.aborted) return;
    if (!rows.length) {
      // Preserve both versions on concurrent changes. Check for a prior
      // successful commit before treating a timeout as a conflict.
      const [remote] = await request("GET", { id: "eq." + pid, select: "revision,payload" });
      if (signal.aborted) return;
      if (remote?.revision !== next && (remote || payload)) {
        const local = pending.get(pid).payload;
        if (remote) revisions.set(pid, remote.revision);
        else revisions.delete(pid);
        const copy = local && { ...local, id: newId(), name: local.name + " (salinan)" };
        if (copy) persist(copy.id, { payload: copy, base: null, next: crypto.randomUUID() });
        persist(pid, null);
        conflict(pid, remote && valid(remote.payload) ? remote.payload : null, copy);
        return;
      }
    }
    if (payload) revisions.set(pid, next);
    else revisions.delete(pid);
    const newer = pending.get(pid);
    if (newer === edit) persist(pid, null);
    else persist(pid, { ...newer, base: revisions.get(pid) || null });
  }
  async function sync() {
    if (running || signal.aborted) return;
    running = true;
    clearTimeout(retry);
    status(loaded ? "Menyimpan ke Supabase…" : "Memuat proyek dari Supabase…");
    try {
      if (!loaded) await load();
      while (!signal.aborted && pending.size) {
        const [pid, edit] = pending.entries().next().value;
        await saveOne(pid, edit);
      }
      if (!signal.aborted) status("Tersimpan di Supabase");
    } catch {
      if (signal.aborted) return;
      status(
        !loaded
          ? "Proyek cloud belum dapat dimuat."
          : storageOK
            ? "Belum tersinkron. Perubahan menunggu di browser ini."
            : "Gagal menyimpan. Jangan tutup halaman ini.",
        true,
      );
      retry = setTimeout(sync, 15000);
    } finally {
      running = false;
    }
  }
  signal.addEventListener("abort", () => clearTimeout(retry), { once: true });
  return {
    sync,
    edit(pid, payload) {
      const base = pending.has(pid) ? pending.get(pid).base : revisions.get(pid) || null;
      persist(pid, { base, next: crypto.randomUUID(), payload });
      sync();
    },
  };
}
