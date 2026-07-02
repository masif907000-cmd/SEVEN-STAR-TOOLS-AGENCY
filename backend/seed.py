"""Seed an initial super_admin, a tool_admin, placeholder tools, and payment methods.

Run after migrations: py seed.py
"""
import secrets

from app.core.security import hash_password
from app.database import SessionLocal
from app.models.payment import PaymentMethodType
from app.models.payment_method import PaymentMethod
from app.models.tool import Tool
from app.models.user import User, UserRole

PLACEHOLDER_TOOLS = [
    {
        "name": "AI Content Writer",
        "description": "Generate SEO-friendly articles, blog posts, and product descriptions.",
        "category": "Writing",
        "price": 500,
        "duration_days": 30,
        "external_link": "https://example.com/tools/ai-writer",
    },
    {
        "name": "Keyword Research Pro",
        "description": "Find high-volume, low-competition keywords for your niche.",
        "category": "SEO",
        "price": 800,
        "duration_days": 30,
        "external_link": "https://example.com/tools/keyword-research",
    },
    {
        "name": "Plagiarism & Grammar Checker",
        "description": "Check your content for plagiarism and grammar mistakes.",
        "category": "Writing",
        "price": 400,
        "duration_days": 30,
        "external_link": "https://example.com/tools/grammar-checker",
    },
    {
        "name": "Backlink Analyzer",
        "description": "Audit backlinks for your site or any competitor's domain.",
        "category": "SEO",
        "price": 1200,
        "duration_days": 30,
        "external_link": "https://example.com/tools/backlink-analyzer",
    },
]

# Curated referral directory: each entry links straight to the tool's own official
# site (signup/pricing page). We never hold or share login sessions for these —
# users create their own account directly with that company. No price/payment here.
AFFILIATE_TOOLS = [
    ("ChatGPT", "AI Chat", "chat.openai.com"),
    ("Claude", "AI Chat", "claude.ai"),
    ("Google Gemini", "AI Chat", "gemini.google.com"),
    ("Grok", "AI Chat", "x.ai"),
    ("Perplexity AI", "AI Search", "www.perplexity.ai"),
    ("Jasper AI", "AI Writing", "www.jasper.ai"),
    ("Copy.ai", "AI Writing", "www.copy.ai"),
    ("Writesonic", "AI Writing", "writesonic.com"),
    ("Grammarly", "Writing", "www.grammarly.com"),
    ("QuillBot", "Writing", "quillbot.com"),
    ("Semrush", "SEO", "www.semrush.com"),
    ("Ahrefs", "SEO", "ahrefs.com"),
    ("Moz Pro", "SEO", "moz.com"),
    ("SpyFu", "SEO", "www.spyfu.com"),
    ("Surfer SEO", "SEO", "surferseo.com"),
    ("Frase", "SEO", "www.frase.io"),
    ("Notion AI", "Productivity", "www.notion.so"),
    ("ClickUp", "Productivity", "clickup.com"),
    ("Canva", "Design", "www.canva.com"),
    ("Envato Elements", "Design", "elements.envato.com"),
    ("Midjourney", "AI Image", "www.midjourney.com"),
    ("Leonardo AI", "AI Image", "leonardo.ai"),
    ("ElevenLabs", "AI Voice", "elevenlabs.io"),
    ("Descript", "Audio/Video", "www.descript.com"),
    ("Otter.ai", "Transcription", "otter.ai"),
]


def slugify(value: str) -> str:
    import re

    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def main():
    db = SessionLocal()
    try:
        generated_password = None
        if not db.query(User).filter(User.role == UserRole.super_admin).first():
            generated_password = secrets.token_urlsafe(12)
            super_admin = User(
                username="superadmin",
                email="superadmin@sevenstartools.com",
                full_name="Super Admin",
                password_hash=hash_password(generated_password),
                role=UserRole.main_admin,
            )
            db.add(super_admin)
            print("Created super_admin account:")
            print("  username: superadmin")
            print(f"  password: {generated_password}")
            print("  (change this password after first login)")
        else:
            print("super_admin already exists, skipping.")

        for data in PLACEHOLDER_TOOLS:
            if db.query(Tool).filter(Tool.slug == slugify(data["name"])).first():
                continue
            db.add(Tool(slug=slugify(data["name"]), is_premium=True, is_active=True, **data))
        print(f"Seeded {len(PLACEHOLDER_TOOLS)} placeholder tools (skipping any that already exist).")

        for name, category, domain in AFFILIATE_TOOLS:
            slug = slugify(name)
            if db.query(Tool).filter(Tool.slug == slug).first():
                continue
            db.add(
                Tool(
                    slug=slug,
                    name=name,
                    description=f"Visit {name}'s official site to sign up directly.",
                    category=category,
                    icon_url=f"https://www.google.com/s2/favicons?sz=128&domain={domain}",
                    price=0,
                    duration_days=0,
                    external_link=f"https://{domain}",
                    is_premium=True,
                    is_active=True,
                    is_affiliate=True,
                )
            )
        print(f"Seeded {len(AFFILIATE_TOOLS)} affiliate referral tools (official links, no shared accounts).")

        for method_name, account_number, account_title in [
            (PaymentMethodType.jazzcash, "0300-0000000", "Seven Star Tools"),
            (PaymentMethodType.easypaisa, "0300-0000000", "Seven Star Tools"),
        ]:
            if db.query(PaymentMethod).filter(PaymentMethod.method_name == method_name).first():
                continue
            db.add(
                PaymentMethod(
                    method_name=method_name,
                    account_number=account_number,
                    account_title=account_title,
                    instructions="Send payment to this account, then upload your receipt screenshot here.",
                    is_active=True,
                )
            )
        print("Seeded default payment method placeholders (update real account numbers in the admin panel).")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
