// Streamlit Cloud mirrors the outer fragment into the same-origin app frame.
// Take a single copy and remove credentials from both history entries at once.
export function takeConfirmation(frame) {
  let callback;
  for (const win of new Set([frame, frame.parent])) {
    try {
      if (!win?.location?.hash) continue;
      const params = new URLSearchParams(win.location.hash.slice(1));
      if (
        !params.has("access_token") &&
        !params.has("refresh_token") &&
        !params.has("error_code") &&
        !params.has("error")
      )
        continue;
      win.history.replaceState(win.history.state, "", win.location.pathname + win.location.search);
      callback ||= params;
      // replaceState alone leaves the Cloud router's in-memory location stale.
      // Notify the host so changing the Streamlit page won't restore the hash.
      if (win !== frame && win.PopStateEvent) {
        win.dispatchEvent(new win.PopStateEvent("popstate", { state: win.history.state }));
      }
    } catch {
      /* An unrelated cross-origin embedding page is inaccessible. */
    }
  }
  return callback;
}

async function refreshTokens(data, refresh_token) {
  const response = await fetch(data.url + "/auth/v1/token?grant_type=refresh_token", {
    method: "POST",
    headers: { apikey: data.key, "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token }),
    redirect: "error",
    signal: AbortSignal.timeout(15000),
  });
  if ([400, 401, 403].includes(response.status)) return null;
  if (!response.ok) throw Error("Refresh unavailable");
  const result = await response.json();
  if (
    !result.user?.id ||
    !result.access_token ||
    !result.refresh_token ||
    !Number.isFinite(result.expires_at)
  )
    return null;
  return {
    access_token: result.access_token,
    refresh_token: result.refresh_token,
    expires_at: result.expires_at,
    user_id: result.user.id,
  };
}

function confirmIdentity(host, email) {
  // A link opened on a different device has no local sign-up intent.
  // Require account confirmation there to prevent a silent session swap.
  return new Promise((resolve) => {
    const label = document.createElement("p");
    label.textContent =
      "Email verified. If your registration tab is still waiting, it will open Overview automatically. Continue here as " +
      email +
      "?";
    host.replaceChildren(label);
    for (const [title, choice] of [
      ["Continue to Overview", true],
      ["Cancel", false],
    ]) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = title;
      button.style.cssText =
        "font:inherit;padding:.55rem 1rem;margin:0 .5rem .5rem 0;border:1px solid #B4835A;border-radius:.5rem;cursor:pointer;background:" +
        (choice ? "#B4835A;color:#151413" : "transparent;color:inherit");
      button.onclick = () => {
        host.replaceChildren();
        resolve(choice);
      };
      host.append(button);
    }
  });
}

// The server independently verifies the access token before rendering any member content.
export default function sessionBridge({ parentElement, data, setTriggerValue }) {
  const host = parentElement.querySelector("#tf-session");
  const key = "thermoforge:auth:v2:" + data.url;
  const read = () => {
    try {
      return JSON.parse(localStorage.getItem(key));
    } catch {
      return window[key] || null;
    }
  };
  const write = (session) => {
    try {
      delete window[key];
      if (session) localStorage.setItem(key, JSON.stringify(session));
      else localStorage.removeItem(key);
    } catch {
      window[key] = session;
      host.textContent = "Browser storage is unavailable. Sign in again after a refresh.";
    }
  };
  let active = true;
  let timer;
  const emit = (token) => {
    if (active) setTriggerValue("access", token || "");
  };
  const locked = (fn) => (navigator.locks ? navigator.locks.request(key, fn) : fn());
  const intentKey = "thermoforge:signup:" + data.url;
  if (data.mode === "login") {
    write(data.session);
    try {
      localStorage.removeItem(intentKey);
    } catch {}
  }
  async function finishSignup(params) {
    const send = (outcome) => {
      if (active) setTriggerValue("confirmation", { outcome, access: read()?.access_token || "" });
    };
    if (params.has("error") || params.has("error_code")) return send("expired");
    const access = params.get("access_token"),
      refresh = params.get("refresh_token");
    if (
      params.get("type") !== "signup" ||
      !access ||
      !refresh ||
      access.length > 16384 ||
      refresh.length > 4096
    )
      return send("failed");
    try {
      host.textContent = "Confirming your account…";
      // Verify the email with this project's Auth service before trusting any
      // identity. No client-provided profile or expiry is used for the session.
      const response = await fetch(data.url + "/auth/v1/user", {
        headers: { apikey: data.key, Authorization: "Bearer " + access },
        redirect: "error",
        signal: AbortSignal.timeout(15000),
      });
      if (!response.ok) return send("failed");
      const user = await response.json();
      if (!active) return;
      if (!user.id || !user.email || !user.email_confirmed_at) return send("failed");
      const saved = read();
      if (saved && saved.user_id !== user.id) return send("conflict");
      let pending;
      try {
        pending = JSON.parse(localStorage.getItem(intentKey));
      } catch {}
      const expected = pending?.id === user.id && pending.until > Date.now();
      if (!expected && !saved && !(await confirmIdentity(host, user.email)))
        return send("cancelled");
      if (!active) return;
      const fresh = await refreshTokens(data, refresh);
      if (!fresh || fresh.user_id !== user.id) return send("failed");
      if (!active) return;
      if (read()?.access_token !== saved?.access_token) return send("conflict");
      write(fresh);
      if (expected)
        try {
          localStorage.removeItem(intentKey);
        } catch {}
      send("signup");
    } catch {
      send("failed");
    } finally {
      if (active) host.textContent = "";
    }
  }
  async function check() {
    let session = read();
    if (data.mode === "clear") {
      write(null);
      return;
    }
    if (data.mode === "idle") return;
    if (
      !session ||
      !session.refresh_token ||
      !session.access_token ||
      !Number.isFinite(session.expires_at)
    ) {
      write(null);
      emit(null);
      return;
    }
    if (session.expires_at * 1000 <= Date.now() + 90000) {
      // Re-read inside a lock so two tabs cannot rotate the same refresh token.
      session = await locked(async () => {
        const current = read();
        if (!current || current.expires_at * 1000 > Date.now() + 90000) return current;
        const next = await refreshTokens(data, current.refresh_token);
        if (read()?.refresh_token !== current.refresh_token) return read();
        write(next);
        return next;
      });
    }
    if (!active) return;
    if (!session || data.mode === "restore" || session.access_token !== data.current) {
      emit(session?.access_token);
      return;
    }
    timer = setTimeout(run, Math.max(5000, session.expires_at * 1000 - Date.now() - 85000));
  }
  function run() {
    check().catch(() => {
      if (!active) return;
      host.textContent = "Session refresh unavailable. Retrying…";
      timer = setTimeout(run, 15000);
    });
  }
  function changed(e) {
    if (e.key === key && data.mode !== "idle") emit(read()?.access_token);
  }
  window.addEventListener("storage", changed);
  const callback = takeConfirmation(window);
  // Email links start a new page load. On later renders only scrub any
  // mirrored fragment, never exchange its one-time credentials a second time.
  if (callback && data.mode === "restore") finishSignup(callback);
  else run();
  return () => {
    active = false;
    clearTimeout(timer);
    window.removeEventListener("storage", changed);
  };
}
