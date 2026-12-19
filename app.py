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

if "user" not in st.session_state:
    st.session_state.user = None

# LOGIN
if not st.session_state.user:
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    login_clicked = st.button("Login")
    user = db["users"].get(username)
if user and user.get("role") != "admin":
    created = user.get("created", str(date.today()))
    days_used = (date.today() - date.fromisoformat(created)).days
    if days_left <= 0:
        st.error("Your 2 months FREE trial has ended.")
        st.write("Pay ₦1,500 to continue for 1 more month.")
        st.write("Pay to Opay: 9066964729")
        st.write("Account Name: Kure Ishaku")
        st.write("After payment, upload your receipt below.")
        receipt = st.file_uploader("Upload Payment Receipt", type=["jpg", "png", "jpeg"])
        if st.button("I Have Paid"):
            st.success("Receipt received! Admin will activate you soon.")
        st.link_button("Chat Admin on WhatsApp", "https://wa.me/2349066964729")
        st.stop()
    else:
        st.info(f"You have {days_left} days left of your free trial")

    if user and user["password"] == hash_pw(password):
            if not user["active"]:
                st.error("Your account is paused. Contact Admin on WhatsApp: 09066964729")
            else:
                st.session_state.user = username
                st.rerun()
        else:
            st.error("Invalid Username or Password")

        st.markdown("---")

        with st.expander("Create New Account"):
            st.write("60 Days FREE - No Approval Needed. Start Now!")
            st.write("60 Days FREE - No Approval Needed. Start Now!")
            new_shop2 = st.text_input("Your Shop Name")
            new_user2 = st.text_input("Choose Username")
            new_pass2 = st.text_input("Choose Password", type="password")
            if st.button("Create My FREE Account"):
                if new_user2 in db["users"]:
                    st.error("Username already exists, choose another")
                elif new_shop2 and new_user2 and new_pass2:
                    db["users"][new_user2] = {"password": hash_pw(new_pass2), "shop": new_shop2, "role": "shop", "active": True, "trial_start": str(datetime.date.today())}
                    db["shops"][new_shop2] = {"owner": new_user2, "items": {}}
                    save()
                    st.success("Account Created! Now login above.")
                else:
                    st.error("Fill Shop Name, Username and Password")
        with st.expander("Forgot Password?"):
            st.write("Follow these steps to change your password:")
            st.write("Step 1: Enter your Username")
            st.write("Step 2: Enter your Shop Name")
            st.write("Step 3: Enter your New Password")
            st.write("Step 4: Tap Reset My Password, then login above")
            forgot_user = st.text_input("Your Username for Reset")
            forgot_shop = st.text_input("Your Shop Name for Reset")
            forgot_pass = st.text_input("New Password", type="password")
            if st.button("Reset My Password"):
                if forgot_user in db["users"] and db["users"][forgot_user]["shop"] == forgot_shop:
                    db["users"][forgot_user]["password"] = hash_pw(forgot_pass)
                    save()
                    st.success("Password Reset! Now login above.")
                else:
                    st.error("Username or Shop Name does not match.")
            st.stop()
username = st.session_state.user
if username not in db["users"]:
    st.session_state.user = None
    st.stop()
role = db["users"][username]["role"]
st.success(f"Welcome, {username}")
if st.button("Logout"):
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
    shop = db["shops"][username]
    st.header(db["users"][username]["shop_name"])
    
    menu = st.selectbox("Menu", ["Sell Item", "See Stock", "Add Item", "Debtors", "Report"])
    
    if menu == "Add Item":
        name = st.text_input("Item Name").lower()
        qty = st.number_input("Quantity", min_value=1)
        sell = st.number_input("Selling Price ₦")
        cost = st.number_input("Cost Price ₦")
        if st.button("Add"):
            shop["stock"][name] = [qty, sell, cost]
            save(); st.success("Added!")
            
    elif menu == "See Stock":
        for item, info in shop["stock"].items():
            st.write(f"**{item}**: {info[0]} left - ₦{info[1]}")
            if info[0] <= 3:
                st.error(f"{item} is finishing!")
                
    elif menu == "Sell Item" and shop["stock"]:
        item = st.selectbox("Item", list(shop["stock"].keys()))
        qty = st.number_input("Quantity", min_value=1, value=1)
        paid = st.radio("Paid?", ["Yes", "No - Debt"])
        customer = st.text_input("Customer Name") if paid == "No - Debt" else ""
        if st.button("Complete Sale"):
            if shop["stock"][item][0] >= qty:
                total = shop["stock"][item][1] * qty
                profit = total - (shop["stock"][item][2] * qty)
                shop["stock"][item][0] -= qty
                shop["profit"] += profit
                if paid == "Yes":
                    shop["sales"] += total
                    st.success(f"Sold ₦{total}")
                else:
                    shop["debtors"][customer] = shop["debtors"].get(customer, 0) + total
                    st.warning(f"{customer} owes ₦{shop['debtors'][customer]}")
                save()
            else:
                st.error("Not enough stock")
                
    elif menu == "Debtors":
        st.write(shop["debtors"] if shop["debtors"] else "Nobody owes you")
        
    elif menu == "Report":
        st.metric("Cash Sales", f"₦{shop['sales']}")
        st.metric("Profit", f"₦{shop['profit']}")
        st.metric("Total Debt Outside", f"₦{sum(shop['debtors'].values())}")
st.markdown("---")
st.caption("© 2026 KureTech | WhatsApp: 09066964729 | Pay: Opay 9066964729")
