import html
import json
import os
import random
import string

import streamlit as st

# ---------- Banking logic ----------

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
MAX_DEPOSIT = 10000


def load():
    if not os.path.exists(DATABASE):
        return []
    with open(DATABASE, "r") as fs:
        content = fs.read().strip()
    # A damaged file raises an error instead of being silently overwritten.
    return json.loads(content) if content else []


def save(data):
    with open(DATABASE, "w") as fs:
        json.dump(data, fs, indent=4)


def _find(data, account_no, pin):
    for user in data:
        if user["accountNo"] == account_no and user["pin"] == pin:
            return user
    raise ValueError("No such user exists")


def _check_age(age):
    if age < 18:
        raise ValueError("Age must be at least 18")


def _check_pin(pin):
    if len(pin) != 4 or not pin.isdigit():
        raise ValueError("PIN must contain exactly 4 digits")


def _generate_account(data):
    while True:
        chars = (random.choices(string.digits, k=3)
                 + random.choices(string.ascii_letters, k=2)
                 + random.choices("!@#$%^&*()_", k=1))
        random.shuffle(chars)
        account = "".join(chars)
        if not any(u["accountNo"] == account for u in data):
            return account


def get_user(account_no, pin):
    return _find(load(), account_no, pin)


def create_account(name, age, phone, email, pin):
    if not name.strip():
        raise ValueError("Please enter your name")
    _check_age(age)
    _check_pin(pin)
    data = load()
    user = {"name": name, "age": age, "Phone": phone, "email": email,
            "pin": pin, "accountNo": _generate_account(data), "balance": 0}
    data.append(user)
    save(data)
    return user


def deposit(account_no, pin, amount):
    data = load()
    user = _find(data, account_no, pin)
    if amount <= 0 or amount > MAX_DEPOSIT:
        raise ValueError(f"Deposit must be between 1 and {MAX_DEPOSIT:,}")
    user["balance"] += amount
    save(data)


def withdraw(account_no, pin, amount):
    data = load()
    user = _find(data, account_no, pin)
    if amount <= 0:
        raise ValueError("Invalid withdrawal amount")
    if user["balance"] < amount:
        raise ValueError("Insufficient funds")
    user["balance"] -= amount
    save(data)


def update_details(account_no, pin, name, age, phone, email, new_pin):
    """Empty new_pin keeps the current PIN."""
    data = load()
    user = _find(data, account_no, pin)
    if not name.strip():
        raise ValueError("Please enter your name")
    _check_age(age)
    if new_pin:
        _check_pin(new_pin)
    user.update(name=name, age=age, Phone=phone, email=email, pin=new_pin or pin)
    save(data)


def delete_user(account_no, pin):
    data = load()
    data.remove(_find(data, account_no, pin))
    save(data)


# ---------- User interface ----------
st.set_page_config(page_title="NovaBank", page_icon="🏦", layout="centered")
state = st.session_state


def flash(message):
    state.flash = message
    st.rerun()


def go(page):
    state.page = page


def logout():
    state.pop("auth", None)
    state.next_page = "🏠 Home"


def home():
    st.title("🏦 Welcome to NovaBank")
    st.write("A demo bank where you can open an account and manage your money.")

    st.subheader("What you can do here")
    services = [
        ("📝 Open an account", "For anyone aged 18 or above."),
        ("💰 Deposit money", f"Add up to ₹{MAX_DEPOSIT:,} at a time."),
        ("💸 Withdraw money", "Take out any amount up to your balance."),
        ("👤 Manage profile", "View or update your details, or close your account."),
    ]
    columns = st.columns(2)
    for i, (title, text) in enumerate(services):
        with columns[i % 2].container(border=True):
            st.markdown(f"**{title}**")
            st.write(text)

    st.subheader("How to start")
    st.markdown("""
1. **Open an account** and choose a 4-digit PIN.
2. **Save the account number** shown to you.
3. **Log in** to deposit, withdraw and manage your account.
""")
    left, right = st.columns(2)
    left.button("Open an account", type="primary", use_container_width=True,
                on_click=go, args=("📝 Open account",))
    right.button("I already have an account", use_container_width=True,
                 on_click=go, args=("🔐 Log in",))


def open_account():
    st.title("📝 Open an account")
    if "new_account" in state:
        st.write("**Your account number** (copy and save it):")
        st.code(state.new_account, language=None)
        st.button("Continue to log in", type="primary", on_click=go, args=("🔐 Log in",))
        st.divider()

    with st.form("signup"):
        name = st.text_input("Full name", placeholder="e.g. Asha Verma")
        age = st.number_input("Age (18 or above)", min_value=0, max_value=120, value=18)
        phone = st.text_input("Contact number")
        email = st.text_input("Email address")
        pin = st.text_input("Create a 4-digit PIN", type="password", max_chars=4)
        if st.form_submit_button("Create my account", type="primary"):
            try:
                user = create_account(name, int(age), phone, email, pin)
            except ValueError as error:
                st.error(str(error))
            else:
                state.new_account = user["accountNo"]
                flash("Your account has been created")


def login():
    st.title("🔐 Log in")
    st.write("Enter the account number you received when you opened your account.")
    with st.form("login"):
        account_no = st.text_input("Account number").strip()
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        if st.form_submit_button("Log in", type="primary"):
            try:
                get_user(account_no, pin)
            except ValueError:
                st.error("Wrong account number or PIN")
            else:
                state.auth = (account_no, pin)
                state.pop("new_account", None)
                state.next_page = "📊 Dashboard"
                st.rerun()


def money_page(title, action, button, success, help_text, user):
    account_no, pin = state.auth
    st.title(title)
    st.metric("Available balance", f"₹{user['balance']:,}")
    with st.form(button, clear_on_submit=True):
        amount = st.number_input(help_text, min_value=0, step=100)
        if st.form_submit_button(button, type="primary"):
            try:
                action(account_no, pin, int(amount))
            except ValueError as error:
                st.error(str(error))
            else:
                flash(success)


def dashboard(user):
    st.title(f"📊 Hello, {user['name']}")
    with st.container(border=True):
        st.metric("Available balance", f"₹{user['balance']:,}")
        st.caption("Account number")
        st.code(user["accountNo"], language=None)
    left, right = st.columns(2)
    left.button("💰 Deposit money", use_container_width=True,
                on_click=go, args=("💰 Deposit",))
    right.button("💸 Withdraw money", use_container_width=True,
                 on_click=go, args=("💸 Withdraw",))


def profile(user):
    account_no, pin = state.auth
    st.title("👤 My profile")
    view, edit, close = st.tabs(["My details", "Edit details", "Close account"])

    with view:
        for label, key in (("Name", "name"), ("Age", "age"), ("Contact number", "Phone"),
                           ("Email", "email"), ("Account number", "accountNo")):
            st.caption(label)
            st.text(str(user[key]) or "-")

    with edit, st.form("update"):
        name = st.text_input("Full name", value=user["name"])
        age = st.number_input("Age", min_value=0, max_value=120, value=user["age"])
        phone = st.text_input("Contact number", value=user["Phone"])
        email = st.text_input("Email address", value=user["email"])
        new_pin = st.text_input("New PIN (leave empty to keep current)",
                                type="password", max_chars=4)
        if st.form_submit_button("Save changes", type="primary"):
            try:
                update_details(account_no, pin, name, int(age), phone, email, new_pin)
            except ValueError as error:
                st.error(str(error))
            else:
                state.auth = (account_no, new_pin or pin)
                flash("Details updated")

    with close, st.form("delete"):
        st.warning("This permanently deletes your account and its balance.")
        sure = st.checkbox("Yes, I want to delete my account")
        if st.form_submit_button("Delete account"):
            if sure:
                delete_user(account_no, pin)
                logout()
                flash("Your account has been deleted")
            else:
                st.error("Tick the box to confirm")


if "next_page" in state:
    state.page = state.pop("next_page")

user = None
if "auth" in state:
    try:
        user = get_user(*state.auth)
    except ValueError:
        logout()

if user:
    pages = ["📊 Dashboard", "💰 Deposit", "💸 Withdraw", "👤 My profile"]
else:
    pages = ["🏠 Home", "📝 Open account", "🔐 Log in"]
if state.get("page") not in pages:
    state.page = pages[0]

st.sidebar.title("🏦 NovaBank")
page = st.sidebar.radio("Menu", pages, key="page")
if user:
    st.sidebar.button("Log out", on_click=logout, use_container_width=True)
st.sidebar.caption("Demo project. Do not enter real banking details.")

if "flash" in state:
    st.success(state.pop("flash"))

if page == "🏠 Home":
    home()
elif page == "📝 Open account":
    open_account()
elif page == "🔐 Log in":
    login()
elif page == "📊 Dashboard":
    dashboard(user)
elif page == "💰 Deposit":
    money_page("💰 Deposit money", deposit, "Deposit", "Money deposited",
               f"Amount in ₹ (maximum {MAX_DEPOSIT:,})", user)
elif page == "💸 Withdraw":
    money_page("💸 Withdraw money", withdraw, "Withdraw", "Money withdrawn",
               "Amount in ₹", user)
else:
    profile(user)