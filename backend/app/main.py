from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routers import (
    admin_plans,
    admin_tools,
    admin_users,
    auth,
    payment_methods,
    payments,
    subscriptions,
    tools,
)

app = FastAPI(title="Seven Star SEO Tools API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"chrome-extension://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

upload_root = Path(settings.upload_dir)
upload_root.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(upload_root)), name="uploads")

app.include_router(auth.router)
app.include_router(tools.router)
app.include_router(admin_tools.router)
app.include_router(admin_plans.router)
app.include_router(subscriptions.router)
app.include_router(payments.router)
app.include_router(admin_users.router)
app.include_router(payment_methods.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
