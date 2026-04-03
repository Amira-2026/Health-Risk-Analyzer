import json
import os 
import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Health Tracker", layout="wide")

# 🎨 ---------- CUSTOM UI ----------
st.markdown("""
<style>
/* Background */
.stApp {
    background- color: white;
    color: black;
}

/* Title */
.title {
    text-align: center;
    font-size: 38px;
    color: #d289e0;
    font-weight: bold;
}
/* SKY BLUE TABS*/
button[data-baseweb="tab"] {
    background-color: #c875d9;
    color: #ebd5f0;
    border-radius: 10px;
    padding: 10px;
    margin-right: 5px;
}
button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #ba78d6;
    color: white;
    font-weight: bold;
}

/* Metric Cards */
.metric-box {
    background: linear-gradient(135deg, #38bdf, #0ea5e9);
    padding: 25px;
    border-radius: 15px;
    color: pink;
    text-align: center;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
    transition: 0.3s;
}
.metric-box:hover {
    transform: scale(1.05);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #e8a5e6;
}
</style>
""", unsafe_allow_html=True)

# ---------- FILES ----------
USER_FILE = "users.json"
DATA_FILE = "data.csv"

# ---------- USER FUNCTIONS ----------
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_user(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f)

def register_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = password
    save_user(users)
    return True

def login_user(username, password):
    users = load_users()
    return users.get(username) == password

# ---------- DATA FUNCTIONS ----------
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame()

def save_data(new_data):
    if os.path.exists(DATA_FILE):
        old_data = pd.read_csv(DATA_FILE)
        new_data = pd.concat([old_data, new_data], ignore_index=True)
    new_data.to_csv(DATA_FILE, index=False)

def calculate_risk(latest):
        score = 0

        bmi = latest["weight"] / (latest["height"] ** 2)

        # BMI
        if bmi < 18.5 or bmi > 30:
           score += 2
        elif bmi > 25:
           score += 1

        # Heart Rate
        if latest["heart_rate"] > 100:
           score += 2
        elif latest["heart_rate"] > 85:
             score += 1

        # Cholesterol
        if latest["cholesterol"] > 240:
            score += 2
        elif latest["cholesterol"] > 200:
            score += 1

        # Sleep
        if latest["sleep"] < 5:
           score += 2
        elif latest["sleep"] < 7:
            score += 1

        # Smoking
        if latest["smoke"] == "Yes":
           score += 2

        return score, bmi

# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

# ---------- LOGIN PAGE ----------
if not st.session_state.logged_in:
    st.markdown('<p class="title">🔐 Health Tracker Login</p>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if login_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("✅ Login successful")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

    with tab2:
        new_user = st.text_input("New Username")
        new_pass = st.text_input("New Password", type="password")

        if st.button("Register"):
            if register_user(new_user, new_pass):
                st.success("✅ Registration successful!")
            else:
                st.error("❌ Username exists")
    

# ---------- MAIN APP ----------
else:
    st.sidebar.write(f"👤 Logged in as: {st.session_state.username}")
    if not st.session_state.get("logged_in"):
        pass
    else:
         st.sidebar.write(f"👤 {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    df = load_data()

    #-------TABS-------

    tab1, tab2, tab3, tab4 = st.tabs(["🏠 Home", "📥 Tracker", "📊 Analysis", "🧠 Risk Score"])

    # ===== HOME =====
    with tab1:
        st.markdown('<p class="title">🏥 Health Dashboard</p>', unsafe_allow_html=True)

        if not df.empty:
            user_df = df[df["user"] == st.session_state.username]

            if not user_df.empty:
                latest = user_df.iloc[-1]
                bmi = latest["weight"] / (latest["height"] ** 2)

                col1, col2, col3 = st.columns(3)

                col1.markdown(f"""
                <div class="metric-box">
                    <h3>BMI</h3>
                    <h1>{round(bmi,2)}</h1>
                </div>
                """, unsafe_allow_html=True)

                col2.markdown(f"""
                <div class="metric-box">
                    <h3>Heart Rate</h3>
                    <h1>{latest["heart_rate"]}</h1>
                </div>
                """, unsafe_allow_html=True)

                col3.markdown(f"""
                <div class="metric-box">
                    <h3>Calories</h3>
                    <h1>{latest["calories"]}</h1>
                </div>
                """, unsafe_allow_html=True)

            else:
                st.info("No user data yet")
        else:
            st.info("No data yet")

    # ===== TRACKER =====
    with tab2:
        st.markdown('<p class="title">📥 Daily Entry</p>', unsafe_allow_html=True)

        with st.form("form"):
            weight = st.number_input("Weight (kg)", min_value=1.0)
            height = st.number_input("Height (m)", min_value=1.0)
            age = st.number_input("Age", min_value=1)

            heart_rate = st.number_input("Heart Rate", min_value=30)
            bp = st.text_input("Blood Pressure")
            cholesterol = st.number_input("Cholesterol", min_value=100)

            sleep = st.number_input("Sleep Hours", min_value=0.0)
            exercise = st.selectbox("Exercise", ["Low","Moderate","High"])
            smoke = st.selectbox("Smoking", ["No","Yes"])

            calories = st.number_input("Calories", min_value=0)

            if st.form_submit_button("Save"):
                new_data = pd.DataFrame({
                    "date":[date.today()],
                    "user":[st.session_state.username],
                    "weight":[weight],
                    "height":[height],
                    "age":[age],
                    "heart_rate":[heart_rate],
                    "bp":[bp],
                    "cholesterol":[cholesterol],
                    "sleep":[sleep],
                    "exercise":[exercise],
                    "smoke":[smoke],
                    "calories":[calories]
                })

                save_data(new_data)
                st.success("✅ Saved!")

    # ===== ANALYSIS =====
    with tab3:
        st.markdown('<p class="title">📊 Analysis</p>', unsafe_allow_html=True)

        if not df.empty:
            user_df = df[df["user"] == st.session_state.username]

            if not user_df.empty:
                user_df["date"] = pd.to_datetime(user_df["date"])

                st.line_chart(user_df.set_index("date")["weight"])
                st.line_chart(user_df.set_index("date")["heart_rate"])
                st.line_chart(user_df.set_index("date")["sleep"])
            else:
                st.warning("No user data")
        else:
            st.warning("No data")

    # ===== RISK SCORE =====
    with tab4:
        st.markdown('<p class="title">🧠 Health Risk Score</p>', unsafe_allow_html=True)

        if not df.empty:
           user_df = df[df["user"] == st.session_state.username]

        if not user_df.empty:
            latest = user_df.iloc[-1]
            score, bmi = calculate_risk(latest)

            # 🎨 Risk Level
            if score <= 3:
                risk = "🟢 Low Risk"
                color = "#22c55e"
            elif score <= 6:
                risk = "🟡 Medium Risk"
                color = "#facc15"
            else:
                risk = "🔴 High Risk"
                color = "#ef4444"

            # 🌟 Display Card
            st.markdown(
                f"""
                <div style="
                    background: {color};
                    padding: 30px;
                    border-radius: 15px;
                    text-align: center;
                    color: white;
                    font-size: 25px;
                    font-weight: bold;
                    box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
                ">
                    {risk} <br><br>
                    Score: {score}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("### 📊 Breakdown")
            st.write(f"**BMI:** {round(bmi, 2)}")
            st.write(f"**Heart Rate:** {latest['heart_rate']}")
            st.write(f"**Cholesterol:** {latest['cholesterol']}")
            st.write(f"**Sleep:** {latest['sleep']}")
            st.write(f"**Smoking:** {latest['smoke']}")

        else:
            st.warning("No user data")

       

    