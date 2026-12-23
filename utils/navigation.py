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
    st.markdown(
        """
        <style>
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.retina-nav-marker) {
          border: 1px solid rgba(15, 23, 42, 0.08) !important;
          border-radius: 16px !important;
          background: rgba(255, 255, 255, 0.78) !important;
          box-shadow: 0 8px 30px rgba(15, 23, 42, 0.06) !important;
          backdrop-filter: blur(16px);
          padding: 0.45rem !important;
        }
        [data-testid="stPageLink-NavLink"] {
          display: flex !important;
          align-items: center !important;
          justify-content: center !important;
          min-height: 42px !important;
          margin: 0 !important;
          padding: 0.55rem 0.75rem !important;
          border-radius: 12px !important;
          color: #64748b !important;
          background: transparent !important;
          font-size: 0.84rem !important;
          font-weight: 700 !important;
          text-decoration: none !important;
          transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease;
        }
        [data-testid="stPageLink-NavLink"]:hover,
        [data-testid="stPageLink-NavLink"]:focus-visible {
          color: #0284c7 !important;
          background: rgba(14, 165, 233, 0.12) !important;
        }
        [data-testid="stPageLink-NavLink"][aria-current="page"] {
          color: #ffffff !important;
          background: #0ea5e9 !important;
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.30) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.markdown('<span class="retina-nav-marker"></span>', unsafe_allow_html=True)
        columns = st.columns(len(NAV_ITEMS), gap="small")
        for column, (page, label) in zip(columns, NAV_ITEMS):
            with column:
                st.page_link(
                    page,
                    label=label,
                    use_container_width=True,
                )
