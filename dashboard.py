import streamlit as st
import random, re
import requests
import plotly.graph_objects as go
import database
import notifications

st.set_page_config(page_title="Prudentia AI", layout="centered", page_icon="🛡️")

BACKEND_URL = "http://localhost:8000"

# --- Custom Theme Polish (on top of .streamlit/config.toml) ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Ambient green glow at the top of the page */
div[data-testid="stAppViewContainer"] {
    position: relative;
}
div[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    top: -180px;
    left: 50%;
    transform: translateX(-50%);
    width: 900px;
    height: 400px;
    background: radial-gradient(ellipse at center, rgba(34, 197, 94, 0.35) 0%, rgba(34, 197, 94, 0) 70%);
    filter: blur(40px);
    pointer-events: none;
    z-index: 0;
}
div[data-testid="stAppViewContainer"] > .main {
    position: relative;
    z-index: 1;
}

.prudentia-title {
    text-align: center;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 3rem;
    background: linear-gradient(90deg, #00D4FF 0%, #22C55E 40%, #7C3AED 75%, #FF3EA5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0;
    text-shadow: 0 0 30px rgba(34, 197, 94, 0.25);
}
.prudentia-subtitle {
    text-align: center;
    color: #8B93A7;
    font-size: 0.95rem;
    margin-top: -6px;
    letter-spacing: 0.02em;
}

/* Buttons: gradient fill + glow on hover */
div.stButton > button {
    background: linear-gradient(90deg, #7C3AED, #00D4FF);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s ease-in-out;
}
div.stButton > button:hover {
    box-shadow: 0 0 16px rgba(124, 58, 237, 0.5), 0 0 24px rgba(34, 197, 94, 0.25);
    transform: translateY(-1px);
    color: white;
}

/* Inputs: subtle glass-card feel */
div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] {
    border-radius: 10px !important;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #141B2D, #1B2338);
    border: 1px solid rgba(124, 58, 237, 0.25);
    border-radius: 14px;
    padding: 14px 18px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1220 0%, #141B2D 100%);
    border-right: 1px solid rgba(124, 58, 237, 0.2);
}

/* Analysis report text */
.analysis-report, .analysis-report p, .analysis-report li, .analysis-report h1,
.analysis-report h2, .analysis-report h3, .analysis-report strong {
    font-family: 'Century', 'Century Gothic', serif !important;
    font-size: 10pt !important;
}
</style>
""", unsafe_allow_html=True)

# --- Initialize Auth States ---
if "auth_step" not in st.session_state: st.session_state.auth_step = "login"
if "otp_code" not in st.session_state: st.session_state.otp_code = None
if "temp_contact" not in st.session_state: st.session_state.temp_contact = ""
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "selected_report" not in st.session_state: st.session_state.selected_report = None

# --- Helper UI Components ---
def brand_header():
    st.markdown("<p class='prudentia-title'>🛡️ Prudentia AI</p>", unsafe_allow_html=True)
    st.markdown("<p class='prudentia-subtitle'>Professional Financial Risk Intelligence</p>", unsafe_allow_html=True)

# --- PASSWORD STRENGTH CHECKER ---
def check_pass(p):
    return database.is_password_strong(p)

# --- RISK METER ---
def risk_color(score):
    if score <= 30: return "#22C55E"   # green
    elif score <= 60: return "#F59E0B" # orange
    else: return "#EF4444"             # red

def render_risk_meter(score):
    color = risk_color(score)
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": " / 100", "font": {"color": "#E6E9F0", "size": 34}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#8B93A7"},
            "bar": {"color": color, "thickness": 0.3},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 30], "color": "rgba(34, 197, 94, 0.18)"},
                {"range": [30, 60], "color": "rgba(245, 158, 11, 0.18)"},
                {"range": [60, 100], "color": "rgba(239, 68, 68, 0.18)"},
            ],
        },
    ))
    fig.update_layout(
        height=220,
        margin=dict(l=20, r=20, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#E6E9F0"},
    )
    st.plotly_chart(fig, use_container_width=True)

def render_report(report_text):
    st.markdown(f"<div class='analysis-report'>\n\n{report_text}\n\n</div>", unsafe_allow_html=True)

# --- LOGIN PAGE ---
if not st.session_state.logged_in and st.session_state.auth_step == "login":
    brand_header()
    st.subheader("Login to your account")
    user = st.text_input("Username")
    passw = st.text_input("Password", type="password")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Login", use_container_width=True):
            user_row = database.login_user(user, passw)
            if user_row:
                st.session_state.logged_in = True
                st.session_state.username = user_row[0]
                st.session_state.full_name = user_row[2]
                st.rerun()
            else: st.error("Invalid credentials")
    with col2:
        if st.button("Signup Instead", use_container_width=True):
            st.session_state.auth_step = "signup_verify"
            st.rerun()
    
    if st.button("Forgot Password?", type="secondary"):
        st.session_state.auth_step = "forgot_password"
        st.rerun()

# --- SIGNUP STEP 1: CONTACT & OTP ---
elif st.session_state.auth_step == "signup_verify":
    brand_header()
    st.subheader("Create Account - Step 1")
    contact_method = st.radio("Verification Method", ["Email", "Phone Number"])
    contact_val = st.text_input(f"Enter your {contact_method}")

    if st.button("Generate OTP"):
        if contact_val:
            otp = str(random.randint(1000, 9999))
            st.session_state.otp_code = otp
            st.session_state.temp_contact = contact_val
            if contact_method == "Email":
                sent, msg = notifications.send_otp_email(contact_val, otp, purpose="verify your Prudentia AI account")
                if sent:
                    st.success(f"OTP sent to {contact_val}. Check your inbox.")
                else:
                    st.error(f"Could not send email: {msg}")
                    st.info(f"DEV FALLBACK: Your OTP is {otp}")
            else:
                st.warning("SMS delivery isn't set up yet — showing the code here instead.")
                st.info(f"SIMULATOR: Your OTP is {otp}")
        else: st.warning("Please enter contact info")

    entered_otp = st.text_input("Enter 4-Digit OTP")
    if st.button("Verify & Continue"):
        if entered_otp == st.session_state.otp_code:
            st.session_state.temp_contact_method = contact_method
            st.session_state.auth_step = "signup_profile"
            st.rerun()
        else: st.error("Invalid OTP")
    
    if st.button("Back to Login"): 
        st.session_state.auth_step = "login"
        st.rerun()

# --- SIGNUP STEP 2: PROFILE SETUP ---
elif st.session_state.auth_step == "signup_profile":
    brand_header()
    st.subheader("Complete your profile")
    fname = st.text_input("Full Name")
    uname = st.text_input("Choose Username")
    new_pass = st.text_input("Set Password", type="password")
    st.caption("Must have: 8+ chars, Capital, Small, Number, Special Char")

    if st.button("Register Account"):
        if not fname or not uname or not new_pass:
            st.warning("All fields are required")
        elif not check_pass(new_pass):
            st.error("Password is too weak!")
        else:
            email_val = st.session_state.temp_contact if st.session_state.get("temp_contact_method") == "Email" else ""
            phone_val = st.session_state.temp_contact if st.session_state.get("temp_contact_method") == "Phone Number" else ""
            ok, err = database.create_user(uname, new_pass, fname, email_val, phone_val)
            if ok:
                st.success("Registration Successful! Please login.")
                st.session_state.auth_step = "login"
                st.rerun()
            else: st.error(err)

# --- FORGOT PASSWORD PAGE ---
elif st.session_state.auth_step == "forgot_password":
    brand_header()
    st.subheader("Reset Password")
    target = st.text_input("Enter Email or Phone Number")
    
    if st.button("Get OTP"):
        otp = str(random.randint(1000, 9999))
        st.session_state.otp_code = otp
        if "@" in target:
            sent, msg = notifications.send_otp_email(target, otp, purpose="reset your Prudentia AI password")
            if sent:
                st.success(f"OTP sent to {target}. Check your inbox.")
            else:
                st.error(f"Could not send email: {msg}")
                st.info(f"DEV FALLBACK: Reset OTP is {otp}")
        else:
            st.warning("SMS delivery isn't set up yet — showing the code here instead.")
            st.info(f"SIMULATOR: Reset OTP is {otp}")
    
    f_otp = st.text_input("Verification Code")
    f_new_pass = st.text_input("New Password", type="password")

    if st.button("Update Password"):
        if f_otp == st.session_state.otp_code:
            if check_pass(f_new_pass):
                database.reset_password(target, f_new_pass)
                st.success("Password Updated! You can now login.")
                st.session_state.auth_step = "login"
                st.rerun()
            else: st.error("New password is not strong enough.")
        else: st.error("Incorrect OTP")

    if st.button("Return"):
        st.session_state.auth_step = "login"
        st.rerun()

# --- MAIN APP (post-login) ---
else:
    username = st.session_state.username

    with st.sidebar:
        st.markdown("<p style='font-family: \"Space Grotesk\", sans-serif; font-weight: 700; font-size: 1.3rem; background: linear-gradient(90deg, #00D4FF, #7C3AED); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>🛡️ Prudentia AI</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='color: #a0a0a0; margin-top: -8px;'>Welcome, <b>{st.session_state.get('full_name', username)}</b></p>", unsafe_allow_html=True)

        if st.button("➕ New Analysis", use_container_width=True):
            st.session_state.selected_report = None
            st.rerun()

        st.markdown("---")
        st.caption("History")
        try:
            hist_resp = requests.get(f"{BACKEND_URL}/history/{username}", timeout=5)
            history_items = hist_resp.json() if hist_resp.status_code == 200 else []
        except requests.exceptions.RequestException:
            history_items = []
            st.warning("Backend unreachable — history unavailable.")

        if not history_items:
            st.caption("No past analyses yet.")
        else:
            for item in history_items:
                label = f"{item['doc_type']} · {item['timestamp'][:16]}"
                if st.button(label, key=f"hist_{item['timestamp']}_{item['doc_type']}", use_container_width=True):
                    st.session_state.selected_report = item
                    st.rerun()

        st.markdown("---")
        with st.expander("⚙️ Settings"):
            st.write(f"Logged in as **{username}**")
            if st.button("Logout", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.auth_step = "login"
                st.session_state.selected_report = None
                st.rerun()

    brand_header()

    if st.session_state.selected_report:
        report = st.session_state.selected_report
        st.subheader(f"Report: {report['doc_type']}")
        render_risk_meter(report['risk_score'])
        render_report(report["report"])
    else:
        st.subheader("Analyze a Document")
        doc_type = st.selectbox("Document Type", ["Loan Agreement", "Tax Filing", "Investment Report", "Other"])
        uploaded_file = st.file_uploader("Upload PDF or CSV", type=["pdf", "csv"])

        if st.button("Run Analysis", type="primary", use_container_width=True):
            if not uploaded_file:
                st.warning("Please upload a file first.")
            else:
                with st.spinner("Analyzing document..."):
                    try:
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                        data = {"document_type": doc_type, "username": username}
                        resp = requests.post(f"{BACKEND_URL}/analyze", files=files, data=data, timeout=60)
                        if resp.status_code == 200:
                            result = resp.json()
                            st.success("Analysis complete!")
                            render_risk_meter(result['risk_score'])
                            render_report(result["report"])
                        else:
                            st.error(f"Backend error: {resp.json().get('message', resp.text)}")
                    except requests.exceptions.RequestException as e:
                        st.error(f"Could not reach backend: {e}")
