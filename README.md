# Seven Star Tools

A subscription dashboard for your own digital tools — FastAPI backend, plain HTML/CSS/JS frontend, PostgreSQL database, manual JazzCash/EasyPaisa payment approval, and a quick-access browser extension.

## 1. Backend setup

```
cd backend
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env` and set `DATABASE_URL` to your PostgreSQL connection string, e.g.:

```
DATABASE_URL=postgresql+psycopg2://<role>:<password>@localhost:5432/<database>
```

Then run migrations and seed placeholder data:

```
alembic revision --autogenerate -m "init schema"
alembic upgrade head
py seed.py
```

`seed.py` prints a generated `superadmin` username/password the first time it runs — save it, then log in and change the password from `My Profile`.

## 2. Run the server

```
uvicorn app.main:app --reload --port 8010
```

(Port 8010 is used because 8000 is already taken by another local project on this machine. Change it freely if that's not the case for you — just update `extension/popup.js` and `extension/manifest.json` to match.)

Open `http://localhost:8010/index.html` — this serves both the API (`/api/...`) and the frontend (`frontend/` folder) from the same origin, so login cookies work without extra CORS setup.

- API docs: `http://localhost:8010/docs`
- Health check: `http://localhost:8010/api/health`

## 3. Roles

- `user` — registers, buys tool subscriptions via Shop, manually pays via JazzCash/EasyPaisa, uploads proof.
- `tool_admin` — manages the tool catalog (`/admin/tools.html`).
- `super_admin` — everything: tools, users, payment review/approval, admin accounts, payment method config.

The first `super_admin` is created by `seed.py`. Create more admin accounts from `Admin Accounts` in the sidebar once logged in as `super_admin`.

## 4. Browser extension

1. Go to `chrome://extensions`, enable Developer Mode.
2. Click "Load unpacked" and select the `extension/` folder.
3. Click the extension icon, log in — it lists your active subscriptions and opens each tool's link directly, or opens the full dashboard.

The extension only talks to `http://localhost:8010` for now. When you put this online with a real domain, update `API_BASE` in `extension/popup.js` and `host_permissions` in `extension/manifest.json`, then reload the extension.

## 5. Tool types

- **Subscription tools** — your own paid tools. Users buy access via Shop (JazzCash/EasyPaisa proof upload, admin approves), or `super_admin` can manually activate access from `Reseller Panel` (`/admin/reseller.html`) for offline/cash sales — no payment proof needed there.
- **Affiliate / referral tools** — a free directory (ChatGPT, Semrush, Jasper AI, Grok, etc., seeded by `seed.py`) that link straight to each provider's own official site. Clicking "Visit" just opens their signup page in a new tab — there is no shared login, no payment, and no account pooling. Each user creates their own account directly with that company. Mark a tool as affiliate via the "Free referral link" checkbox in `Update Panel`.

## 6. Notes

- Tool listings are placeholders (`seed.py`) — edit/replace them from `Manage Tools` once you have your real tools and their links.
- Payment proof images are stored in `backend/uploads/payment_proofs/` and served at `/uploads/payment_proofs/<file>`.
- `backend/.env` is local-only — never commit it (it holds your DB password and JWT secret).
