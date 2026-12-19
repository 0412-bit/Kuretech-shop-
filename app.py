import streamlit as st
import hashlib, json, os

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

FILE = "kuretech_data.json"

# First time setup: create Admin and 1 test shop
if os.path.exists(FILE):
    with open(FILE) as f:
        db = json.load(f)
else:
    db = {
        "users": {
            "admin_kure": {"password": hash_pw(st.secrets["admin_password"]), "role": "admin", "active": True},
            "shop1": {"password": hash_pw(st.secrets["shop_password"]), "role": "shop", "active": True, "shop_name": "Musa Store"}
        },
        "shops": {
            "shop1": {"stock": {"rice": [20, 1500, 1000]}, "debtors": {}, "sales": 0, "profit": 0}
        }
    }

def save():
    with open(FILE, "w") as f:
        json.dump(db, f)

st.title("🏪 My shop Manager")
st.caption("By Kuretech - Smart Stocks, Sales & Dept Manager")

# SESSION MANAGEMENT
if "user" not in st.session_state:
    st.session_state.user = None

# CUSTOM DESIGN
st.markdown("""
<style>
.stApp {
    background-color: #101010;
    color: white;
}

h1, h2, h3 {
    color: #D4AF37 !important;
}

.login-box {
    background-color: #1c1c1c;
    padding: 30px;
    border-radius: 15px;
    border: 1px solid #D4AF37;
    text-align: center;
}

.stButton > button {
    background-color: #D4AF37;
    color: black;
    border-radius: 10px;
    border: none;
    font-weight: bold;
    width: 100%;
    padding: 10px;
}

.stTextInput input {
    background-color: #252525;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# LOGIN PAGE
if st.session_state.user is None:

    st.markdown("<br><br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown("""
        <div class="login-box">
            <h1>👑 ONLY KURE</h1>
            <p>SMART SHOP MANAGEMENT SYSTEM</p>
            <p>Welcome Back!</p>
        </div>
        """, unsafe_allow_html=True)

        login_tab, create_tab, forgot_tab = st.tabs([
            "Login",
            "Create Account",
            "Forgot Password"
        ])

        # LOGIN
        with login_tab:

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login = st.form_submit_button("LOGIN")

                if login:

                    user = db["users"].get(username)

                    if user and user["password"] == hash_pw(password):

                        if not user.get("active", True):
                            st.error("Your account is not active.")

                        else:
                            st.session_state.user = username
                            st.rerun()

                    else:
                        st.error("Invalid Username or Password")


        # CREATE ACCOUNT
        with create_tab:

            st.subheader("Create Your Shop Account")

            with st.form("create_form"):

                new_shop2 = st.text_input("Shop Name")

                new_user2 = st.text_input("Choose Username")

                new_pass2 = st.text_input(
                    "Choose Password",
                    type="password"
                )

                create = st.form_submit_button("CREATE ACCOUNT")

                if create:

                    if not new_shop2 or not new_user2 or not new_pass2:
                        st.error("Fill Shop Name, Username and Password")

                    elif new_user2 in db["users"]:
                        st.error("Username already exists")

                    elif new_shop2 in db["shops"]:
                        st.error("Shop name already exists")

                    else:

                        db["users"][new_user2] = {
                            "password": hash_pw(new_pass2),
                            "shop": new_shop2,
                            "shop_name": new_shop2,
                            "role": "shop",
                            "active": True
                        }

                        db["shops"][new_shop2] = {
                            "owner": new_user2,
                            "stock": {},
                            "debtors": {},
                            "sales": 0,
                            "profit": 0
                        }

                        save()

                        st.success("Account Created Successfully!")
                        st.info("You can now login.")


        # FORGOT PASSWORD
        with forgot_tab:

            st.subheader("Reset Your Password")

            with st.form("reset_form"):

                forgot_user = st.text_input("Your Username")

                forgot_shop = st.text_input("Your Shop Name")

                forgot_pass = st.text_input(
                    "New Password",
                    type="password"
                )

                reset = st.form_submit_button("RESET PASSWORD")

                if reset:

                    if (
                        forgot_user in db["users"]
                        and db["users"][forgot_user].get("shop") == forgot_shop
                        and forgot_pass
                    ):

                        db["users"][forgot_user]["password"] = hash_pw(forgot_pass)

                        save()

                        st.success("Password Reset Successfully!")

                    else:
                        st.error("Username or Shop Name does not match.")

    st.stop()


# USER SESSION
username = st.session_state.user

if username not in db["users"]:
    st.session_state.user = None
    st.rerun()

role = db["users"][username]["role"]

st.success(f"Welcome, {username}!")

if st.button("LOGOUT"):
    st.session_state.user = None
    st.rerun()
    

# ADMIN PAGE - ONLY YOU
if role == "admin":
    st.header("👑 Admin Dashboard - Only Kure")
    st.write(f"Total shops registered: {len(db['shops'])}")
    
    for shop_user, data in db["shops"].items():
        name = db["users"][shop_user]["shop_name"]
        active = db["users"][shop_user]["active"]
        st.write(f"**{name}** ({shop_user}) - Sales: ₦{data['sales']} - Profit: ₦{data['profit']} - Active: {active}")
    
    st.subheader("Create New Shop")
    new_user = st.text_input("New Shop Username")
    new_pass = st.text_input("New Shop Password")
    new_name = st.text_input("Shop Name")
    if st.button("Create Shop Account"):
        if new_user and new_user not in db["users"]:
            db["users"][new_user] = {"password": hash_pw(new_pass), "role": "shop", "active": True, "shop_name": new_name}
            db["shops"][new_user] = {"stock": {}, "debtors": {}, "sales": 0, "profit": 0}
            save()
            st.success(f"{new_name} created! Username: {new_user}")
            st.rerun()
        else:
            st.error("Username already exists or empty")


    # SHOP PAGE
else:
    # Safely ensure "shops" and the user's shop exist
    if "shops" not in db:
        db["shops"] = {}

    if username not in db["shops"]:
        db["shops"][username] = {
            "stock": {},
            "debtors": {},   # add any other keys your app uses
            "sales": []      # e.g. for your Report section
        }
        save()

    shop = db["shops"][username]

    # Use .get() here to avoid a KeyError on "shop_name" as well
    shop_name = db["users"].get(username, {}).get("shop_name", f"{username}'s Shop")
    st.header(shop_name)

    menu = st.selectbox(
        "Menu",
        ["Sell Item", "See Stock", "Add Item", "Debtors", "Report"]
    )

          # ADD ITEM[span_3](start_span)[span_3](end_span)
    if menu == "Add Item":[span_4](start_span)[span_4](end_span)
        st.subheader("Add New Item")[span_5](start_span)[span_5](end_span)

        name = st.text_input("Item Name").strip().lower()[span_6](start_span)[span_6](end_span)
        qty = st.number_input("Quantity", min_value=1, step=1)[span_7](start_span)[span_7](end_span)
        sell = st.number_input("Selling Price #", min_value=0.0)[span_8](start_span)[span_8](end_span)
        cost = st.number_input("Cost Price #", min_value=0.0)[span_9](start_span)[span_9](end_span)

        if st.button("Add"):[span_10](start_span)[span_10](end_span)
            if not name:[span_11](start_span)[span_11](end_span)
                st.error("Enter an item name.")[span_12](start_span)[span_12](end_span)
            elif sell <= 0 or cost < 0:[span_13](start_span)[span_13](end_span)
                st.error("Enter valid prices.")[span_14](start_span)[span_14](end_span)
            elif name in shop["stock"]:[span_15](start_span)[span_15](end_span)
                st.error("Item already exists. Use another name.")[span_16](start_span)[span_16](end_span)
            else:[span_17](start_span)[span_17](end_span)
                shop["stock"][name] = [qty, sell, cost][span_18](start_span)[span_18](end_span)
                save()[span_19](start_span)[span_19](end_span)
                st.success(f"{name} added successfully!")[span_20](start_span)[span_20](end_span)
                st.rerun()[span_21](start_span)[span_21](end_span)

                if not name:
                    st.error("Enter an item name.")

                elif sell <= 0 or cost < 0:
                    st.error("Enter valid prices.")

                elif name in shop["stock"]:
                    st.error("Item already exists. Use another name.")

                else:
                    shop["stock"][name] = [qty, sell, cost]
                    save()
                    st.success(f"{name} added successfully!")
                    st.rerun()

        # SEE STOCK
        elif menu == "See Stock":
            st.subheader("Available Stock")

            if shop["stock"]:
                for item, info in shop["stock"].items():
                    st.write(
                        f"**{item.title()}** - "
                        f"Quantity: {info[0]} | "
                        f"Selling Price: ₦{info[1]:,.2f} | "
                        f"Cost Price: ₦{info[2]:,.2f}"
                    )

                    if info[0] <= 3:
                        st.warning(f"{item.title()} is finishing!")

            else:
                st.info("No items available. Please add stock.")

        # SELL ITEM
        elif menu == "Sell Item":
            st.subheader("Sell Item")

            if shop["stock"]:
                item = st.selectbox(
                    "Select Item",
                    list(shop["stock"].keys())
                )

                qty = st.number_input(
                    "Quantity",
                    min_value=1,
                    step=1
                )

                paid = st.radio(
                    "Payment",
                    ["Yes", "No - Debt"]
                )

                customer = ""

                if paid == "No - Debt":
                    customer = st.text_input("Customer Name").strip()

                if st.button("Complete Sale"):

                    if qty > shop["stock"][item][0]:
                        st.error("Not enough stock!")

                    elif paid == "No - Debt" and not customer:
                        st.error("Enter customer name.")

                    else:
                        total = shop["stock"][item][1] * qty

                        profit = (
                            shop["stock"][item][1]
                            - shop["stock"][item][2]
                        ) * qty

                        shop["stock"][item][0] -= qty

                        shop["profit"] += profit

                        if paid == "Yes":
                            shop["sales"] += total

                            st.success(
                                f"Sale successful! Total: ₦{total:,.2f}"
                            )

                        else:
                            shop["debtors"][customer] = (
                                shop["debtors"].get(customer, 0) + total
                            )

                            st.warning(
                                f"{customer} owes ₦{shop['debtors'][customer]:,.2f}"
                            )

                        save()
                        st.rerun()

            else:
                st.info("No stock available for sale.")

        # DEBTORS
        elif menu == "Debtors":
            st.subheader("Customer Debts")

            if shop["debtors"]:
                for customer, amount in shop["debtors"].items():
                    st.write(
                        f"**{customer}** owes ₦{amount:,.2f}"
                    )

                total_debt = sum(shop["debtors"].values())

                st.warning(
                    f"Total Outstanding Debt: ₦{total_debt:,.2f}"
                )

            else:
                st.success("Nobody owes you!")

        # REPORT
        elif menu == "Report":
            st.subheader("Business Report")

            total_debt = sum(shop["debtors"].values())

            st.metric(
                "Cash Sales",
                f"₦{shop['sales']:,.2f}"
            )

            st.metric(
                "Total Profit",
                f"₦{shop['profit']:,.2f}"
            )

            st.metric(
                "Total Debt Outside",
                f"₦{total_debt:,.2f}"
            )

            st.metric(
                "Total Stock Items",
                len(shop["stock"])
            )

        st.markdown("---")

        st.caption(
            "© 2026 KureTech | WhatsApp: 09066964729 | Pay: Opay 9066964729"
        )
