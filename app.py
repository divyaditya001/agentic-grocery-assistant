import os
import uuid
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv(override=True)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
DEFAULT_USER_ID = "default_user"

st.set_page_config(
    page_title="AI Grocery Shopping Assistant",
    page_icon="🛒",
    layout="wide",
)


# ---------------------------------------------------------------------------
# API Helper Functions
# ---------------------------------------------------------------------------
def fetch_products() -> list[dict]:
    try:
        res = requests.get(f"{API_BASE_URL}/products", timeout=10)
        res.raise_for_status()
        return res.json().get("products", [])
    except Exception as e:
        st.error(f"Failed to fetch products: {e}")
        return []


def fetch_orders() -> list[dict]:
    try:
        res = requests.get(f"{API_BASE_URL}/orders", timeout=10)
        res.raise_for_status()
        return res.json().get("orders", [])
    except Exception as e:
        st.error(f"Failed to fetch orders: {e}")
        return []


def fetch_user_sessions(user_id: str) -> list[dict]:
    try:
        res = requests.get(f"{API_BASE_URL}/sessions/{user_id}", timeout=10)
        res.raise_for_status()
        return res.json().get("sessions", [])
    except Exception:
        return []


def fetch_session_messages(session_id: str) -> list[dict]:
    try:
        res = requests.get(f"{API_BASE_URL}/sessions/{session_id}/messages", timeout=10)
        res.raise_for_status()
        return res.json().get("messages", [])
    except Exception:
        return []


def send_chat_message(session_id: str, message: str, user_id: str = DEFAULT_USER_ID) -> str:
    payload = {
        "session_id": session_id,
        "user_id": user_id,
        "message": message,
    }
    res = requests.post(f"{API_BASE_URL}/chat", json=payload, timeout=60)
    res.raise_for_status()
    return res.json()["reply"]


# ---------------------------------------------------------------------------
# Session Initialization (URL Query Param + Server Hydration)
# ---------------------------------------------------------------------------
if "session_id" not in st.session_state:
    url_session_id = st.query_params.get("session_id")
    if url_session_id:
        st.session_state.session_id = url_session_id
    else:
        new_id = str(uuid.uuid4())
        st.session_state.session_id = new_id
        st.query_params["session_id"] = new_id

if "messages" not in st.session_state or st.session_state.get("loaded_session") != st.session_state.session_id:
    st.session_state.messages = fetch_session_messages(st.session_state.session_id)
    st.session_state.loaded_session = st.session_state.session_id


# ---------------------------------------------------------------------------
# Sidebar: Session Management & Quick Prompts
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🛒 Shopping Agent")
    st.caption(f"Session ID: `{st.session_state.session_id[:8]}...`")

    if st.button("➕ New Chat Session", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.session_id = new_id
        st.session_state.messages = []
        st.session_state.loaded_session = new_id
        st.query_params["session_id"] = new_id
        st.rerun()

    st.divider()
    st.subheader("Saved Conversations")
    past_sessions = fetch_user_sessions(DEFAULT_USER_ID)
    if not past_sessions:
        st.caption("No saved sessions yet.")
    else:
        for s in past_sessions:
            label = s.get("title") or s["id"][:8]
            is_current = s["id"] == st.session_state.session_id
            btn_type = "primary" if is_current else "secondary"
            if st.button(
                f"{'🟢 ' if is_current else '💬 '}{label}",
                key=f"sess_{s['id']}",
                type=btn_type,
                use_container_width=True,
            ):
                st.session_state.session_id = s["id"]
                st.session_state.messages = fetch_session_messages(s["id"])
                st.session_state.loaded_session = s["id"]
                st.query_params["session_id"] = s["id"]
                st.rerun()

    st.divider()
    st.subheader("Quick Prompts")
    quick_prompts = [
        "Show organic dairy products under $6",
        "What items have a rating of 4.8 or higher?",
        "Order 2 cartons of Organic Whole Milk",
        "Show my recent orders",
    ]
    for qp in quick_prompts:
        if st.button(qp, key=f"qp_{qp}", use_container_width=True):
            st.session_state.pending_prompt = qp
            st.rerun()


# ---------------------------------------------------------------------------
# Main Layout Tabs
# ---------------------------------------------------------------------------
st.header("AI Grocery Shopping & Inventory Assistant")

tab_chat, tab_catalog, tab_orders = st.tabs(
    ["💬 AI Assistant", "📦 Live Catalog & Stock", "🧾 Order History"]
)

# --- TAB 1: CONVERSATIONAL ASSISTANT ---
with tab_chat:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Handle either typed chat input or a clicked sidebar quick prompt
    user_input = st.chat_input("Ask about products, prices, ratings, or place an order...")
    if "pending_prompt" in st.session_state:
        user_input = st.session_state.pop("pending_prompt")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Checking catalog & processing..."):
                try:
                    reply = send_chat_message(
                        session_id=st.session_state.session_id,
                        message=user_input,
                        user_id=DEFAULT_USER_ID,
                    )
                    st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as e:
                    st.error(f"Agent error: {e}")

# --- TAB 2: LIVE CATALOG & ANALYTICS ---
with tab_catalog:
    products = fetch_products()
    if products:
        df_products = pd.DataFrame(products)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Products", len(df_products))
        c2.metric("Total Stock Units", int(df_products["stock"].sum()))
        c3.metric("Avg Rating", f"{df_products['rating'].mean():.2f} ⭐")
        c4.metric("Organic Items", int(df_products["is_organic"].sum()))

        st.divider()

        col_filter1, col_filter2 = st.columns([2, 1])
        with col_filter1:
            categories = ["All"] + sorted(df_products["category"].unique().tolist())
            selected_cat = st.selectbox("Filter by Category", categories)
        with col_filter2:
            organic_filter = st.checkbox("Organic Only", value=False)

        filtered_df = df_products.copy()
        if selected_cat != "All":
            filtered_df = filtered_df[filtered_df["category"] == selected_cat]
        if organic_filter:
            filtered_df = filtered_df[filtered_df["is_organic"] == True]  # noqa: E712

        st.dataframe(
            filtered_df[["id", "name", "category", "price", "rating", "is_organic", "stock"]],
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Stock Levels by Product")
        st.bar_chart(filtered_df.set_index("name")["stock"])
    else:
        st.info("No products available in the database.")

# --- TAB 3: ORDER HISTORY ---
with tab_orders:
    orders = fetch_orders()
    if orders:
        df_orders = pd.DataFrame(orders)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Orders", len(df_orders))
        m2.metric("Total Units Sold", int(df_orders["quantity"].sum()))
        m3.metric("Total Revenue", f"${df_orders['total_price'].sum():.2f}")

        st.divider()
        st.dataframe(
            df_orders[["id", "product_id", "product_name", "quantity", "total_price", "status", "created_at"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No orders placed yet. Ask the assistant in Tab 1 to place an order!")