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
        [data-testid="stPageLink-NavLink"] {
          margin: 0.2rem 0 1.2rem 0;
          border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    columns = st.columns(len(NAV_ITEMS))
    for column, (page, label) in zip(columns, NAV_ITEMS):
        with column:
            st.page_link(page, label=label)
