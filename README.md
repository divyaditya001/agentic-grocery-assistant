[View Live Project](https://YOUR-SERVICE.onrender.com)
# 🛒 AI Grocery Shopping & Inventory Assistant

A full-stack, multi-user, tool-calling AI shopping assistant built with **LangChain**, **Google Gemini (`gemini-3.5-flash-lite`)**, **FastAPI**, **PostgreSQL 18 (SQLModel)**, **HTML/Tailwind CSS/JavaScript**, and **Docker**.

Users can search grocery inventory by price, rating, category, or organic status, place concurrent-safe orders, track their own order history, and resume conversations across browser reloads, all backed by persistent server-side memory, business-rule guardrails, and structured observability.

---

## ✨ Key Engineering Highlights

* **Concurrency-Safe Transactions:** Uses PostgreSQL row-level locking (`SELECT ... FOR UPDATE` via SQLModel `.with_for_update()`) inside `place_order` to prevent inventory race conditions and overselling under simultaneous requests.
* **Per-User Persistence:** Users, conversations, messages and orders are stored in PostgreSQL. The browser remembers only the selected user, the open conversation and the unsent cart.
* **User-Scoped Agent Tools:** `place_order` and `view_orders` receive the user ID from the server-side run configuration, so the model never chooses it.
* **Guardrails:**
  * Business-rule quantity caps (`MAX_ORDER_QUANTITY = 20`) and input length limits (`max_length=1000`).
  * LangGraph `recursion_limit` to stop runaway tool-calling loops and protect Gemini API quotas.
  * In-memory sliding-window rate limiter on `POST /chat`.
* **Observability & Telemetry:** Logs every agent turn as structured JSON to stdout and persists latency (`ms`), token usage (`input_tokens`, `output_tokens`), and invoked tools to `agent_audit_logs` (exposed via `GET /metrics`).
* **Single-Service Frontend:** FastAPI serves both the API and the web pages from one container (`Dockerfile.api`), orchestrated locally with PostgreSQL 18 and pgAdmin 4 via `docker-compose.yml`, and deployed on Render with Render Postgres.

---

## 🏗️ Architecture

```text
Web UI (static/: HTML, Tailwind CSS, app.js)
│  REST / JSON (user_id, session_id, message)
▼
FastAPI Backend (api.py :8000)
├── /, /catalog, /orders-view, /overview
├── /chat, /users, /sessions/{user_id}, /sessions/{session_id}/messages
├── /products, /orders, /metrics
└── Rate Limiter + Pydantic Validation
│
▼
LangChain / LangGraph Agent (src/agent.py)
├── Model: Google Gemini (gemini-3.5-flash-lite)
├── Read Tools: search_products, view_orders
└── Write Tool: place_order (FOR UPDATE row lock)
│
▼
PostgreSQL 18 (SQLModel ORM)
├── users            (user profiles)
├── products         (catalog & live stock)
├── orders           (per-user order ledger)
├── chat_sessions    (saved conversations)
├── chat_messages    (conversation history)
└── agent_audit_logs (latency, tokens & tool telemetry)
```

---

## 📁 Project Structure

```text
Shopping_agent/
├── api.py                 # FastAPI backend, page routes, rate limiting & /metrics
├── src/
│   ├── agent.py           # Gemini LangChain agent, tools, guardrails & telemetry
│   └── database.py        # SQLModel schemas, migration & initial seeding
├── static/
│   ├── index.html         # AI assistant chat & order summary
│   ├── catalog.html       # Product catalog & filters
│   ├── orders.html        # Order history
│   ├── overview.html      # Dashboard
│   ├── app.js             # Frontend logic for all pages
│   └── tailwind-config.js # Design tokens
├── docs/
│   └── agentic_grocery_assistant_design_system.md
├── update_inventory.sql   # Inventory update script (reads products.csv)
├── Dockerfile.api         # FastAPI container image
├── docker-compose.yml     # Local orchestration (Postgres 18, pgAdmin 4, API)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── .gitignore             # Files kept out of Git
└── .dockerignore          # Files kept out of Docker builds
```

---

## 🚀 Getting Started

1. Copy `.env.example` to `.env` and fill in the values:

   ```dotenv
   GOOGLE_API_KEY=your_api_key
   DATABASE_URL=postgresql://postgres:your_password@localhost:5433/shopping_agent
   ```

2. Run `docker compose up -d --build`.
3. Open http://localhost:8000.

---

## ☁️ Deployment (Render)

1. Create a Render Postgres database.
2. Create a Web Service from this repository with the Docker runtime and `Dockerfile.api`.
3. Set `DATABASE_URL` (the Internal Database URL) and `GOOGLE_API_KEY`.

Tables are created, and older databases upgraded, when the app starts.

---

## ⚠️ Limitations

* User selection is not a login: anyone who can open the app can act as any user.
* Catalog search uses the same database account as writes.
