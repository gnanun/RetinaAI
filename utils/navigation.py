import streamlit as st

NAV_ITEMS = (
    ("app.py", "🧭", "Dashboard", "System overview"),
    ("pages/1_Predict.py", "🔬", "Image Prediction", "Run AI analysis"),
    ("pages/2_Analytics.py", "📈", "Analytics", "Model insights"),
    ("pages/3_Model_Info.py", "🧠", "Model Information", "Architecture details"),
    ("pages/4_About.py", "✨", "About Project", "Documentation"),
    ("pages/5_History.py", "🕘", "Prediction History", "Past results"),
    ("pages/6_Patients.py", "👥", "Patients", "Patient records"),
)


def render_top_navigation(active_page: str) -> None:
    """Render a premium floating pill navbar with gradient glow and active indicator."""

    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap');

          header[data-testid="stHeader"] { display: none !important; }

          /* ---------- Navbar Shell ---------- */
          .st-key-navbar {
            position: relative !important;
            background: linear-gradient(
              180deg,
              rgba(255, 255, 255, 0.96),
              rgba(248, 250, 252, 0.92)
            ) !important;
            backdrop-filter: blur(20px) saturate(160%) !important;
            border: 1px solid rgba(226, 232, 240, 0.9) !important;
            border-radius: 20px !important;
            padding: 10px 12px !important;
            margin: 8px 0 26px 0 !important;
            box-shadow:
              0 14px 40px rgba(15, 23, 42, 0.08),
              0 2px 6px rgba(15, 23, 42, 0.04),
              inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
          }

          /* Top highlight line */
          .st-key-navbar::before {
            content: "";
            position: absolute;
            top: 0;
            left: 12%;
            right: 12%;
            height: 1px;
            background: linear-gradient(
              90deg,
              transparent,
              rgba(14, 165, 233, 0.55),
              rgba(20, 184, 166, 0.55),
              transparent
            );
            pointer-events: none;
          }

          /* ---------- Base Nav Link ---------- */
          .st-key-navbar a[data-testid="stPageLink-NavLink"] {
            position: relative !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 8px !important;
            min-height: 46px !important;
            margin: 0 !important;
            padding: 0.55rem 0.85rem !important;
            border: 1px solid transparent !important;
            border-radius: 13px !important;
            color: #475569 !important;
            background: transparent !important;
            font-family: 'Inter', system-ui, sans-serif !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
            letter-spacing: -0.01em !important;
            text-decoration: none !important;
            transition:
              transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1),
              background 0.2s ease,
              color 0.2s ease,
              border-color 0.2s ease,
              box-shadow 0.25s ease !important;
            overflow: hidden !important;
          }

          .st-key-navbar a[data-testid="stPageLink-NavLink"] p {
            margin: 0 !important;
            font-weight: inherit !important;
          }

          /* Shimmer sweep on hover */
          .st-key-navbar a[data-testid="stPageLink-NavLink"]::before {
            content: "";
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(
              90deg,
              transparent,
              rgba(14, 165, 233, 0.12),
              transparent
            );
            transition: left 0.6s ease;
            pointer-events: none;
          }

          .st-key-navbar a[data-testid="stPageLink-NavLink"]:hover::before {
            left: 100%;
          }

          /* ---------- Hover ---------- */
          .st-key-navbar a[data-testid="stPageLink-NavLink"]:hover,
          .st-key-navbar a[data-testid="stPageLink-NavLink"]:focus-visible {
            color: #0369a1 !important;
            background: linear-gradient(
              135deg,
              rgba(224, 242, 254, 0.95),
              rgba(240, 249, 255, 0.95)
            ) !important;
            border-color: rgba(125, 211, 252, 0.9) !important;
            transform: translateY(-2px) !important;
            box-shadow:
              0 8px 20px rgba(14, 165, 233, 0.18),
              inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
          }

          /* ---------- Active ---------- */
          .st-key-navbar div:has(.nav-active-marker) a[data-testid="stPageLink-NavLink"],
          .st-key-navbar a[data-testid="stPageLink-NavLink"].nav-active-pill {
            color: #ffffff !important;
            background: linear-gradient(
              135deg,
              #0284c7 0%,
              #0ea5e9 50%,
              #14b8a6 100%
            ) !important;
            border-color: rgba(2, 132, 199, 0.9) !important;
            box-shadow:
              0 10px 24px rgba(2, 132, 199, 0.38),
              0 2px 6px rgba(2, 132, 199, 0.25),
              inset 0 1px 0 rgba(255, 255, 255, 0.4),
              inset 0 -1px 0 rgba(0, 0, 0, 0.08) !important;
            transform: translateY(-1px) !important;
          }

          /* Active bottom indicator glow */
          .st-key-navbar div:has(.nav-active-marker) a[data-testid="stPageLink-NavLink"]::after {
            content: "";
            position: absolute;
            bottom: 0;
            left: 20%;
            right: 20%;
            height: 2px;
            border-radius: 2px;
            background: rgba(255, 255, 255, 0.85);
            box-shadow: 0 0 8px rgba(255, 255, 255, 0.9);
            animation: activeSweep 2.4s ease-in-out infinite;
          }

          @keyframes activeSweep {
            0%, 100% { left: 20%; right: 20%; opacity: 0.9; }
            50%      { left: 35%; right: 35%; opacity: 0.5; }
          }

          /* ---------- Responsive ---------- */
          @media (max-width: 1024px) {
            .st-key-navbar { padding: 8px !important; border-radius: 16px !important; }
            .st-key-navbar a[data-testid="stPageLink-NavLink"] {
              font-size: 0.78rem !important;
              padding: 0.45rem 0.5rem !important;
              min-height: 42px !important;
              gap: 4px !important;
            }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="navbar"):
        columns = st.columns(len(NAV_ITEMS), gap="small")
        for column, (page, icon, label, _hint) in zip(columns, NAV_ITEMS):
            with column:
                is_active = label == active_page
                if is_active:
                    st.markdown(
                        '<div class="nav-active-marker"></div>',
                        unsafe_allow_html=True,
                    )
                st.page_link(
                    page,
                    label=f"{icon} {label}",
                    use_container_width=True,
                )
