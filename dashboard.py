
import streamlit as st
import sqlite3
import pandas as pd
import altair as alt
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="Smart Expiry Tracker",
    page_icon="📦",
    layout="wide"
)
# Sidebar Navigation

st.markdown("""
<style>

/* Sidebar Background */
[data-testid="stSidebar"] {
    background-color: #172554;
}

/* Sidebar Text */
[data-testid="stSidebar"] * {
    color: white;
}

/* Sidebar Menu Spacing */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 5px;
    transition: 0.3s;
}

/* Menu Hover Effect */
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background-color: #1e40af;
}

/* Sidebar Divider */
[data-testid="stSidebar"] hr {
    border-color: #475569;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.title("📦 Smart Tracker")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "🏠 Dashboard",
        "📦 Inventory",
        "➕ Add Product",
        "🔍 Search Product",
        "⚠️ Expiry Alerts",
        "📉 Low Stock",
        "📊 Analytics",
        "✏️ Update Product",
        "🗑️ Delete Product"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Inventory Management System")

# Database Connection
conn = sqlite3.connect("expiry_tracker.db")
cursor = conn.cursor()

# Add Category Column if it does not exist
cursor.execute("PRAGMA table_info(products)")
columns = [column[1] for column in cursor.fetchall()]

if "category" not in columns:
    cursor.execute("ALTER TABLE products ADD COLUMN category TEXT DEFAULT 'Other'")
    conn.commit()

# Total Products
cursor.execute("SELECT COUNT(*) FROM products")
total_products = cursor.fetchone()[0]

# Expiry Count
cursor.execute("SELECT expiry_date FROM products")
products = cursor.fetchall()

expired_count = 0
expiring_count = 0

for product in products:
    expiry_date = datetime.strptime(product[0], "%d-%m-%Y").date()
    today = datetime.today().date()

    if expiry_date < today:
        expired_count += 1

    elif 0 <= (expiry_date - today).days <= 7:
        expiring_count += 1
        
        
if menu == "🏠 Dashboard":

    # Dashboard Heading
    st.markdown("""
    <div style="background: linear-gradient(90deg, #172554, #2563eb);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;">

    <h1 style="color: white; margin: 0;">
        📦 Smart Expiry Tracker
    </h1>

    <p style="color: #dbeafe; font-size: 17px; margin-top: 8px;">
        Inventory & Expiry Management System
    </p>

    <p style="color: white; margin-bottom: 0;">
        Welcome! Manage your products, stock and expiry dates easily.
    </p>

    </div>
    """, unsafe_allow_html=True)

    # Dashboard Metrics
    # Low Stock Count
    cursor.execute("SELECT COUNT(*) FROM products WHERE quantity <= 5")
    low_stock_count = cursor.fetchone()[0]
    
    # Total Stock Quantity
    cursor.execute("SELECT SUM(quantity) FROM products")
    total_stock = cursor.fetchone()[0] or 0

    # Custom Card Styling
    st.markdown("""
    <style>
    .metric-card {
    background: #ffffff;
    padding: 24px 15px;
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.10);
    border-left: 5px solid #2563eb;
    text-align: center;
    transition: transform 0.3s ease;
    min-height: 125px;
}

.metric-card:hover {
    transform: translateY(-5px);
}
    .metric-card h4 {
        color: #64748b;
        font-size: 16px;
    }

    .metric-card h2 {
        color: #172554;
        font-size: 32px;
    }

    </style>
    """, unsafe_allow_html=True)

    # Four Dashboard Cards
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h4>📦 Total Products</h4>
            <h2>{total_products}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card" style="border-left:5px solid #dc2626;">
            <h4>🔴 Expired Products</h4>
            <h2>{expired_count}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card" style="border-left:5px solid #f59e0b;">
            <h4>🟠 Expiring Soon</h4>
            <h2>{expiring_count}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card" style="border-left:5px solid #16a34a;">
            <h4>🟢 Low Stock</h4>
            <h2>{low_stock_count}</h2>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class="metric-card" style="border-left:5px solid #7c3aed;">
            <h4>📊 Total Stock</h4>
            <h2>{total_stock}</h2>
        </div>
        """, unsafe_allow_html=True)
        
    # Expiry Notification Alert
    st.markdown("---")
    st.subheader("🔔 Expiry Notifications")

    if expired_count > 0:
        st.error(f"🔴 {expired_count} products have already expired!")

    if expiring_count > 0:
        st.warning(f"🟠 {expiring_count} products will expire within 7 days!")

    if expired_count == 0 and expiring_count == 0:
        st.success("🟢 All products are safe. No expiry alerts!")
        
          
    # Recent Products
    st.markdown("---")
    st.subheader("🕒 Recently Added Products")

    cursor.execute("""
        SELECT id, product_name, price, quantity, expiry_date
        FROM products
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_products = cursor.fetchall()

    if recent_products:

        recent_df = pd.DataFrame(
            recent_products,
            columns=["ID", "Product Name", "Price", "Quantity", "Expiry Date"]
        )

        st.dataframe(
            recent_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No products added yet.")
        
    # Expiry Summary Chart
    st.markdown("---")
    st.subheader("📊 Expiry Summary")

    safe_count = total_products - expired_count - expiring_count

    expiry_data = pd.DataFrame({
        "Status": ["Safe", "Expiring Soon", "Expired"],
        "Products": [safe_count, expiring_count, expired_count]
    })

    expiry_chart = alt.Chart(expiry_data).mark_bar(
    cornerRadius=6

).encode(
    x=alt.X(
        "Status:N",
        sort=["Expired", "Expiring Soon", "Safe"],
        axis=alt.Axis(labelAngle=0, title=None)
    ),
    y=alt.Y(
        "Products:Q",
        title="Number of Products"
    ),
    color=alt.Color(
        "Status:N",
        scale=alt.Scale(
            domain=["Expired", "Expiring Soon", "Safe"],
            range=["#dc2626", "#f59e0b", "#16a34a"]
        ),
        legend=None
    ),
    tooltip=["Status", "Products"]
).properties(
    height=350
)

    st.altair_chart(expiry_chart, use_container_width=True)


# Add Product Section
if menu == "➕ Add Product":

    st.subheader("➕ Add New Product")

    with st.form("add_product_form"):

        product_name = st.text_input("Product Name")
        category = st.selectbox(
            "Product Category",
        [
            "Food",
            "Dairy",
            "Personal Care",
            "Household",
            "Medicine & Healthcare",
            "Other"
        ]
    )

        col1, col2 = st.columns(2)

        with col1:
            price = st.number_input("Price (₹)", min_value=0.0)

        with col2:
            quantity = st.number_input("Quantity", min_value=0, step=1)

        expiry_date = st.date_input("Expiry Date")

        submit = st.form_submit_button("➕ Add Product")
     
    if submit:

            if product_name.strip() == "":
                st.error("Please enter product name!")

            elif price <= 0 or quantity <= 0:
                st.error("Price and quantity must be greater than zero!")

            else:
                cursor.execute(
                    "SELECT id FROM products WHERE LOWER(product_name) = LOWER(?)",
                    (product_name.strip(),)
                )

                existing_product = cursor.fetchone()
                

                if existing_product:
                    st.warning("This product already exists!")

                else:
                    formatted_date = expiry_date.strftime("%d-%m-%Y")

                    cursor.execute(
                        "INSERT INTO products (product_name, price, quantity, expiry_date, category) VALUES (?, ?, ?, ?, ?)",
                        (product_name.strip(), price, quantity, formatted_date, category)
                    )

                    conn.commit()

                    st.success("Product added successfully! 🎉")
                    
# Search Product
if menu == "🔍 Search Product":

    st.subheader("🔍 Search Product")

    search_name = st.text_input("Enter Product Name")

    if search_name:
        cursor.execute(
            "SELECT * FROM products WHERE product_name LIKE ?",
            ('%' + search_name + '%',)
        )

        search_results = cursor.fetchall()
        st.info(f"Total matching products: {len(search_results)}")

        if search_results:
            st.write("Search Results:")

            search_table = []

            for product in search_results:
                search_table.append({
                    "ID": product[0],
                    "Product Name": product[1],
                    "Category": product[5],
                    "Price": product[2],
                    "Quantity": product[3],
                    "Expiry Date": product[4]
                })

            st.dataframe(search_table, width="stretch")

        else:
            st.warning("Product not found!")



# All Products Table

cursor.execute("SELECT * FROM products")
all_products = cursor.fetchall()

table_data = []

for product in all_products:

    expiry_date = datetime.strptime(product[4], "%d-%m-%Y").date()
    today = datetime.today().date()

    days_left = (expiry_date - today).days

    if days_left < 0:
        status = "Expired"

    elif days_left <= 7:
        status = "Expiring Soon"

    else:
        status = "Safe"

    table_data.append({
    "ID": product[0],
    "Product Name": product[1],
    "Category": product[5],
    "Price": product[2],
    "Quantity": product[3],
    "Expiry Date": product[4],
    "Days Left": days_left,
    "Status": status
})

# Convert Product Data into DataFrame


df = pd.DataFrame(table_data)

def highlight_status(row):
    if row["Status"] == "Expired":
        return ["background-color: #fecaca; color: #7f1d1d"] * len(row)

    elif row["Status"] == "Expiring Soon":
        return ["background-color: #fef3c7; color: #92400e"] * len(row)

    else:
        return ["background-color: #dcfce7; color: #166534"] * len(row)

if menu == "📦 Inventory":

    st.subheader("📋 All Products")
    
    selected_category = st.selectbox(
        "Filter by Category",
        [
            "All",
            "Food",
            "Dairy",
            "Personal Care",
            "Household",
            "Medicine & Healthcare",
            "Other"
        ]
    )
    if selected_category == "All":
        filtered_df = df
    else:
        filtered_df = df[df["Category"] == selected_category]

    st.dataframe(
        filtered_df.style.apply(highlight_status, axis=1),
        width="stretch",
        hide_index=True
    )

    st.caption("📌 Green = Safe | Orange = Expiring Soon | Red = Expired")

# Inventory Analytics
if menu == "📊 Analytics":

    st.subheader("📊 Inventory Analytics")

    col1, col2 = st.columns(2)

    # Expiry Status Chart
    with col1:
        st.write("### Expiry Status Overview")

        status_data = df["Status"].value_counts().reset_index()

        status_data.columns = ["Status", "Products"]

        status_chart = alt.Chart(status_data).mark_bar().encode(
            x=alt.X(
                       "Status:N",
                        sort=["Expired", "Expiring Soon", "Safe"],
                        axis=alt.Axis(labelAngle=0, title=None)
            ),
            y=alt.Y("Products:Q", title="Number of Products"),
            color=alt.Color(
               "Status:N",
               scale=alt.Scale(
                  domain=["Expired", "Expiring Soon", "Safe"],
                  range=["#dc2626", "#f59e0b", "#16a34a"]
               ),
               legend=None
            ),
            tooltip=["Status", "Products"]
        )
        st.altair_chart(status_chart, use_container_width=True)

    # Stock Quantity Chart
    with col2:
        st.write("### Product Stock Overview")

        stock_data = df[["Product Name", "Quantity"]]

        st.bar_chart(
            stock_data.set_index("Product Name")
        )
    

# Expiry Alerts
if menu == "⚠️ Expiry Alerts":

    st.subheader("⚠️ Expiry Alerts")

    expiry_alerts = df[df["Status"].isin(["Expired", "Expiring Soon"])]

    if not expiry_alerts.empty:
        st.dataframe(
             expiry_alerts.style.apply(highlight_status, axis=1),
             width="stretch",
             hide_index=True
        )
    else:
        st.success("No expiry alerts! All products are safe.")
# Low Stock Alerts
if menu == "📉 Low Stock":

    st.subheader("📉 Low Stock Alerts")

    cursor.execute("""
        SELECT product_name, price, quantity, expiry_date
        FROM products
        WHERE quantity <= 5
    """)

    low_stock_products = cursor.fetchall()

    if low_stock_products:
        low_stock_df = pd.DataFrame(
            low_stock_products,
            columns=["Product Name", "Price", "Quantity", "Expiry Date"]
        )

        st.dataframe(
            low_stock_df,
            width="stretch",
            hide_index=True
        )
    else:
        st.success("All products have sufficient stock!")
# Update Product
if menu == "✏️ Update Product":

    st.subheader("✏️ Update Product")
    

    cursor.execute("SELECT id, product_name FROM products")
    product_list = cursor.fetchall()

    if product_list:

        product_options = {
            f"{product[0]} - {product[1]}": product[0]
            for product in product_list
        }

        selected_product = st.selectbox(
            "Select Product to Update",
            list(product_options.keys())
        )

        selected_id = product_options[selected_product]

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (selected_id,)
        )

        product = cursor.fetchone()

        with st.form("update_product_form"):

            new_name = st.text_input(
                "Product Name",
                value=product[1]
            )
            new_category = st.selectbox(
                "Product Category",
                [
                    "Food",
                    "Dairy",
                    "Personal Care",
                    "Household",
                    "Medicine & Healthcare",
                    "Other"
                ],
                index=[
                    "Food",
                    "Dairy",
                    "Personal Care",
                    "Household",
                    "Medicine & Healthcare",
                    "Other"
                ].index(product[5])
            )

            col1, col2 = st.columns(2)

            with col1:
                new_price = st.number_input(
                    "Price (₹)",
                    min_value=0.0,
                    value=float(product[2])
                )

            with col2:
                new_quantity = st.number_input(
                    "Quantity",
                    min_value=0,
                    value=int(product[3]),
                    step=1
                )

            current_date = datetime.strptime(
                product[4], "%d-%m-%Y"
            ).date()

            new_expiry = st.date_input(
                "Expiry Date",
                value=current_date
            )

            update_button = st.form_submit_button("💾 Update Product")

            if update_button:

                if datetime.strptime(
                    product[4], "%d-%m-%Y"
                ).date() < datetime.today().date():

                    st.error("Expired products cannot be updated!")

                elif new_name.strip() == "":
                    st.error("Product name cannot be empty!")

                elif new_price <= 0 or new_quantity <= 0:
                    st.error("Price and quantity must be greater than zero!")

                elif cursor.execute("""
                    SELECT id FROM products
                    WHERE LOWER(TRIM(product_name)) = LOWER(TRIM(?))
                    AND id != ?
                """, (new_name.strip(), selected_id)).fetchone():

                    st.error("Product with this name already exists!")

                else:
                    formatted_date = new_expiry.strftime("%d-%m-%Y")

                    cursor.execute("""
                        UPDATE products
                        SET product_name = ?,
                        category = ?,
                        price = ?,
                        quantity = ?,
                        expiry_date = ?
                        WHERE id = ?
                    """, (
                        new_name,
                        new_category,
                        new_price,
                        new_quantity,
                        formatted_date,
                        selected_id
                    ))

                    conn.commit()

                    st.success("Product updated successfully! 🎉")

    else:
        st.info("No products available to update.")
# Delete Product
if menu == "🗑️ Delete Product":

    st.subheader("🗑️ Delete Product")

    cursor.execute("SELECT id, product_name FROM products")
    delete_products = cursor.fetchall()

    if delete_products:

        delete_options = {
            f"{product[0]} - {product[1]}": product[0]
            for product in delete_products
        }

        selected_delete = st.selectbox(
            "Select Product to Delete",
            list(delete_options.keys()),
            key="delete_product_select"
        )

        delete_id = delete_options[selected_delete]

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this product."
        )

        if st.button("🗑️ Delete Product"):

            if confirm_delete:
                cursor.execute(
                    "DELETE FROM products WHERE id = ?",
                    (delete_id,)
                )

                conn.commit()

                st.success("Product deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting!")

    else:
        st.info("No products available to delete.")


# Close Database Connection
conn.close()
