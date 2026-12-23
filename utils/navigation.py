import streamlit as st

NAV_ITEMS = (
    ("app.py", "🏠", "Dashboard"),
    ("pages/1_Predict.py", "🔍", "Image Prediction"),
    ("pages/2_Analytics.py", "📊", "Analytics"),
    ("pages/3_Model_Info.py", "🧠", "Model Information"),
    ("pages/4_About.py", "ℹ️", "About Project"),
    ("pages/5_History.py", "🕘", "Prediction History"),
    ("pages/6_Patients.py", "👥", "Patients"),
)


def render_top_navigation(active_page: str) -> None:
    """Render an interactive floating white pill navbar with cyan active glow."""

    active_page_path = next(
        (page for page, _, label in NAV_ITEMS if label == active_page),
        "",
    )
    active_route = (
        active_page_path.rsplit("/", 1)[-1].split("_", 1)[-1].rsplit(".", 1)[0]
        if active_page_path != "app.py"
        else ""
    )

    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap');

          header[data-testid="stHeader"] { display: none !important; }

          /* ---------- Floating Navbar Container ---------- */
          .st-key-navbar {
            background: rgba(255, 255, 255, 0.88) !important;
            backdrop-filter: blur(16px) !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 18px !important;
            padding: 10px 12px !important;
            margin: 6px 0 24px 0 !important;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08) !important;
            position: relative !important;
            overflow: hidden !important;
          }

          /* Subtle animated gradient border glow */
          .st-key-navbar::before {
            content: "";
            position: absolute;
            inset: -1px;
            border-radius: 18px;
            padding: 1px;
            background: linear-gradient(
              120deg,
              rgba(2, 132, 199, 0.35),
              rgba(20, 184, 166, 0.25),
              rgba(14, 165, 233, 0.35)
            );
            -webkit-mask:
              linear-gradient(#000 0 0) content-box,
              linear-gradient(#000 0 0);
            -webkit-mask-composite: xor;
                    mask-composite: exclude;
            pointer-events: none;
            animation: navGlow 6s linear infinite;
          }

          @keyframes navGlow {
            0%   { filter: hue-rotate(0deg); }
            50%  { filter: hue-rotate(25deg); }
            100% { filter: hue-rotate(0deg); }
          }

          /* ---------- Base Nav Link Pill ---------- */
          .st-key-navbar a[data-testid="stPageLink-NavLink"] {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 6px !important;
            min-height: 44px !important;
            margin: 0 !important;
            padding: 0.55rem 0.7rem !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 12px !important;
            color: #334155 !important;
            background: #f8fafc !important;
            font-family: 'Inter', system-ui, sans-serif !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            text-decoration: none !important;
            transition:
              transform 0.18s ease,
              background 0.2s ease,
              color 0.2s ease,
              border-color 0.2s ease,
              box-shadow 0.2s ease !important;
          }

          .st-key-navbar a[data-testid="stPageLink-NavLink"] p {
            margin: 0 !important;
            font-weight: inherit !important;
          }

          /* ---------- Hover Lift + Glow ---------- */
          .st-key-navbar a[data-testid="stPageLink-NavLink"]:hover,
          .st-key-navbar a[data-testid="stPageLink-NavLink"]:focus-visible {
            color: #0369a1 !important;
            background: #e0f2fe !important;
            border-color: #7dd3fc !important;
            transform: translateY(-2px) scale(1.02) !important;
            box-shadow: 0 6px 16px rgba(14, 165, 233, 0.22) !important;
          }

          /* ---------- Active Pill ---------- */
          .st-key-navbar a[data-testid="stPageLink-NavLink"].nav-active-pill,
          .st-key-navbar div:has(.nav-active-marker) a[data-testid="stPageLink-NavLink"] {
            color: #ffffff !important;
            background: linear-gradient(135deg, #0284c7, #0ea5e9) !important;
            border-color: #0284c7 !important;
            box-shadow:
              0 6px 18px rgba(2, 132, 199, 0.38),
              inset 0 1px 0 rgba(255, 255, 255, 0.35) !important;
            transform: translateY(-1px) !important;
          }

          /* Active pill subtle pulsing dot */
          .st-key-navbar div:has(.nav-active-marker) a[data-testid="stPageLink-NavLink"]::after {
            content: "";
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #ffffff;
            margin-left: 6px;
            opacity: 0.9;
            animation: pulseDot 1.8s ease-in-out infinite;
          }

          @keyframes pulseDot {
            0%, 100% { transform: scale(1); opacity: 0.9; }
            50%      { transform: scale(1.4); opacity: 0.55; }
          }

          /* ---------- Responsive ---------- */
          @media (max-width: 960px) {
            .st-key-navbar { padding: 8px !important; }
            .st-key-navbar a[data-testid="stPageLink-NavLink"] {
              font-size: 0.78rem !important;
              padding: 0.45rem 0.5rem !important;
            }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="navbar"):
        columns = st.columns(len(NAV_ITEMS), gap="small")
        for column, (page, icon, label) in zip(columns, NAV_ITEMS):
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
