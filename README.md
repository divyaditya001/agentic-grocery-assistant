[View Live Project](https://agentic-grocery-assistant-phaodyc98pzs85awnyd35q.streamlit.app/)
# 🛒 AI Grocery Shopping & Inventory Assistant

A full-stack, multi-user, tool-calling AI shopping assistant built with **LangChain**, **Google Gemini (`gemini-3.5-flash-lite`)**, **FastAPI**, **PostgreSQL 18 (SQLModel)**, **Streamlit**, and **Docker**.

Users can search grocery inventory by price, rating, category, or organic status, place concurrent-safe orders, inspect order history, and resume conversations across browser reloads—all backed by persistent server-side memory, database-level guardrails, and structured observability.

---

## ✨ Key Engineering Highlights

* **Concurrency-Safe Transactions:** Uses PostgreSQL row-level locking (`SELECT ... FOR UPDATE` via SQLModel `.with_for_update()`) inside `place_order` to prevent inventory race conditions and overselling under simultaneous requests.
* **Server-Side Persistent Sessions:** Moves conversation history out of frontend state into PostgreSQL (`chat_sessions` and `chat_messages`). Streamlit persists only a `session_id` in the URL query string (`?session_id=...`), allowing seamless session switching and reload recovery.
* **Defense-in-Depth Guardrails:**
  * Dedicated read-only PostgreSQL role (`readonly_agent`) for catalog search (`search_products`).
  * Business-rule quantity caps (`MAX_ORDER_QUANTITY = 20`) and input length limits (`max_length=1000`).
  * LangGraph `recursion_limit` to stop runaway tool-calling loops and protect Gemini API quotas.
  * In-memory sliding-window rate limiter on `POST /chat`.
* **Observability & Telemetry:** Logs every agent turn as structured JSON to stdout and persists latency (`ms`), token usage (`input_tokens`, `output_tokens`), and invoked tools to `agent_audit_logs` (exposed via `GET /metrics`).
* **Containerized Multi-Service Stack:** Separate Dockerfiles for the FastAPI backend (`Dockerfile.api`) and Streamlit frontend (`Dockerfile.ui`), orchestrated locally with PostgreSQL 18 and pgAdmin 4 via `docker-compose.yml`.

---

## 🏗️ Architecture
Streamlit UI (app.py :8501)   
│  REST / JSON (session_id, message)  
▼  
FastAPI Backend (api.py :8000)  
├── /chat, /sessions/{user_id}, /sessions/{session_id}/messages  
├── /products, /orders, /metrics  
└── Rate Limiter + Pydantic Validation  
│  
▼  
LangChain / LangGraph Agent (src/agent.py)   
├── Model: Google Gemini (gemini-3.5-flash-lite)  
├── Read Tool:  search_products  ──► readonly_agent role (SELECT only)  
└── Write Tool: place_order      ──► primary engine (FOR UPDATE row lock)  
│  
▼  
PostgreSQL 18 (SQLModel ORM)  
├── products         (catalog & live stock)  
├── orders           (order ledger)  
├── chat_sessions    (multi-user sessions)  
├── chat_messages    (persisted conversation history)  
└── agent_audit_logs (latency, tokens & tool telemetry)  
  
---

## 📁 Project Structure

```text
Shopping_agent/
├── api.py                 # FastAPI backend, REST routes, rate limiting & /metrics
├── app.py                 # Streamlit multi-tab dashboard & session switcher
├── src/
│   ├── agent.py           # Gemini LangChain agent, tools, guardrails & telemetry
│   └── database.py        # SQLModel schemas, dual DB engines & initial seeding
├── Dockerfile.api         # FastAPI container image
├── Dockerfile.ui          # Streamlit container image
├── docker-compose.yml     # Local orchestration (Postgres 18, pgAdmin 4, API, UI)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template (safe to commit)
├── .gitignore             # Excludes .env, .venv, __pycache__, *.db
└── .dockerignore          # Excludes local artifacts from Docker builds
