import streamlit as st


NAV_ITEMS = (
    ("app.py", "Dashboard"),
    ("pages/1_Predict.py", "Image Prediction"),
    ("pages/2_Analytics.py", "Analytics"),
    ("pages/3_Model_Info.py", "Model Information"),
    ("pages/4_About.py", "About Project"),
    ("pages/5_History.py", "Prediction History"),
    ("pages/6_Patients.py", "Patients"),
)


def render_top_navigation(active_page: str) -> None:
    active_page_path = next(
        (page for page, label in NAV_ITEMS if label == active_page),
        "",
    )
    active_route = (
        active_page_path.rsplit("/", 1)[-1].split("_", 1)[-1].rsplit(".", 1)[0]
        if active_page_path != "app.py"
        else ""
    )
    active_selector = (
        f'body .stApp a[data-testid="stPageLink-NavLink"][href="{active_route}"]'
    )
    st.markdown(
        f"""
        <style>
        body .stApp [data-testid="stLayoutWrapper"]:has(.retina-nav-marker) {{
          border: 1px solid rgba(15, 23, 42, 0.12) !important;
          border-radius: 16px !important;
          background: #ffffff !important;
          box-shadow: 0 6px 22px rgba(15, 23, 42, 0.09) !important;
          backdrop-filter: blur(16px);
          padding: 0.35rem 0.45rem !important;
        }}
        body .stApp a[data-testid="stPageLink-NavLink"] {{
          display: flex !important;
          align-items: center !important;
          justify-content: center !important;
          min-height: 42px !important;
          margin: 0 !important;
          padding: 0.55rem 0.75rem !important;
          border: 1px solid #cbd5e1 !important;
          border-radius: 12px !important;
          color: #334155 !important;
          background: #f1f5f9 !important;
          font-size: 0.84rem !important;
          font-weight: 700 !important;
          text-decoration: none !important;
          transition: background 0.18s ease, color 0.18s ease,
            border-color 0.18s ease, box-shadow 0.18s ease !important;
        }}
        body .stApp a[data-testid="stPageLink-NavLink"]:hover,
        body .stApp a[data-testid="stPageLink-NavLink"]:focus-visible {{
          color: #075985 !important;
          border-color: #38bdf8 !important;
          background: #e0f2fe !important;
          box-shadow: 0 3px 9px rgba(14, 165, 233, 0.18) !important;
        }}
        {active_selector} {{
          color: #ffffff !important;
          background: #0ea5e9 !important;
          border-color: #0284c7 !important;
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.32) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container():
        st.markdown('<span class="retina-nav-marker"></span>', unsafe_allow_html=True)
        columns = st.columns(len(NAV_ITEMS), gap="small")
        for column, (page, label) in zip(columns, NAV_ITEMS):
            with column:
                st.page_link(
                    page,
                    label=label,
                    use_container_width=True,
                )
