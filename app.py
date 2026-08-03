"""
SMART EXPENSE TRACKER
A single-file Streamlit application using Python, Pandas, Plotly, and CSV files.
No database is used — all data is stored in users.csv and expenses.csv.

Run with:  streamlit run app.py
"""

import os
import calendar
from datetime import datetime, date

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# CONSTANTS
# ============================================================

USERS_FILE = "users.csv"
EXPENSES_FILE = "expenses.csv"

USER_COLUMNS = [
    "Name", "Username", "Password", "Age", "Gender",
    "Role", "College", "Company", "Monthly Income"
]

EXPENSE_COLUMNS = [
    "Username", "Date", "Week", "Month", "Category", "Amount", "Description"
]

CATEGORIES = [
    "Food", "Travel", "Shopping", "Education",
    "Entertainment", "Bills", "Medical", "Recharge", "Others"
]

# ============================================================
# PAGE CONFIG + THEME
# ============================================================

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #0a1128;
        color: #ffffff;
    }
    section[data-testid="stSidebar"] {
        background-color: #000000;
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    h1, h2, h3, h4, h5, h6, p, label, span, div {
        color: #ffffff;
    }
    div.stButton > button {
        background-color: #16a34a;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 1.2rem;
        font-weight: 600;
        box-shadow: 0 2px 6px rgba(0,0,0,0.3);
    }
    div.stButton > button:hover {
        background-color: #15803d;
        color: white;
    }
    .logout-btn button {
        background-color: #dc2626 !important;
    }
    .logout-btn button:hover {
        background-color: #b91c1c !important;
    }
    .metric-card {
        background-color: #111c44;
        border-radius: 16px;
        padding: 1.2rem;
        box-shadow: 0 4px 10px rgba(0,0,0,0.35);
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 0.95rem;
        color: #9ca3af;
    }
    .metric-card h1 {
        margin: 0.3rem 0 0 0;
        font-size: 1.7rem;
        color: #ffffff;
    }
    .insight-box {
        background-color: #111c44;
        border-left: 4px solid #16a34a;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.6rem;
    }
    input, textarea {
        border-radius: 8px !important;
    }

    /* Fix selectbox / dropdown options visibility (dark theme) */
    div[data-baseweb="select"] > div {
        background-color: #111c44 !important;
        color: #ffffff !important;
        border-color: #374151 !important;
    }
    div[data-baseweb="popover"] {
        background-color: #111c44 !important;
    }
    ul[role="listbox"] {
        background-color: #111c44 !important;
    }
    li[role="option"] {
        background-color: #111c44 !important;
        color: #ffffff !important;
    }
    li[role="option"]:hover {
        background-color: #1e293b !important;
    }
    li[aria-selected="true"] {
        background-color: #16a34a !important;
        color: #ffffff !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

LIGHT_CSS_OVERRIDE = """
<style>
    .stApp { background-color: #f3f4f6; color: #111827; }
    h1, h2, h3, h4, h5, h6, p, label, span, div { color: #111827; }
    .metric-card { background-color: #ffffff; }
    .metric-card h3 { color: #4b5563; }
    .metric-card h1 { color: #111827; }
    .insight-box { background-color: #ffffff; }
    section[data-testid="stSidebar"] { background-color: #111827; }
    section[data-testid="stSidebar"] * { color: #ffffff !important; }

    /* Fix selectbox / dropdown options visibility (light theme) */
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #111827 !important;
        border-color: #d1d5db !important;
    }
    div[data-baseweb="popover"] {
        background-color: #ffffff !important;
    }
    ul[role="listbox"] {
        background-color: #ffffff !important;
    }
    li[role="option"] {
        background-color: #ffffff !important;
        color: #111827 !important;
    }
    li[role="option"]:hover {
        background-color: #f3f4f6 !important;
    }
    li[aria-selected="true"] {
        background-color: #16a34a !important;
        color: #ffffff !important;
    }
</style>
"""

# ============================================================
# CSV HELPER FUNCTIONS
# ============================================================

def init_files():
    """Create users.csv and expenses.csv with headers if they do not exist."""
    if not os.path.exists(USERS_FILE):
        pd.DataFrame(columns=USER_COLUMNS).to_csv(USERS_FILE, index=False)
    if not os.path.exists(EXPENSES_FILE):
        pd.DataFrame(columns=EXPENSE_COLUMNS).to_csv(EXPENSES_FILE, index=False)


def load_users():
    try:
        df = pd.read_csv(USERS_FILE, dtype=str)
    except (pd.errors.EmptyDataError, FileNotFoundError):
        df = pd.DataFrame(columns=USER_COLUMNS)
    for col in USER_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df


def save_users(df):
    df.to_csv(USERS_FILE, index=False)


def load_expenses():
    try:
        df = pd.read_csv(EXPENSES_FILE, dtype=str)
    except (pd.errors.EmptyDataError, FileNotFoundError):
        df = pd.DataFrame(columns=EXPENSE_COLUMNS)
    for col in EXPENSE_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    if not df.empty:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df["Week"] = pd.to_numeric(df["Week"], errors="coerce").fillna(0).astype(int)
    return df


def save_expenses(df):
    out = df.copy()
    if not out.empty:
        out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")
    out.to_csv(EXPENSES_FILE, index=False)


def week_of_month(d):
    """Return week number (1-5) of a given date within its month."""
    first_day = d.replace(day=1)
    dom = d.day
    adjusted_dom = dom + first_day.weekday()
    return int((adjusted_dom - 1) // 7) + 1


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

def init_session_state():
    defaults = {
        "page": "login",
        "logged_in": False,
        "username": None,
        "theme": "dark",
        "edit_expense_index": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ============================================================
# AUTH PAGES
# ============================================================

def login_page():
    st.markdown("<h1 style='text-align:center;'>💰 SMART EXPENSE TRACKER</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Login</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")

        if st.button("Login", use_container_width=True):
            if not username or not password:
                st.error("Please enter both username and password.")
            else:
                users = load_users()
                match = users[users["Username"] == username]
                if match.empty:
                    st.error("Username not found. Please sign up first.")
                elif str(match.iloc[0]["Password"]) != password:
                    st.error("Incorrect password. Please try again.")
                else:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.page = "welcome"
                    st.rerun()

        st.markdown("<p style='text-align:center;'>Don't have an account?</p>", unsafe_allow_html=True)
        if st.button("Sign Up", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()


def signup_page():
    st.markdown("<h1 style='text-align:center;'>💰 SMART EXPENSE TRACKER</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Create Account</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        name = st.text_input("Full Name")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        age = st.number_input("Age", min_value=10, max_value=100, value=20, step=1)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        role = st.selectbox("Role", ["Student", "Employee"])

        college, company, monthly_income = "", "", 0.0
        if role == "Student":
            college = st.text_input("College Name")
            monthly_income = st.number_input("Monthly Pocket Money (₹)", min_value=0.0, step=100.0)
        else:
            company = st.text_input("Company Name")
            monthly_income = st.number_input("Monthly Salary (₹)", min_value=0.0, step=500.0)

        if st.button("Create Account", use_container_width=True):
            errors = []
            if not name.strip():
                errors.append("Full Name is required.")
            if not username.strip():
                errors.append("Username is required.")
            if not password:
                errors.append("Password is required.")
            if password != confirm_password:
                errors.append("Passwords do not match.")
            if role == "Student" and not college.strip():
                errors.append("College Name is required.")
            if role == "Employee" and not company.strip():
                errors.append("Company Name is required.")

            users = load_users()
            if username.strip() in users["Username"].values:
                errors.append("Username already exists. Please choose another.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                new_row = pd.DataFrame([{
                    "Name": name.strip(),
                    "Username": username.strip(),
                    "Password": password,
                    "Age": int(age),
                    "Gender": gender,
                    "Role": role,
                    "College": college.strip(),
                    "Company": company.strip(),
                    "Monthly Income": float(monthly_income),
                }])
                users = pd.concat([users, new_row], ignore_index=True)
                save_users(users)
                st.success("Account created successfully! Please log in.")
                st.session_state.page = "login"
                st.rerun()

        if st.button("Back to Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()


def welcome_page():
    users = load_users()
    user_row = users[users["Username"] == st.session_state.username].iloc[0]

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown(
        f"<h1 style='text-align:center;'>SMART EXPENSE TRACKER</h1>"
        f"<h3 style='text-align:center;'>Welcome, {user_row['Name']}!</h3>"
        f"<p style='text-align:center; font-style:italic; color:#9ca3af;'>"
        f"\"Save Today, Enjoy Tomorrow.\"</p>",
        unsafe_allow_html=True
    )
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("Start", use_container_width=True):
            st.session_state.page = "dashboard"
            st.rerun()
        if st.button("Logout", use_container_width=True):
            do_logout()


def do_logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.page = "login"
    st.rerun()


# ============================================================
# DATA HELPERS FOR THE LOGGED-IN USER
# ============================================================

def get_user_row():
    users = load_users()
    row = users[users["Username"] == st.session_state.username]
    return row.iloc[0] if not row.empty else None


def get_user_expenses():
    expenses = load_expenses()
    if expenses.empty:
        return expenses
    return expenses[expenses["Username"] == st.session_state.username].copy()


def get_monthly_income(user_row):
    try:
        return float(user_row["Monthly Income"])
    except (ValueError, TypeError):
        return 0.0


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

def sidebar_navigation():
    user_row = get_user_row()
    with st.sidebar:
        st.markdown(f"### 👋 Hello, {user_row['Name'].split(' ')[0]}")
        st.markdown("---")
        nav = st.radio(
            "Navigate",
            ["Dashboard", "Add Expense", "Manage Expenses", "Weekly Report",
             "Monthly Report", "Analytics", "Profile", "Settings"],
            label_visibility="collapsed"
        )
        st.markdown("---")
        st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
        if st.button("Logout", use_container_width=True):
            do_logout()
        st.markdown('</div>', unsafe_allow_html=True)
    return nav


# ============================================================
# METRIC CARD RENDERER
# ============================================================

def metric_card(col, label, value):
    with col:
        st.markdown(
            f"""<div class="metric-card"><h3>{label}</h3><h1>{value}</h1></div>""",
            unsafe_allow_html=True
        )


# ============================================================
# DASHBOARD
# ============================================================

def dashboard_page():
    user_row = get_user_row()
    expenses = get_user_expenses()
    income = get_monthly_income(user_row)

    st.markdown(f"## Hello, {user_row['Name']} 👋")
    st.markdown("Here is your financial overview.")

    total_expense = expenses["Amount"].sum() if not expenses.empty else 0.0
    remaining = income - total_expense
    savings = remaining if remaining > 0 else 0.0

    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, "Monthly Income", f"₹{income:,.0f}")
    metric_card(c2, "Total Expenses", f"₹{total_expense:,.0f}")
    metric_card(c3, "Remaining Balance", f"₹{remaining:,.0f}")
    metric_card(c4, "Total Savings", f"₹{savings:,.0f}")

    st.markdown("<br>", unsafe_allow_html=True)

    if expenses.empty:
        st.info("No expenses recorded yet. Add your first expense from the sidebar!")
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Category-wise Distribution")
        cat_sum = expenses.groupby("Category")["Amount"].sum().reset_index()
        fig = px.pie(cat_sum, names="Category", values="Amount", hole=0.4)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Daily Spending Trend")
        daily = expenses.groupby(expenses["Date"].dt.date)["Amount"].sum().reset_index()
        daily.columns = ["Date", "Amount"]
        fig2 = px.line(daily, x="Date", y="Amount", markers=True)
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig2, use_container_width=True)


# ============================================================
# ADD EXPENSE
# ============================================================

def add_expense_page():
    st.markdown("## ➕ Add Expense")

    col1, col2 = st.columns(2)
    with col1:
        exp_date = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", CATEGORIES)
    with col2:
        amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        description = st.text_input("Description")

    if st.button("Add Expense"):
        if amount <= 0:
            st.error("Amount must be greater than 0.")
        else:
            expenses = load_expenses()
            new_row = pd.DataFrame([{
                "Username": st.session_state.username,
                "Date": pd.to_datetime(exp_date),
                "Week": week_of_month(exp_date),
                "Month": calendar.month_name[exp_date.month],
                "Category": category,
                "Amount": float(amount),
                "Description": description.strip(),
            }])
            expenses = pd.concat([expenses, new_row], ignore_index=True)
            save_expenses(expenses)
            st.success("Expense added successfully!")
            st.rerun()


# ============================================================
# MANAGE EXPENSES (View / Edit / Delete / Search / Filter)
# ============================================================

def manage_expenses_page():
    st.markdown("## 📋 Manage Expenses")
    expenses = get_user_expenses()

    if expenses.empty:
        st.info("No expenses to show yet.")
        return

    expenses = expenses.reset_index(drop=True)

    with st.expander("🔍 Search & Filter", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            search_text = st.text_input("Search Description")
        with col2:
            cat_filter = st.selectbox("Category", ["All"] + CATEGORIES)
        with col3:
            month_filter = st.selectbox(
                "Month", ["All"] + sorted(expenses["Month"].dropna().unique().tolist())
            )
        with col4:
            week_filter = st.selectbox("Week", ["All", 1, 2, 3, 4, 5])

        date_filter = st.date_input("Filter by exact date (optional)", value=None)

    filtered = expenses.copy()
    if search_text:
        filtered = filtered[filtered["Description"].str.contains(search_text, case=False, na=False)]
    if cat_filter != "All":
        filtered = filtered[filtered["Category"] == cat_filter]
    if month_filter != "All":
        filtered = filtered[filtered["Month"] == month_filter]
    if week_filter != "All":
        filtered = filtered[filtered["Week"] == int(week_filter)]
    if date_filter:
        filtered = filtered[filtered["Date"].dt.date == date_filter]

    st.markdown(f"#### Showing {len(filtered)} of {len(expenses)} expenses")

    display_df = filtered.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        display_df[["Date", "Week", "Month", "Category", "Amount", "Description"]],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.markdown("#### ✏️ Edit or 🗑️ Delete an Expense")

    if filtered.empty:
        st.info("No matching expenses to edit or delete.")
        return

    filtered = filtered.reset_index()  # keep original index in column 'index'
    options = {
        f"{row['Date'].strftime('%Y-%m-%d')} | {row['Category']} | ₹{row['Amount']:.0f} | {row['Description']}": row["index"]
        for _, row in filtered.iterrows()
    }
    selected_label = st.selectbox("Select an expense", list(options.keys()))
    selected_index = options[selected_label]

    all_expenses = load_expenses()
    row_data = all_expenses.loc[selected_index]

    col1, col2 = st.columns(2)
    with col1:
        new_date = st.date_input("Edit Date", value=row_data["Date"].date(), key="edit_date")
        new_category = st.selectbox(
            "Edit Category", CATEGORIES,
            index=CATEGORIES.index(row_data["Category"]) if row_data["Category"] in CATEGORIES else 0,
            key="edit_category"
        )
    with col2:
        new_amount = st.number_input("Edit Amount (₹)", min_value=0.0, value=float(row_data["Amount"]), step=10.0, key="edit_amount")
        new_description = st.text_input("Edit Description", value=str(row_data["Description"]), key="edit_description")

    ecol1, ecol2 = st.columns(2)
    with ecol1:
        if st.button("Update Expense", use_container_width=True):
            all_expenses.loc[selected_index, "Date"] = pd.to_datetime(new_date)
            all_expenses.loc[selected_index, "Week"] = week_of_month(new_date)
            all_expenses.loc[selected_index, "Month"] = calendar.month_name[new_date.month]
            all_expenses.loc[selected_index, "Category"] = new_category
            all_expenses.loc[selected_index, "Amount"] = float(new_amount)
            all_expenses.loc[selected_index, "Description"] = new_description.strip()
            save_expenses(all_expenses)
            st.success("Expense updated successfully!")
            st.rerun()
    with ecol2:
        if st.button("Delete Expense", use_container_width=True):
            all_expenses = all_expenses.drop(index=selected_index).reset_index(drop=True)
            save_expenses(all_expenses)
            st.success("Expense deleted successfully!")
            st.rerun()


# ============================================================
# WEEKLY REPORT
# ============================================================

def weekly_report_page():
    st.markdown("## 📅 Weekly Report")
    user_row = get_user_row()
    income = get_monthly_income(user_row)
    expenses = get_user_expenses()

    if expenses.empty:
        st.info("No expenses recorded yet.")
        return

    months = sorted(expenses["Month"].dropna().unique().tolist())
    selected_month = st.selectbox("Select Month", months, index=len(months) - 1)
    month_expenses = expenses[expenses["Month"] == selected_month]

    week_totals = []
    for w in [1, 2, 3, 4, 5]:
        week_df = month_expenses[month_expenses["Week"] == w]
        total = week_df["Amount"].sum()
        if total > 0 or w <= 4:
            remaining = income / 4 - total  # rough weekly allocation
            highest_cat = week_df.groupby("Category")["Amount"].sum().idxmax() if not week_df.empty else "—"
            lowest_cat = week_df.groupby("Category")["Amount"].sum().idxmin() if not week_df.empty else "—"
            week_totals.append({
                "Week": f"Week {w}",
                "Total Expense": total,
                "Remaining Balance": remaining,
                "Highest Category": highest_cat,
                "Lowest Category": lowest_cat,
            })

    week_df_display = pd.DataFrame(week_totals)
    st.dataframe(week_df_display, use_container_width=True, hide_index=True)

    st.markdown("#### Weekly Expense Chart")
    fig = px.bar(week_df_display, x="Week", y="Total Expense", color="Week")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# MONTHLY REPORT
# ============================================================

def monthly_report_page():
    st.markdown("## 🗓️ Monthly Report")
    user_row = get_user_row()
    income = get_monthly_income(user_row)
    expenses = get_user_expenses()

    if expenses.empty:
        st.info("No expenses recorded yet.")
        return

    months = sorted(expenses["Month"].dropna().unique().tolist())
    selected_month = st.selectbox("Select Month", months, index=len(months) - 1, key="monthly_report_month")
    month_expenses = expenses[expenses["Month"] == selected_month]

    total_expense = month_expenses["Amount"].sum()
    remaining = income - total_expense
    savings = remaining if remaining > 0 else 0.0

    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, "Monthly Income", f"₹{income:,.0f}")
    metric_card(c2, "Total Expense", f"₹{total_expense:,.0f}")
    metric_card(c3, "Remaining Balance", f"₹{remaining:,.0f}")
    metric_card(c4, "Savings", f"₹{savings:,.0f}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Monthly Expense Trend")
        daily = month_expenses.groupby(month_expenses["Date"].dt.date)["Amount"].sum().reset_index()
        daily.columns = ["Date", "Amount"]
        fig = px.line(daily, x="Date", y="Amount", markers=True)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Category-wise Distribution")
        cat_sum = month_expenses.groupby("Category")["Amount"].sum().reset_index()
        fig2 = px.pie(cat_sum, names="Category", values="Amount", hole=0.4)
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig2, use_container_width=True)


# ============================================================
# ANALYTICS
# ============================================================

def analytics_page():
    st.markdown("## 📊 Expense Analytics")
    expenses = get_user_expenses()

    if expenses.empty:
        st.info("No expenses recorded yet.")
        return

    cat_totals = expenses.groupby("Category")["Amount"].sum()
    highest_cat = cat_totals.idxmax()
    lowest_cat = cat_totals.idxmin()

    day_totals = expenses.groupby(expenses["Date"].dt.date)["Amount"].sum()
    highest_day = day_totals.idxmax()
    lowest_day = day_totals.idxmin()

    num_days = expenses["Date"].dt.date.nunique()
    avg_daily = expenses["Amount"].sum() / num_days if num_days else 0
    num_weeks = expenses["Week"].nunique()
    avg_weekly = expenses["Amount"].sum() / num_weeks if num_weeks else 0
    num_months = expenses["Month"].nunique()
    avg_monthly = expenses["Amount"].sum() / num_months if num_months else 0
    total_transactions = len(expenses)

    c1, c2, c3 = st.columns(3)
    metric_card(c1, "Highest Expense Category", highest_cat)
    metric_card(c2, "Lowest Expense Category", lowest_cat)
    metric_card(c3, "Total Transactions", total_transactions)

    c4, c5 = st.columns(2)
    metric_card(c4, "Most Expensive Day", str(highest_day))
    metric_card(c5, "Least Expensive Day", str(lowest_day))

    c6, c7, c8 = st.columns(3)
    metric_card(c6, "Average Daily Expense", f"₹{avg_daily:,.0f}")
    metric_card(c7, "Average Weekly Expense", f"₹{avg_weekly:,.0f}")
    metric_card(c8, "Average Monthly Expense", f"₹{avg_monthly:,.0f}")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 💡 Smart Insights")
    generate_insights(expenses)


def generate_insights(expenses):
    user_row = get_user_row()
    income = get_monthly_income(user_row)

    insights = []
    total_expense = expenses["Amount"].sum()

    if income > 0:
        pct_spent = (total_expense / income) * 100
        insights.append(f"You spent {pct_spent:.0f}% of your monthly income.")

    cat_totals = expenses.groupby("Category")["Amount"].sum()
    if not cat_totals.empty:
        insights.append(f"{cat_totals.idxmax()} is your highest spending category.")

    months = sorted(expenses["Month"].dropna().unique().tolist(),
                     key=lambda m: list(calendar.month_name).index(m) if m in calendar.month_name else 0)
    if len(months) >= 2:
        current_month, prev_month = months[-1], months[-2]
        current_total = expenses[expenses["Month"] == current_month]["Amount"].sum()
        prev_total = expenses[expenses["Month"] == prev_month]["Amount"].sum()
        for cat in ["Shopping", "Food", "Travel", "Entertainment"]:
            cur_cat = expenses[(expenses["Month"] == current_month) & (expenses["Category"] == cat)]["Amount"].sum()
            prev_cat = expenses[(expenses["Month"] == prev_month) & (expenses["Category"] == cat)]["Amount"].sum()
            if prev_cat > 0 and cur_cat > prev_cat:
                insights.append(f"{cat} expenses increased compared to last month.")
                break

        remaining = income - current_total
        if remaining > 0:
            insights.append(f"You saved ₹{remaining:,.0f} this month.")

    week_totals = expenses.groupby("Week")["Amount"].sum()
    if not week_totals.empty:
        insights.append(f"Your highest spending week was Week {int(week_totals.idxmax())}.")
        insights.append(f"Your lowest spending week was Week {int(week_totals.idxmin())}.")

    remaining_balance = income - total_expense
    insights.append(f"Your remaining balance is ₹{remaining_balance:,.0f}.")

    if not insights:
        st.info("Add more expenses to unlock smart insights.")
    else:
        for insight in insights:
            st.markdown(f'<div class="insight-box">✨ {insight}</div>', unsafe_allow_html=True)


# ============================================================
# PROFILE
# ============================================================

def profile_page():
    st.markdown("## 👤 Profile")
    users = load_users()
    user_row = get_user_row()

    st.markdown(f"""
    <div class="metric-card" style="text-align:left;">
        <p><b>Name:</b> {user_row['Name']}</p>
        <p><b>Username:</b> {user_row['Username']}</p>
        <p><b>Age:</b> {user_row['Age']}</p>
        <p><b>Gender:</b> {user_row['Gender']}</p>
        <p><b>Role:</b> {user_row['Role']}</p>
        <p><b>{'College' if user_row['Role'] == 'Student' else 'Company'}:</b> {user_row['College'] if user_row['Role'] == 'Student' else user_row['Company']}</p>
        <p><b>Monthly Income:</b> ₹{float(user_row['Monthly Income']):,.0f}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Edit Profile", "Change Password"])

    with tab1:
        new_name = st.text_input("Name", value=user_row["Name"])
        new_income = st.number_input("Monthly Income (₹)", min_value=0.0, value=float(user_row["Monthly Income"]), step=100.0)
        if st.button("Save Profile Changes"):
            idx = users[users["Username"] == st.session_state.username].index[0]
            users.loc[idx, "Name"] = new_name.strip()
            users.loc[idx, "Monthly Income"] = float(new_income)
            save_users(users)
            st.success("Profile updated successfully!")
            st.rerun()

    with tab2:
        old_pw = st.text_input("Current Password", type="password")
        new_pw = st.text_input("New Password", type="password")
        confirm_pw = st.text_input("Confirm New Password", type="password")
        if st.button("Change Password"):
            if str(user_row["Password"]) != old_pw:
                st.error("Current password is incorrect.")
            elif new_pw != confirm_pw:
                st.error("New passwords do not match.")
            elif not new_pw:
                st.error("New password cannot be empty.")
            else:
                idx = users[users["Username"] == st.session_state.username].index[0]
                users.loc[idx, "Password"] = new_pw
                save_users(users)
                st.success("Password changed successfully!")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Logout", key="profile_logout"):
        do_logout()


# ============================================================
# SETTINGS
# ============================================================

def settings_page():
    st.markdown("## ⚙️ Settings")

    st.markdown("#### Theme")
    theme = st.radio("Choose theme", ["Dark Mode", "Light Mode"],
                      index=0 if st.session_state.theme == "dark" else 1)
    st.session_state.theme = "dark" if theme == "Dark Mode" else "light"

    st.markdown("#### Data")
    expenses = get_user_expenses()
    if not expenses.empty:
        csv_data = expenses.to_csv(index=False).encode("utf-8")
        st.download_button("Export Expenses as CSV", data=csv_data,
                            file_name=f"{st.session_state.username}_expenses.csv", mime="text/csv")
    else:
        st.info("No expenses to export yet.")

    if st.button("Reset All Expenses"):
        st.session_state["confirm_reset"] = True

    if st.session_state.get("confirm_reset"):
        st.warning("This will permanently delete all your expenses. Are you sure?")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Yes, Delete Everything"):
                all_expenses = load_expenses()
                all_expenses = all_expenses[all_expenses["Username"] != st.session_state.username]
                save_expenses(all_expenses)
                st.session_state["confirm_reset"] = False
                st.success("All expenses have been reset.")
                st.rerun()
        with c2:
            if st.button("Cancel"):
                st.session_state["confirm_reset"] = False
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Logout", key="settings_logout"):
        do_logout()


# ============================================================
# MAIN APP ROUTER
# ============================================================

def main():
    init_files()
    init_session_state()

    if st.session_state.theme == "light":
        st.markdown(LIGHT_CSS_OVERRIDE, unsafe_allow_html=True)

    if not st.session_state.logged_in:
        if st.session_state.page == "signup":
            signup_page()
        else:
            login_page()
        return

    if st.session_state.page == "welcome":
        welcome_page()
        return

    nav = sidebar_navigation()
    page_map = {
        "Dashboard": dashboard_page,
        "Add Expense": add_expense_page,
        "Manage Expenses": manage_expenses_page,
        "Weekly Report": weekly_report_page,
        "Monthly Report": monthly_report_page,
        "Analytics": analytics_page,
        "Profile": profile_page,
        "Settings": settings_page,
    }
    page_map[nav]()


if __name__ == "__main__":
    main()