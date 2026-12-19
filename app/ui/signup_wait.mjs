// The open registration tab checks one opaque receipt. It never polls the
// password endpoint and does not persist the receipt proof or form fields.
export default function watchSignup({ parentElement, data, setTriggerValue }) {
  const host = parentElement.querySelector("#tf-signup-wait");
  const intent = "thermoforge:signup:" + data.url;
  const key = "thermoforge:auth:v2:" + data.url;
  const deadline = Date.now() + data.remaining;
  const controller = new AbortController();
  let timer, expiry;
  let stopped = false;
  let checking = false;
  let delay = 3000;

  function dispose() {
    if (stopped) return;
    stopped = true;
    controller.abort();
    clearTimeout(timer);
    clearTimeout(expiry);
    window.removeEventListener("storage", changed);
    document.removeEventListener("visibilitychange", visible);
  }

  function finish(outcome, access) {
    if (stopped) return;
    dispose();
    setTriggerValue("result", { id: data.id, outcome, access });
  }

  function savedSession() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (!saved) return false;
      if (saved.user_id === data.id && saved.access_token) finish("shared", saved.access_token);
      else finish("conflict");
      return true;
    } catch {
      return false;
    }
  }

  function changed(event) {
    if (event.key === key && !savedSession()) finish("cancelled");
    if (event.key === intent && event.newValue && !savedSession()) finish("cancelled");
  }

  function visible() {
    if (document.visibilityState === "visible" && !checking) {
      clearTimeout(timer);
      check();
    }
  }

  async function check() {
    if (stopped || checking || savedSession()) return;
    if (Date.now() >= deadline) return finish("expired");
    checking = true;
    try {
      const response = await fetch(data.url + "/rest/v1/rpc/thermoforge_signup_confirmed", {
        method: "POST",
        headers: { apikey: data.key, "Content-Type": "application/json" },
        body: JSON.stringify({ signup_id: data.id, proof: data.proof }),
        redirect: "error",
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
      });
      if ([400, 401, 403, 404].includes(response.status)) return finish("unavailable");
      if (!response.ok) throw Error("Unavailable");
      const ready = await response.json();
      if (stopped || savedSession()) return;
      if (Date.now() >= deadline) return finish("expired");
      if (ready === true) return finish("ready");
      host.textContent = "Waiting for email verification…";
      delay = data.remaining - (deadline - Date.now()) < 60000 ? 4000 : 10000;
    } catch {
      if (stopped) return;
      host.textContent = "Connection interrupted. Retrying…";
      delay = Math.min(delay * 2, 30000);
    } finally {
      checking = false;
    }
    timer = setTimeout(check, delay);
  }

  if (data.remaining <= 0) {
    finish("expired");
    return dispose;
  }
  if (savedSession()) return dispose;
  try {
    localStorage.setItem(intent, JSON.stringify({ id: data.id, until: Date.now() + 3600000 }));
  } catch {
    /* A confirmed session can still be opened in this tab. */
  }
  host.textContent = "Waiting for email verification…";
  window.addEventListener("storage", changed);
  document.addEventListener("visibilitychange", visible);
  expiry = setTimeout(() => finish("expired"), data.remaining);
  timer = setTimeout(check, delay);
  return dispose;
}
