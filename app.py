import mysql.connector
import streamlit as st
import pandas as pd 
from auth import login_ui
import streamlit as st



if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


if not st.session_state["logged_in"]:
    login_ui()
    st.stop()

st.markdown("""
    <style>
        html, body, [data-testid="stAppViewContainer"], .stApp {
            background-color: #e6f2ff !important;
        }

        h1, h2, h3 {
            color: #003366;
            font-weight: bold;
        }

        .stButton > button {
            background-color: #004080;
            color: white;
            font-weight: 600;
            padding: 10px 24px;
            border-radius: 6px;
            border: none;
        }

        .stButton > button:hover {
            background-color: #003366;
        }

        [data-testid="metric-container"] {
            background-color: #ffffff;
            border: 1px solid #b3d1ff;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
            margin-bottom: 10px;
        }

        input, textarea {
            border-radius: 5px !important;
        }
    </style>
""", unsafe_allow_html=True)


def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="caching_sha2_password",  
        database="inventory_db"
    )


def fetch_products():
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products;")
    products = cursor.fetchall()
    conn.close()
    return products


st.set_page_config(page_title="Inventory & Billing System", layout="wide")
st.markdown("""
    <div style="background-color: #004080; padding: 20px; border-radius: 10px; text-align: center;">
        <h1 style="color: white; margin: 0;">🛒 KhanSons - Inventory & Billing System</h1>
    </div>
    <br>
""", unsafe_allow_html=True)
st.title("🔐 Inventory & Billing System")

conn = create_connection()
cursor = conn.cursor()
from datetime import datetime
import pandas as pd


cursor.execute("SELECT COUNT(*) FROM products")
total_products = cursor.fetchone()[0]


cursor.execute("SELECT SUM(quantity) FROM products")
total_quantity = cursor.fetchone()[0] or 0


cursor.execute("""
    SELECT SUM(total_price) FROM transactions
    WHERE transaction_type = 'sale'
""")
total_sales = cursor.fetchone()[0] or 0


cursor.execute("""
    SELECT p.name, SUM(t.quantity) as total_qty FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    WHERE t.transaction_type = 'sale'
    GROUP BY p.name
    ORDER BY total_qty DESC
    LIMIT 1
""")
most_sold = cursor.fetchone()
top_product = most_sold[0] if most_sold else "N/A"
top_quantity = most_sold[1] if most_sold else 0


st.markdown("""
    <style>
        .metric-container {
            background-color: #f5f5f5;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            font-family: 'Arial', sans-serif;
            box-shadow: 0px 2px 10px rgba(0,0,0,0.1);
        }
        .metric-header {
            font-size: 20px;
            color: #555;
        }
        .metric-value {
            font-size: 30px;
            font-weight: bold;
            color: #111;
        }
    </style>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-header">📦 Total Products</div>
            <div class="metric-value">{total_products}</div>
        </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-header">📊 Items in Stock</div>
            <div class="metric-value">{int(total_quantity)}</div>
        </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-header">💰 Total Sales (Rs)</div>
            <div class="metric-value">{float(total_sales):,.2f}</div>
        </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-header">🏆 Top Product</div>
            <div class="metric-value">{top_product} ({top_quantity})</div>
        </div>
    """, unsafe_allow_html=True)


st.markdown("### 📦 <u>Current Inventory</u>", unsafe_allow_html=True)

product_data = fetch_products()

if product_data:
    df = pd.DataFrame(product_data)
    
    st.markdown("""
        <style>
            .custom-table {
                width: 100%;
                border-collapse: collapse;
            }
            .custom-table th, .custom-table td {
                border: 1px solid #ddd;
                padding: 10px;
            }
            .custom-table th {
                background-color: #004080;
                color: white;
            }
            .custom-table tr:nth-child(even) {
                background-color: #f2f2f2;
            }
            .custom-table tr:hover {
                background-color: #d0e4f5;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(df.to_html(classes='custom-table', index=False), unsafe_allow_html=True)

else:
    st.info("⚠️ No products found in inventory.")

    st.markdown("### ➕ <u>Add New Product</u>", unsafe_allow_html=True)
with st.form("add_product_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("🛒 Product Name")
        category = st.text_input("📂 Category")
    with col2:
        quantity = st.number_input("📦 Quantity", min_value=0, step=1)
        price = st.number_input("💵 Price per Unit (Rs)", min_value=0.0, step=0.1)

    submitted = st.form_submit_button("✅ Add Product")

    if submitted:
        if name and category and quantity > 0 and price > 0:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO products (name, category, quantity, price)
                VALUES (%s, %s, %s, %s)
            """, (name, category, quantity, price))
            conn.commit()
            st.success(f"✅ Product '{name}' added successfully!")
        else:
            st.warning("⚠️ Please fill in all fields correctly.")

st.markdown("### 💸 <u>Sell or Purchase Products</u>", unsafe_allow_html=True)

conn = create_connection()
cursor = conn.cursor()
cursor.execute("SELECT product_id, name, quantity, price FROM products")
products = cursor.fetchall()

if products:
    product_dict = {f"{name} (Stock: {qty})": (pid, qty, price) for pid, name, qty, price in products}
    
    with st.form("transaction_form", clear_on_submit=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            selected_product = st.selectbox("🧾 Select Product", list(product_dict.keys()))
        with col2:
            action = st.radio("⚙️ Action", ["Sell", "Purchase"])

        qty_change = st.number_input("🔢 Quantity", min_value=1, step=1)

        submitted = st.form_submit_button("📦 Process Transaction")

        if submitted:
            product_id, current_qty, price = product_dict[selected_product]
            new_qty = current_qty - qty_change if action == "Sell" else current_qty + qty_change
            total_price = price * qty_change
            transaction_type = 'sale' if action == "Sell" else 'purchase'

            if action == "Sell" and qty_change > current_qty:
                st.error("❌ Not enough stock to sell.")
            else:
                cursor.execute("UPDATE products SET quantity = %s WHERE product_id = %s", (new_qty, product_id))

                cursor.execute("""
                    INSERT INTO transactions (product_id, quantity, total_price, transaction_type)
                    VALUES (%s, %s, %s, %s)
                """, (product_id, qty_change, total_price, transaction_type))

                conn.commit()
                st.success(f"✅ {action} successful! {qty_change} units processed.")
else:
    st.info("ℹ️ No products available to process.")

st.markdown("### 📜 <u>Transaction History</u>", unsafe_allow_html=True)

conn = create_connection()
cursor = conn.cursor()

cursor.execute("""
    SELECT 
        t.transaction_id,
        p.name AS product_name,
        t.transaction_type,
        t.quantity,
        t.total_price,
        t.transaction_date
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    ORDER BY t.transaction_date DESC
""")

transactions = cursor.fetchall()

if transactions:
    df = pd.DataFrame(transactions, columns=["ID", "Product", "Type", "Qty", "Total Price", "Date"])
    
    # Beautify transaction type
    df["Type"] = df["Type"].apply(lambda x: "🛒 Sale" if x == "sale" else "📥 Purchase")
    df["Total Price"] = df["Total Price"].apply(lambda x: f"Rs {x:.2f}")
    df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d %H:%M")

    st.dataframe(df, use_container_width=True)
else:
    st.info("ℹ️ No transactions recorded yet.")