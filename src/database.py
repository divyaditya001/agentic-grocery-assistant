import os
import uuid
from datetime import datetime, timezone
from typing import Optional
from dotenv import load_dotenv
from sqlalchemy import inspect, text
from sqlmodel import Field, Session, SQLModel, create_engine, select

load_dotenv(override=True)

raw_db_url = os.getenv("DATABASE_URL")
if not raw_db_url:
    raise ValueError("DATABASE_URL is missing in .env")

DATABASE_URL = raw_db_url.replace("postgres://", "postgresql://", 1)
READONLY_DATABASE_URL = DATABASE_URL
#  READONLY_DATABASE_URL = os.getenv("READONLY_DATABASE_URL", DATABASE_URL).replace(
#     "postgres://", "postgresql://", 1
# )

# Primary read-write engine (orders, sessions, audit logs)
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)

# Read-only engine (strictly for catalog searches)
readonly_engine = create_engine(READONLY_DATABASE_URL, echo=False, pool_pre_ping=True)


class Product(SQLModel, table=True):
    __tablename__ = "products"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    category: str = Field(index=True)
    price: float
    rating: float = Field(default=0.0)
    is_organic: bool = Field(default=False)
    stock: int = Field(default=0)


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    name: str = Field(unique=True, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Order(SQLModel, table=True):
    __tablename__ = "orders"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(default="default_user", index=True)
    product_id: int = Field(foreign_key="products.id")
    product_name: str
    quantity: int
    total_price: float
    status: str = Field(default="Confirmed")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatSession(SQLModel, table=True):
    __tablename__ = "chat_sessions"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_id: str = Field(default="default_user", index=True)
    title: str = Field(default="New Shopping Session")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatMessage(SQLModel, table=True):
    __tablename__ = "chat_messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(foreign_key="chat_sessions.id", index=True)
    role: str
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AgentAuditLog(SQLModel, table=True):
    __tablename__ = "agent_audit_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True)
    user_id: str
    latency_ms: int
    input_tokens: int = Field(default=0)
    output_tokens: int = Field(default=0)
    tools_called: str = Field(default="")
    status: str = Field(default="success")
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


def _migrate_users() -> None:
    """create_all() never alters existing tables, so upgrade older databases here."""
    columns = {c["name"] for c in inspect(engine).get_columns("orders")}
    if "user_id" not in columns:
        with engine.begin() as conn:
            conn.execute(text(
                "ALTER TABLE orders ADD COLUMN user_id VARCHAR NOT NULL DEFAULT 'default_user'"
            ))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_orders_user_id ON orders (user_id)"))

    # Register default_user plus anyone who already has saved conversations.
    with Session(engine) as session:
        known = set(session.exec(select(User.id)).all())
        existing = set(session.exec(select(ChatSession.user_id)).all()) | {"default_user"}
        for user_id in existing - known:
            name = "Default user" if user_id == "default_user" else user_id
            session.add(User(id=user_id, name=name))
        session.commit()


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    _migrate_users()

    with Session(engine) as session:
        if session.exec(select(Product)).first():
            return

        initial_products = initial_products = [
            # Dairy
            Product(name="Organic Whole Milk (1 Gallon)", category="Dairy", price=4.99, rating=4.8, is_organic=True, stock=25),
            Product(name="Free-Range Brown Eggs (12 ct)", category="Dairy", price=5.49, rating=4.9, is_organic=True, stock=30),
            Product(name="Greek Yogurt Plain (32 oz)", category="Dairy", price=5.29, rating=4.7, is_organic=False, stock=22),
            Product(name="Sharp Cheddar Cheese (8 oz)", category="Dairy", price=4.49, rating=4.6, is_organic=False, stock=28),
            Product(name="Salted Butter (16 oz)", category="Dairy", price=5.79, rating=4.8, is_organic=True, stock=16),

            # Bakery
            Product(name="Sourdough Bread Loaf", category="Bakery", price=4.25, rating=4.6, is_organic=False, stock=15),
            Product(name="Whole Wheat Bread", category="Bakery", price=3.99, rating=4.4, is_organic=True, stock=20),
            Product(name="Butter Croissants (4 pack)", category="Bakery", price=6.49, rating=4.7, is_organic=False, stock=10),
            Product(name="Blueberry Muffins (4 pack)", category="Bakery", price=5.25, rating=4.3, is_organic=False, stock=0),

            # Pantry
            Product(name="Raw Wildflower Honey (16 oz)", category="Pantry", price=8.99, rating=4.9, is_organic=True, stock=18),
            Product(name="Extra Virgin Olive Oil (500 ml)", category="Pantry", price=12.50, rating=4.8, is_organic=True, stock=12),
            Product(name="Rolled Oats (32 oz)", category="Pantry", price=3.79, rating=4.5, is_organic=False, stock=40),
            Product(name="Brown Basmati Rice (2 lb)", category="Pantry", price=4.79, rating=4.6, is_organic=True, stock=35),
            Product(name="Creamy Peanut Butter (16 oz)", category="Pantry", price=4.59, rating=4.5, is_organic=False, stock=27),
            Product(name="Marinara Sauce (24 oz)", category="Pantry", price=5.49, rating=4.4, is_organic=True, stock=24),

            # Produce
            Product(name="Hass Avocados (4 pack)", category="Produce", price=5.99, rating=4.7, is_organic=True, stock=20),
            Product(name="Bananas (2 lb)", category="Produce", price=1.49, rating=4.5, is_organic=False, stock=50),
            Product(name="Baby Spinach (10 oz)", category="Produce", price=3.99, rating=4.4, is_organic=True, stock=18),
            Product(name="Honeycrisp Apples (3 lb)", category="Produce", price=6.99, rating=4.8, is_organic=False, stock=25),
            Product(name="Strawberries (1 lb)", category="Produce", price=4.99, rating=4.2, is_organic=True, stock=8),

            # Beverages
            Product(name="Cold Brew Coffee (32 oz)", category="Beverages", price=6.99, rating=4.6, is_organic=True, stock=14),
            Product(name="Orange Juice (52 oz)", category="Beverages", price=4.79, rating=4.5, is_organic=False, stock=19),
            Product(name="Green Tea Bags (20 ct)", category="Beverages", price=3.49, rating=4.7, is_organic=True, stock=32),

            # Snacks
            Product(name="Roasted Almonds (12 oz)", category="Snacks", price=7.99, rating=4.8, is_organic=False, stock=21),
            Product(name="Dark Chocolate Bar 70% (3.5 oz)", category="Snacks", price=3.29, rating=4.7, is_organic=True, stock=45),
            Product(name="Sea Salt Tortilla Chips (11 oz)", category="Snacks", price=3.69, rating=4.3, is_organic=False, stock=33),

            # Frozen
            Product(name="Frozen Mixed Berries (16 oz)", category="Frozen", price=5.19, rating=4.6, is_organic=True, stock=17),
            Product(name="Frozen Green Peas (16 oz)", category="Frozen", price=2.29, rating=4.4, is_organic=False, stock=38),
        ]
        session.add_all(initial_products)
        session.commit()


def get_session():
    with Session(engine) as session:
        yield session