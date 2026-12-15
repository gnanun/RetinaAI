import streamlit as st

DEMO_USERS = {
    "admin": "retina123",
    "doctor": "dr2025",
}

def require_login():
    """Safe login gate — works once per session, never throws KeyError."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user" not in st.session_state:
        st.session_state["user"] = ""

    if st.session_state.get("logged_in", False):
        return

    st.set_page_config(
        page_title="RetinaAI | Sign In",
        page_icon=":material/visibility:",
        layout="centered",
        initial_sidebar_state="collapsed"
    )

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap');
    .stApp {
      background:
        radial-gradient(1200px 600px at 10% -10%, rgba(14,165,233,0.08), transparent 60%),
        radial-gradient(900px 500px at 90% 0%, rgba(20,184,166,0.07), transparent 55%),
        #f6f9fc !important;
      font-family: 'Inter', sans-serif;
    }
    header[data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stToolbar"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }

    .login-wrap {
      max-width: 420px;
      margin: 4rem auto 0;
      background: rgba(255,255,255,0.78);
      backdrop-filter: blur(16px);
      border: 1px solid rgba(15,23,42,0.08);
      border-radius: 24px;
      padding: 2.2rem 2rem;
      box-shadow: 0 20px 50px -15px rgba(15,23,42,0.15);
    }
    .login-brand {
      display:flex; align-items:center; justify-content:center; gap:0.6rem;
      font-size:1.8rem; font-weight:700; color:#0f172a; margin-bottom:0.3rem;
    }
    .login-brand svg { color:#0ea5e9; }
    .login-sub { text-align:center; color:#64748b; font-size:0.9rem; margin-bottom:1.6rem; }

    div[data-testid="stTextInput"] input {
      background:#ffffff !important;
      border:1px solid rgba(15,23,42,0.12) !important;
      border-radius:12px !important;
      padding:0.7rem 0.9rem !important;
      font-size:0.92rem !important;
      color:#0f172a !important;
    }
    div[data-testid="stTextInput"] input:focus {
      border-color:#0ea5e9 !important;
      box-shadow:0 0 0 3px rgba(14,165,233,0.15) !important;
    }
    div[data-testid="stTextInput"] label {
      font-size:0.78rem !important;
      font-weight:600 !important;
      color:#64748b !important;
    }
    div.stButton > button {
      width:100%;
      background:linear-gradient(120deg,#0ea5e9,#14b8a6) !important;
      color:#ffffff !important;
      border:none !important;
      border-radius:12px !important;
      padding:0.7rem 1rem !important;
      font-weight:600 !important;
      font-size:0.92rem !important;
      box-shadow:0 8px 20px -6px rgba(14,165,233,0.45) !important;
    }
    .login-hint { text-align:center; color:#64748b; font-size:0.78rem; margin-top:0.8rem; }
    .login-footer { text-align:center; color:#94a3b8; font-size:0.75rem; margin-top:1.4rem; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="login-wrap">
      <div class="login-brand">
        <svg xmlns="http://www.w3.org/2000/svg" width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>
        RetinaAI
      </div>
      <div class="login-sub">Sign in to access the dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    username = st.text_input("Username", placeholder="admin")
    password = st.text_input("Password", type="password", placeholder="••••••••")
    if st.button("Sign in", type="primary", use_container_width=True):
        if DEMO_USERS.get(username) == password:
            st.session_state["logged_in"] = True
            st.session_state["user"] = username
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.markdown('<div class="login-hint">Demo: <b>admin</b> / <b>retina123</b></div>', unsafe_allow_html=True)
    st.markdown('<div class="login-footer">© 2025 RetinaAI · AI-Based Diabetic Retinopathy Detection</div>', unsafe_allow_html=True)
    st.stop()
