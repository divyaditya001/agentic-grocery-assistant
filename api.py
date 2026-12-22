import uuid
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from src.agent import build_agent, chat
from src.database import ChatMessage, ChatSession, Order, Product, get_session, init_db

import time
from collections import defaultdict
from sqlalchemy import func
from src.database import AgentAuditLog

load_dotenv(override=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Shopping Agent API", lifespan=lifespan)
agent = build_agent()


class ChatRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = "default_user"
    message: str = Field(..., min_length=1, max_length=1000)

# Simple in-memory sliding-window rate limiter (20 requests / 60 seconds per user)
RATE_LIMIT_MAX = 20
RATE_LIMIT_WINDOW_SEC = 60
_user_request_timestamps: dict[str, list[float]] = defaultdict(list)


def check_rate_limit(user_id: str) -> None:
    now = time.time()
    window_start = now - RATE_LIMIT_WINDOW_SEC
    timestamps = [t for t in _user_request_timestamps[user_id] if t > window_start]
    if len(timestamps) >= RATE_LIMIT_MAX:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please wait a minute before sending more messages.",
        )
    timestamps.append(now)
    _user_request_timestamps[user_id] = timestamps


@app.get("/")
def home():
    return {"message": "Welcome"}


@app.get("/products")
def list_products(session: Session = Depends(get_session)):
    products = session.exec(select(Product).order_by(Product.category, Product.name)).all()
    return {"products": [p.model_dump() for p in products]}


@app.get("/orders")
def list_orders(session: Session = Depends(get_session)):
    orders = session.exec(select(Order).order_by(Order.id.desc())).all()
    return {"orders": [o.model_dump() for o in orders]}


@app.get("/sessions/{user_id}")
def list_user_sessions(user_id: str, session: Session = Depends(get_session)):
    """List all saved conversations for a user, newest first."""
    stmt = (
        select(ChatSession)
        .where(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc())
    )
    sessions = session.exec(stmt).all()
    return {"sessions": [s.model_dump() for s in sessions]}


@app.get("/sessions/{session_id}/messages")
def get_session_messages(session_id: str, session: Session = Depends(get_session)):
    """Restore message history when reloading the page or switching sessions."""
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id.asc())
    )
    messages = session.exec(stmt).all()
    return {
        "session_id": session_id,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
    }


@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    check_rate_limit(req.user_id)
    try:
        reply = chat(
            agent=agent,
            session_id=req.session_id,
            user_message=req.message,
            user_id=req.user_id,
        )
        return {"session_id": req.session_id, "reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
def get_agent_metrics(session: Session = Depends(get_session)):
    """Expose observability KPIs: request count, avg latency, and token consumption."""
    total_turns = session.exec(select(func.count(AgentAuditLog.id))).one()
    avg_latency = session.exec(select(func.avg(AgentAuditLog.latency_ms))).one() or 0
    total_in = session.exec(select(func.sum(AgentAuditLog.input_tokens))).one() or 0
    total_out = session.exec(select(func.sum(AgentAuditLog.output_tokens))).one() or 0
    recent_logs = session.exec(
        select(AgentAuditLog).order_by(AgentAuditLog.id.desc()).limit(10)
    ).all()

    return {
        "total_turns": total_turns,
        "avg_latency_ms": round(float(avg_latency), 1),
        "total_input_tokens": int(total_in),
        "total_output_tokens": int(total_out),
        "recent_logs": [log.model_dump() for log in recent_logs],
    }