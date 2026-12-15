import streamlit as st

def require_login():
    # Auto-login instantly on first call, no UI, no wait
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = True
        st.session_state["user"] = "admin"
    elif not st.session_state.get("logged_in", False):
        st.session_state["logged_in"] = True
        st.session_state["user"] = "admin"

def logout():
    st.session_state["logged_in"] = False
    st.session_state["user"] = ""
    st.rerun()
