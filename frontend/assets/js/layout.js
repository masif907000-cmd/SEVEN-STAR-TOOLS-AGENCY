const NAV_ITEMS = {
  user: [
    { key: "dashboard", label: "My Tools", href: "/dashboard.html", icon: "&#128295;" },
    { key: "shop", label: "Shop", href: "/shop.html", icon: "&#128722;" },
    { key: "profile", label: "My Profile", href: "/profile.html", icon: "&#128100;" },
  ],
  tool_admin: [
    { key: "admin-tools", label: "Update Panel", href: "/admin/tools.html", icon: "&#128295;" },
  ],
  super_admin: [
    { key: "admin-reseller", label: "Reseller Panel", href: "/admin/reseller.html", icon: "&#129309;" },
  ],
  main_admin: [
    { key: "admin-dashboard", label: "Overview", href: "/admin/dashboard.html", icon: "&#9632;" },
    { key: "admin-tools", label: "Update Panel", href: "/admin/tools.html", icon: "&#128295;" },
    { key: "admin-plans", label: "Plans", href: "/admin/plans.html", icon: "&#127873;" },
    { key: "admin-reseller", label: "Reseller Panel", href: "/admin/reseller.html", icon: "&#129309;" },
    { key: "admin-users", label: "Users", href: "/admin/users.html", icon: "&#128101;" },
    { key: "admin-payments", label: "Payments", href: "/admin/payments.html", icon: "&#128176;" },
    { key: "admin-admins", label: "Admin Accounts", href: "/admin/admins.html", icon: "&#128274;" },
    { key: "admin-methods", label: "Payment Methods", href: "/admin/payment-methods.html", icon: "&#9881;" },
  ],
};

function renderSidebar(activeKey, user) {
  const container = document.getElementById("sidebar");
  if (!container) return;

  const role = user.role;
  let items = NAV_ITEMS[role] || NAV_ITEMS.user;

  const links = items
    .map(
      (item) => `
      <a class="nav-link ${item.key === activeKey ? "active" : ""}" href="${item.href}">
        <span>${item.icon}</span> ${item.label}
      </a>`
    )
    .join("");

  const userViewLink =
    role === "main_admin"
      ? `<a class="nav-link" href="/dashboard.html"><span>&#8634;</span> User View</a>`
      : "";

  container.innerHTML = `
    <div class="sidebar">
      <div class="brand">
        <h2>Seven Star <span style="color:var(--primary-light)">Tools</span></h2>
        <p>Digital Tools Suite</p>
      </div>
      <div class="nav-section">${links}${userViewLink}</div>
      <div class="sidebar-footer">
        <a class="nav-link" href="#" onclick="logout(); return false;"><span>&#8618;</span> Logout</a>
      </div>
    </div>
  `;
}

function renderTopbar(title, subtitle, user) {
  const container = document.getElementById("topbar");
  if (!container) return;
  container.innerHTML = `
    <div>
      <h1>${title}</h1>
      <p>${subtitle}</p>
    </div>
    <div class="avatar">${initials(user.full_name || user.username)}</div>
  `;
}
