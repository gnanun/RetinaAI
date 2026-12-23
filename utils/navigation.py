import streamlit as st


NAV_ITEMS = (
    ("/", "Dashboard", '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>'),
    ("/1_Predict", "Image Prediction", '<path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/>'),
    ("/2_Analytics", "Analytics", '<path d="M3 3v18h18"/><path d="M8 15v-3"/><path d="M13 15V7"/><path d="M18 15v-5"/>'),
    ("/3_Model_Info", "Model Information", '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z"/><path d="M12 11v5"/><path d="M12 7h.01"/>'),
    ("/4_About", "About Project", '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>'),
    ("/5_History", "Prediction History", '<path d="M3 12a9 9 0 1 0 9-9 9 9 0 0 0-6.4 2.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/>'),
    ("/6_Patients", "Patients", '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9"/><path d="M16 3.1a4 4 0 0 1 0 7.8"/>'),
)


def render_top_navigation(active_page: str) -> None:
    links = []
    for href, label, icon_paths in NAV_ITEMS:
        active_attributes = (
            ' class="active" aria-current="page"'
            if label == active_page
            else ""
        )
        links.append(
            f'<a href="{href}" target="_self"{active_attributes}>'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{icon_paths}</svg> {label}</a>'
        )

    st.markdown(
        """
        <style>
        .topnav {
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 0.4rem;
          margin-bottom: 1.4rem;
          padding: 0.4rem 0.6rem;
          border: 1px solid rgba(15, 23, 42, 0.08);
          border-radius: 16px;
          background: rgba(255, 255, 255, 0.78);
          box-shadow: 0 8px 30px rgba(15, 23, 42, 0.06);
          backdrop-filter: blur(16px);
        }
        .topnav a {
          display: inline-flex;
          align-items: center;
          gap: 0.45rem;
          padding: 0.55rem 0.85rem;
          border-radius: 12px;
          color: #64748b !important;
          font-size: 0.84rem;
          font-weight: 600;
          text-decoration: none !important;
          white-space: nowrap;
          transition: background 0.18s ease, color 0.18s ease;
        }
        .topnav a:hover,
        .topnav a:focus-visible {
          background: rgba(14, 165, 233, 0.1);
          color: #0ea5e9 !important;
        }
        .topnav a.active {
          background: #0ea5e9;
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
          color: #fff !important;
        }
        .topnav a svg {
          width: 16px;
          height: 16px;
          flex: 0 0 16px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<nav class="topnav" aria-label="Primary navigation">{"".join(links)}</nav>',
        unsafe_allow_html=True,
    )
