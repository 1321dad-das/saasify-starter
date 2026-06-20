# 🏗️ Saasify Starter

**Production-ready Python SaaS starter kit.**  
Launch your SaaS in days, not months.

> 💰 Built for indie hackers who want to ship fast and start charging.

## What's Included

- ⚡ **FastAPI** — Modern, high-performance Python web framework
- 🔐 **Auth System** — JWT tokens, refresh tokens, password hashing
- 💳 **Stripe Payments** — Checkout sessions, webhooks, subscription tiers
- 📊 **Admin Dashboard** — User management, payment tracking
- 🗄️ **SQLAlchemy + Alembic** — Robust ORM with migration support
- 📦 **Docker Ready** — Dockerfile + docker-compose.yml included
- 🚦 **Rate Limiting** — Built-in API protection
- 📝 **API Key Management** — For public APIs
- 📋 **Audit Logging** — Track all important actions
- 🧪 **Pytest + Ruff** — Testing and linting setup
- 🤖 **AI Ready** — Optional OpenAI integration

## Quick Start

```bash
# Install
uv pip install saasify-starter

# Create a new project
saasify new my-saas

# Start developing
cd my-saas
uv pip install -e ".[dev]"
uvicorn src.my_saas.app:app --reload
```

## Project Structure

```
my-saas/
├── src/my_saas/
│   ├── __init__.py
│   ├── app.py          # FastAPI app
│   ├── config.py       # Settings
│   ├── database.py     # DB setup
│   ├── models.py       # SQLAlchemy models
│   ├── auth.py         # JWT + password hashing
│   ├── payments.py     # Stripe integration
│   └── routes/
│       ├── auth.py     # Login/register
│       ├── users.py    # User management
│       ├── payments.py # Checkout/webhook
│       ├── health.py   # Health check
│       └── dashboard.py # Admin dashboard
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── .env.example
```

## Features

### Authentication
- JWT access + refresh tokens
- Bcrypt password hashing
- User registration and login
- Admin role support

### Payments
- Stripe Checkout integration
- Subscription tiers (Free/Pro/Enterprise)
- Webhook handling
- Payment history tracking

### User Management
- Profile updates
- API key management
- Audit logging
- Rate limiting

## Pricing

**$49** — Lifetime license with 1 year of updates.  
Use for unlimited personal and commercial projects.

## Who Is This For?

- Indie hackers launching their first SaaS
- Developers tired of setting up auth/payments from scratch
- Teams who want a standardized Python backend
- Anyone who wants to go from idea to revenue in days

## Requirements

- Python 3.9+
- Stripe account (for payments)
- Optional: Redis (for session/cache)

## License

MIT License — Build and sell whatever you want.
