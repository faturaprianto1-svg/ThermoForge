// Only Auth can issue or verify these credentials. Never send tokens in URLs.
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
  if (data.mode === "login") write(data.session);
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
        const response = await fetch(data.url + "/auth/v1/token?grant_type=refresh_token", {
          method: "POST",
          headers: { apikey: data.key, "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: current.refresh_token }),
          signal: AbortSignal.timeout(15000),
        });
        if (read()?.refresh_token !== current.refresh_token) return read();
        if ([400, 401, 403].includes(response.status)) {
          write(null);
          return null;
        }
        if (!response.ok) throw Error("Refresh unavailable");
        const { access_token, refresh_token, expires_at, user } = await response.json();
        const next = { access_token, refresh_token, expires_at, user_id: user.id };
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
  run();
  return () => {
    active = false;
    clearTimeout(timer);
    window.removeEventListener("storage", changed);
  };
}
