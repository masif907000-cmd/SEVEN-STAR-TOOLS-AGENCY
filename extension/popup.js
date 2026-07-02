const API_BASE = "http://localhost:8010";

function $(id) {
  return document.getElementById(id);
}

function showAlert(message) {
  $("alert-box").innerHTML = `<div class="alert">${message}</div>`;
}

function clearAlert() {
  $("alert-box").innerHTML = "";
}

async function apiFetch(path, options = {}) {
  const { token } = await chrome.storage.local.get("token");
  const headers = options.headers || {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (options.body) headers["Content-Type"] = "application/json";

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error((data && data.detail) || `Request failed (${res.status})`);
  }
  return data;
}

async function showLoggedInView() {
  $("login-form").classList.add("hidden");
  $("logged-in-view").classList.remove("hidden");

  try {
    const me = await apiFetch("/api/auth/me");
    $("welcome-text").textContent = `Hi, ${me.username}`;

    const subs = await apiFetch("/api/me/subscriptions");
    const active = subs.filter((s) => s.status === "active");
    const list = $("subs-list");

    if (active.length === 0) {
      list.innerHTML = `<div class="subs-empty">No active subscriptions yet. Open the dashboard to subscribe.</div>`;
    } else {
      list.innerHTML = active
        .map(
          (s) => `
        <div class="sub-item">
          <span>${s.tool.name}</span>
          <a href="${s.tool.external_link || "#"}" data-link="${s.tool.external_link || ""}">Open &#8599;</a>
        </div>`
        )
        .join("");

      list.querySelectorAll("a[data-link]").forEach((a) => {
        a.addEventListener("click", (e) => {
          e.preventDefault();
          const link = a.dataset.link;
          if (link) chrome.tabs.create({ url: link });
        });
      });
    }
  } catch (err) {
    await chrome.storage.local.remove("token");
    $("login-form").classList.remove("hidden");
    $("logged-in-view").classList.add("hidden");
    showAlert("Session expired. Please log in again.");
  }
}

$("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  const form = new FormData(e.target);
  try {
    const result = await apiFetch("/api/auth/login-token", {
      method: "POST",
      body: JSON.stringify({ username: form.get("username"), password: form.get("password") }),
    });
    await chrome.storage.local.set({ token: result.access_token });
    await showLoggedInView();
  } catch (err) {
    showAlert(err.message);
  }
});

$("logout-link").addEventListener("click", async (e) => {
  e.preventDefault();
  await chrome.storage.local.remove("token");
  $("logged-in-view").classList.add("hidden");
  $("login-form").classList.remove("hidden");
});

$("open-dashboard").addEventListener("click", () => {
  chrome.tabs.create({ url: `${API_BASE}/dashboard.html` });
});

(async function init() {
  const { token } = await chrome.storage.local.get("token");
  if (token) await showLoggedInView();
})();
