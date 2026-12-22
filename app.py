import sqlite3
from pathlib import Path
import streamlit as st

DB_PATH = Path(__file__).with_name("mrh_store.db")

st.set_page_config(
    page_title="MRH Gaming Zone",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRODUCTS = [
    (1, "Pulse Wireless Controller", "Controllers", 2499, "🎮", "Low-latency wireless controller for everyday gaming."),
    (2, "Nova Gaming Headset", "Headsets", 3199, "🎧", "Comfortable over-ear headset with a clear microphone."),
    (3, "MechPro Keyboard", "Keyboards", 4299, "⌨️", "Mechanical-style keyboard with responsive keys."),
    (4, "Swift RGB Gaming Mouse", "Mice", 1799, "🖱️", "Adjustable sensitivity and a comfortable grip."),
    (5, "Arena XL Mousepad", "Accessories", 899, "🟪", "Large smooth surface for your gaming setup."),
    (6, "Core Controller Stand", "Accessories", 699, "🧩", "A neat stand to organise your controller."),
    (7, "Vertex Gaming Chair", "Gaming Chairs", 8999, "🪑", "Supportive chair designed for gaming sessions."),
    (8, "ViewMax 24-inch Monitor", "Monitors", 11999, "🖥️", "Full HD monitor for a crisp gaming display."),
    (9, "Console Carry Case", "Accessories", 1499, "🎒", "Protective storage case for console accessories."),
    (10, "Arc Wired Earbuds", "Headsets", 999, "🎵", "Lightweight earbuds for casual gaming."),
]

def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        items TEXT NOT NULL,
        total REAL NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    return con

def money(value):
    return f"₹{value:,.2f}"

if "cart" not in st.session_state:
    st.session_state.cart = {}
if "customer" not in st.session_state:
    st.session_state.customer = ""

# Styling through Streamlit's built-in theme configuration is kept minimal;
# the app itself is written entirely in Python.
st.markdown("""
<style>
    .stApp { background: #0b1020; color: #f4f6ff; }
    [data-testid="stSidebar"] { background: #111a30; }
    .hero {
        padding: 2rem 2.2rem; border-radius: 20px;
        background: linear-gradient(115deg, #14213d, #263b70 60%, #4b2c83);
        border: 1px solid #43588e; margin-bottom: 1.2rem;
    }
    .hero h1 { color: white; font-size: 2.6rem; margin-bottom: .2rem; }
    .hero p { color: #dbe5ff; font-size: 1.05rem; }
    .product-card {
        background: #141e35; border: 1px solid #293b61;
        border-radius: 16px; padding: 1rem; min-height: 245px;
    }
    .product-icon { font-size: 2.7rem; }
    .price { color: #8bb5ff; font-size: 1.25rem; font-weight: 700; }
    .muted { color: #aebbd5; }
    div.stButton > button {
        border-radius: 10px; border: 1px solid #5478c8;
        background: #3159a8; color: white; font-weight: 600;
    }
    div.stButton > button:hover { background: #426fc6; color: white; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🎮 MRH")
    st.caption("GAMING ZONE")
    page = st.radio("Navigate", ["Home", "Shop", "Shopping Cart", "Place Order", "Order History"])
    st.divider()
    st.markdown("### Your details")
    st.session_state.customer = st.text_input(
        "Customer name", value=st.session_state.customer, placeholder="Enter your name"
    )
    cart_count = sum(st.session_state.cart.values())
    st.info(f"🛒 Items in cart: {cart_count}")
    st.caption("A student demonstration store. No real payments are collected.")

if page == "Home":
    st.markdown("""
    <div class="hero">
      <h1>MRH GAMING ZONE 🎮</h1>
      <p><b>LEVEL UP YOUR GAMING EXPERIENCE.</b><br>
      Gear up with controllers, headsets, keyboards and more.</p>
    </div>
    """, unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Products", len(PRODUCTS))
    b.metric("Categories", len(set(p[2] for p in PRODUCTS)))
    c.metric("Cart items", cart_count)
    st.subheader("🔥 Featured gear")
    cols = st.columns(3)
    for col, product in zip(cols, PRODUCTS[:3]):
        pid, name, category, price, icon, desc = product
        with col:
            st.markdown(
                f'<div class="product-card"><div class="product-icon">{icon}</div>'
                f'<h3>{name}</h3><div class="muted">{category}</div>'
                f'<p>{desc}</p><div class="price">{money(price)}</div></div>',
                unsafe_allow_html=True,
            )
            if st.button("Add to cart", key=f"home_add_{pid}", use_container_width=True):
                st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + 1
                st.success(f"{name} added to cart.")

elif page == "Shop":
    st.markdown("## 🛍️ Shop gaming gear")
    categories = ["All"] + sorted(set(p[2] for p in PRODUCTS))
    c1, c2 = st.columns([2, 1])
    with c1:
        search = st.text_input("Search products", placeholder="Try headset, mouse, controller...")
    with c2:
        category_filter = st.selectbox("Category", categories)
    filtered = [
        p for p in PRODUCTS
        if (category_filter == "All" or p[2] == category_filter)
        and (search.lower() in p[1].lower() or search.lower() in p[5].lower())
    ]
    if not filtered:
        st.warning("No products match your search.")
    for start in range(0, len(filtered), 3):
        row = st.columns(3)
        for col, product in zip(row, filtered[start:start+3]):
            pid, name, category, price, icon, desc = product
            with col:
                st.markdown(
                    f'<div class="product-card"><div class="product-icon">{icon}</div>'
                    f'<h3>{name}</h3><div class="muted">{category}</div>'
                    f'<p>{desc}</p><div class="price">{money(price)}</div></div>',
                    unsafe_allow_html=True,
                )
                qty = st.number_input("Quantity", min_value=1, max_value=10, value=1, key=f"qty_{pid}")
                if st.button("＋ Add to cart", key=f"add_{pid}", use_container_width=True):
                    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + int(qty)
                    st.success(f"Added {qty} × {name}.")

elif page == "Shopping Cart":
    st.markdown("## 🛒 Your shopping cart")
    if not st.session_state.cart:
        st.info("Your cart is empty. Visit Shop to add some gaming gear.")
    else:
        total = 0
        for pid, qty in list(st.session_state.cart.items()):
            product = next(p for p in PRODUCTS if p[0] == pid)
            _, name, category, price, icon, _ = product
            line_total = price * qty
            total += line_total
            left, middle, right = st.columns([3, 1, 1])
            left.write(f"{icon} **{name}**  \n{category} · {money(price)} each")
            middle.write(f"Quantity: **{qty}**")
            right.write(f"**{money(line_total)}**")
            if st.button("Remove", key=f"remove_{pid}"):
                del st.session_state.cart[pid]
                st.rerun()
        st.divider()
        st.markdown(f"### Total: {money(total)}")
        if st.button("Clear cart"):
            st.session_state.cart = {}
            st.rerun()

elif page == "Place Order":
    st.markdown("## 📦 Place your order")
    if not st.session_state.cart:
        st.info("Your cart is empty. Add products before checkout.")
    else:
        customer = st.text_input("Full name", value=st.session_state.customer)
        email = st.text_input("Email (optional)")
        address = st.text_area("Delivery address")
        total = sum(next(p[3] for p in PRODUCTS if p[0] == pid) * qty
                    for pid, qty in st.session_state.cart.items())
        st.markdown(f"### Order total: {money(total)}")
        st.caption("Demo checkout only — no payment details are requested or processed.")
        if st.button("Confirm demo order", type="primary"):
            if not customer.strip() or not address.strip():
                st.error("Please enter your name and delivery address.")
            else:
                summary = "; ".join(
                    f"{next(p[1] for p in PRODUCTS if p[0] == pid)} x{qty}"
                    for pid, qty in st.session_state.cart.items()
                )
                con = connect()
                con.execute("INSERT INTO orders(customer, items, total) VALUES (?, ?, ?)",
                            (customer.strip(), summary, total))
                con.commit()
                con.close()
                st.session_state.cart = {}
                st.session_state.customer = customer.strip()
                st.success("Your demo order has been placed successfully!")
                st.balloons()

elif page == "Order History":
    st.markdown("## 🧾 Order history")
    con = connect()
    rows = con.execute(
        "SELECT id, customer, items, total, created_at FROM orders ORDER BY id DESC"
    ).fetchall()
    con.close()
    if not rows:
        st.info("No orders have been placed yet.")
    else:
        for order_id, customer, items, total, created_at in rows:
            with st.expander(f"Order #{order_id} · {customer} · {money(total)}"):
                st.write(f"**Items:** {items}")
                st.write(f"**Date:** {created_at}")

st.divider()
st.caption("MRH Gaming Zone · Class 12 Python project · Demo store only")
