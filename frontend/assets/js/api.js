const API_BASE = "";

function showToast(message, type = "success") {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

async function api(path, { method = "GET", body, isForm = false } = {}) {
  const options = {
    method,
    credentials: "include",
    headers: {},
  };
  if (body !== undefined) {
    if (isForm) {
      options.body = body;
    } else {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
  }

  const res = await fetch(`${API_BASE}${path}`, options);
  let data = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!res.ok) {
    const message = (data && data.detail) || `Request failed (${res.status})`;
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }
  return data;
}

async function requireAuth(allowedRoles) {
  try {
    const user = await api("/api/auth/me");
    if (allowedRoles && !allowedRoles.includes(user.role)) {
      window.location.href = "/dashboard.html";
      return null;
    }
    return user;
  } catch {
    window.location.href = "/index.html";
    return null;
  }
}

async function logout() {
  try {
    await api("/api/auth/logout", { method: "POST" });
  } finally {
    window.location.href = "/index.html";
  }
}

function initials(name) {
  if (!name) return "?";
  return name.trim().charAt(0).toUpperCase();
}

function toolIconHtml(tool) {
  if (tool.icon_url) {
    return `<img src="${tool.icon_url}" alt="${tool.name}" onerror="this.parentElement.textContent='${(tool.name || "?").trim().charAt(0).toUpperCase()}'" />`;
  }
  return (tool.name || "?").trim().charAt(0).toUpperCase();
}

function formatDate(value) {
  if (!value) return "-";
  const d = new Date(value);
  return d.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
}
