import textwrap
import streamlit as st

from auth import require_login
require_login()

st.set_page_config(
    page_title="RetinaAI | About Project",
    page_icon=":material/info:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────
# SHARED LIGHT GLASS UI
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap');

:root {
  --surface: rgba(255,255,255,0.78);
  --surface-solid: #ffffff;
  --border: rgba(15,23,42,0.08);
  --text: #0f172a;
  --text-muted: #64748b;
  --accent: #0ea5e9;
  --accent-soft: rgba(14,165,233,0.10);
  --accent2: #14b8a6;
  --radius-lg: 20px;
  --shadow: 0 8px 30px rgba(15,23,42,0.06);
  --shadow-hover: 0 14px 40px rgba(14,165,233,0.12);
}

.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(14,165,233,0.08), transparent 60%),
    radial-gradient(900px 500px at 90% 0%, rgba(20,184,166,0.07), transparent 55%),
    #f6f9fc !important;
  color: var(--text) !important;
  font-family: 'Inter', sans-serif;
}
.stApp * { color: var(--text); }
.block-container {
  padding-top: 1rem !important;
  padding-bottom: 2rem !important;
  max-width: 1280px !important;
}
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }

/* SIDEBAR */
[data-testid="stSidebar"] {
  background: rgba(255,255,255,0.92) !important;
  backdrop-filter: blur(18px);
  border-right: 1px solid var(--border);
  display: block !important;
  visibility: visible !important;
  min-width: 260px !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] a {
  color: var(--text) !important;
  border-radius: 10px;
  transition: all 0.18s ease;
  font-weight: 500;
  padding: 0.4rem 0.6rem;
}
[data-testid="stSidebar"] a:hover,
[data-testid="stSidebar"] a[aria-current="page"] {
  background: var(--accent-soft) !important;
  color: var(--accent) !important;
  border-left: 3px solid var(--accent);
}
.sb-brand { display:flex; align-items:center; gap:10px; font-size:1.4rem; font-weight:700; letter-spacing:-0.02em; }
.sb-brand svg { color: var(--accent); }
.sb-sub { font-size:0.78rem; color: var(--text-muted); font-weight:400; padding-left: 34px; }

/* TOP HEADER */
.topbar {
  display:flex; align-items:center; justify-content:space-between;
  background: var(--surface);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 0.8rem 1.4rem;
  margin-bottom: 0.8rem;
  box-shadow: var(--shadow);
}
.topbar-left { display:flex; align-items:center; gap:0.7rem; font-weight:700; font-size:1.1rem; }
.topbar-left .badge {
  font-size:0.62rem; font-weight:700; letter-spacing:0.8px;
  background: var(--accent-soft); color: var(--accent);
  padding:0.25rem 0.7rem; border-radius:999px; text-transform:uppercase;
  border:1px solid rgba(14,165,233,0.2);
}
.topbar-right { display:flex; align-items:center; gap:1rem; font-size:0.82rem; color: var(--text-muted); font-weight:500; }
.topbar-right .chip {
  display:flex; align-items:center; gap:0.45rem;
  background: rgba(15,23,42,0.04);
  border: 1px solid var(--border);
  padding:0.35rem 0.8rem; border-radius:999px;
}
.status-dot {
  width:7px; height:7px; border-radius:50%;
  background:#10b981; box-shadow:0 0 0 3px rgba(16,185,129,0.18);
  display:inline-block; animation: pulseDot 2.2s infinite;
}
@keyframes pulseDot { 0%,100%{opacity:1;} 50%{opacity:0.45;} }

/* TOP NAVBAR */
.topnav {
  display:flex; align-items:center; gap:0.4rem;
  background: var(--surface);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 0.4rem 0.6rem;
  margin-bottom: 1.4rem;
  box-shadow: var(--shadow);
  flex-wrap: wrap;
}
.topnav a {
  display:inline-flex; align-items:center; gap:0.45rem;
  padding: 0.55rem 1rem;
  border-radius: 12px;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--text-muted) !important;
  text-decoration: none !important;
  transition: all 0.18s ease;
}
.topnav a:hover { background: var(--accent-soft); color: var(--accent) !important; }
.topnav a.active {
  background: var(--accent);
  color: #ffffff !important;
  box-shadow: 0 4px 12px rgba(14,165,233,0.3);
}
.topnav a svg { width:16px; height:16px; }

/* PAGE TITLE */
.page-title {
  font-size: 1.9rem; font-weight: 700; letter-spacing: -0.03em;
  display:flex; align-items:center; gap:0.6rem; margin-bottom: 0.2rem;
}
.page-sub { font-size: 0.95rem; color: var(--text-muted); margin-bottom: 1.4rem; }

/* CARDS */
.card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem;
  box-shadow: var(--shadow);
  margin-bottom: 1.2rem;
}
.card h3 {
  font-size: 1.05rem; font-weight: 600; margin-bottom: 0.9rem;
  display:flex; align-items:center; gap:0.55rem;
}
.card h3 svg { color: var(--accent); }
.card p { font-size: 0.92rem; color: var(--text-muted); line-height: 1.6; margin: 0; }

/* LIST ITEMS */
.list-item {
  display:flex; align-items:center; gap:0.6rem;
  padding: 0.55rem 0;
  font-size: 0.92rem; font-weight: 500;
  border-bottom: 1px solid var(--border);
}
.list-item:last-child { border-bottom: none; }
.list-item svg { color: var(--accent); flex-shrink: 0; }

/* TABLE */
.about-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
  margin-top: 0.4rem;
}
.about-table th {
  text-align: left;
  padding: 0.75rem 1rem;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: var(--text-muted);
  font-weight: 700;
  border-bottom: 1px solid var(--border);
}
.about-table td {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--border);
  font-weight: 500;
}
.about-table tr:last-child td { border-bottom: none; }
.about-table tr:hover td { background: rgba(14,165,233,0.04); }
.grade-badge {
  display:inline-flex; align-items:center; justify-content:center;
  width: 28px; height: 28px; border-radius: 8px;
  background: var(--accent-soft); color: var(--accent);
  font-weight: 700; font-size: 0.8rem;
}

/* FOOTER */
.footer-wrap {
  margin-top: 2.4rem; background: var(--surface); backdrop-filter: blur(16px);
  border: 1px solid var(--border); border-radius: 24px;
  padding: 1.6rem 2rem; box-shadow: var(--shadow);
}
.footer-grid {
  display:grid; grid-template-columns: 1.6fr 1fr 1fr 1fr;
  gap: 1.6rem; padding-bottom: 1.2rem; border-bottom: 1px solid var(--border);
}
.footer-brand { display:flex; align-items:center; gap:0.6rem; font-weight: 700; font-size: 1.05rem; }
.footer-brand svg { color: var(--accent); }
.footer-desc { font-size: 0.82rem; color: var(--text-muted); line-height: 1.55; max-width: 280px; }
.footer-col h4 { font-size: 0.72rem; text-transform: uppercase; color: var(--text-muted); margin-bottom: 0.7rem; }
.footer-col a { display:block; font-size: 0.84rem; color: var(--text); text-decoration: none; padding: 0.25rem 0; }
.footer-col a:hover { color: var(--accent); }
.footer-bottom { display:flex; justify-content:space-between; padding-top: 1rem; font-size: 0.78rem; color: var(--text-muted); }

@media (max-width: 700px) {
  .footer-grid { grid-template-columns: 1fr 1fr; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# ICONS
# ─────────────────────────────────────────────────────────────
ICONS = {
    "eye": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>',
    "layers": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>',
    "cpu": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>',
    "home": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
    "microscope": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg>',
    "bar_chart": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/></svg>',
    "brain": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/><path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/><path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/></svg>',
    "info": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
    "history": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>',
    "database": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/></svg>',
    "check": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
    "target": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "tag": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/></svg>',
}

def icon(name, size=20):
    svg = ICONS.get(name, "")
    return svg.replace('width="20"', f'width="{size}"').replace('height="20"', f'height="{size}"')

def html(s):
    st.markdown(textwrap.dedent(s).strip(), unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# HEADER + TOP NAVBAR
# ─────────────────────────────────────────────────────────────
html(f"""
<div class="topbar">
  <div class="topbar-left">{icon("eye", 22)} RetinaAI <span class="badge">About</span></div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>Model ready</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""")

html(f"""
<div class="topnav">
  <a href="/">{icon("home", 16)} Dashboard</a>
  <a href="/Predict">{icon("microscope", 16)} Image Prediction</a>
  <a href="/Analytics">{icon("bar_chart", 16)} Analytics</a>
  <a href="/Model_Info">{icon("brain", 16)} Model Information</a>
  <a href="/About" class="active">{icon("info", 16)} About Project</a>
  <a href="/History">{icon("history", 16)} Prediction History</a>
</div>
""")

# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    html(f"""
    <div class="sb-brand">{icon("eye", 26)} RetinaAI</div>
    <div class="sb-sub">AI-Powered Retinal Analysis</div>
    """)
    st.divider()
    st.page_link("app.py", label="Dashboard", icon=":material/home:")
    st.page_link("pages/1_Predict.py", label="Image Prediction", icon=":material/biotech:")
    st.page_link("pages/2_Analytics.py", label="Analytics", icon=":material/bar_chart:")
    st.page_link("pages/3_Model_Info.py", label="Model Information", icon=":material/psychology:")
    st.page_link("pages/4_About.py", label="About Project", icon=":material/info:")
    st.page_link("pages/5_History.py", label="Prediction History", icon=":material/history:")

# ─────────────────────────────────────────────────────────────
# PAGE CONTENT
# ─────────────────────────────────────────────────────────────
html(f'<div class="page-title">{icon("info", 28)} About RetinaAI</div>')
html('<div class="page-sub">AI-Based Diabetic Retinopathy Detection — academic research mini-project.</div>')

# Overview card
html(f"""
<div class="card">
  <h3>{icon("target", 18)} Overview</h3>
  <p>RetinaAI is an academic mini-project that uses deep learning to classify diabetic retinopathy from retinal fundus images.</p>
</div>
""")

# Datasets + Model in 2 columns
d1, d2 = st.columns(2)
with d1:
    html(f"""
    <div class="card">
      <h3>{icon("database", 18)} Datasets</h3>
      <div class="list-item">{icon("check", 16)} DDR Dataset</div>
      <div class="list-item">{icon("check", 16)} IDRiD Dataset</div>
    </div>
    """)
with d2:
    html(f"""
    <div class="card">
      <h3>{icon("cpu", 18)} Deep Learning Model</h3>
      <div class="list-item">{icon("check", 16)} EfficientNetB0</div>
      <div class="list-item">{icon("check", 16)} ImageNet pretrained weights</div>
      <div class="list-item">{icon("check", 16)} Transfer learning</div>
      <div class="list-item">{icon("check", 16)} Five-class classification</div>
    </div>
    """)

# Classification table
html(f"""
<div class="card">
  <h3>{icon("tag", 18)} Classification</h3>
  <table class="about-table">
    <thead>
      <tr><th>Grade</th><th>Category</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="grade-badge">0</span></td><td>No DR</td></tr>
      <tr><td><span class="grade-badge">1</span></td><td>Mild DR</td></tr>
      <tr><td><span class="grade-badge">2</span></td><td>Moderate DR</td></tr>
      <tr><td><span class="grade-badge">3</span></td><td>Severe DR</td></tr>
      <tr><td><span class="grade-badge">4</span></td><td>Proliferative DR</td></tr>
    </tbody>
  </table>
</div>
""")

# Objective card
html(f"""
<div class="card">
  <h3>{icon("target", 18)} Objective</h3>
  <p>To develop an AI-assisted research prototype for retinal image analysis.</p>
</div>
""")

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
html(f"""
<div class="footer-wrap">
  <div class="footer-grid">
    <div>
      <div class="footer-brand">{icon("eye", 20)} RetinaAI</div>
      <div class="footer-desc">AI-Based Diabetic Retinopathy Detection. Analyze retinal fundus images with a deep learning model built on EfficientNetB0.</div>
    </div>
    <div class="footer-col">
      <h4>Product</h4>
      <a href="/">Dashboard</a>
      <a href="/Predict">Image Prediction</a>
      <a href="/Analytics">Analytics</a>
    </div>
    <div class="footer-col">
      <h4>Resources</h4>
      <a href="/Model_Info">Model Information</a>
      <a href="/About">About Project</a>
      <a href="/History">Prediction History</a>
    </div>
    <div class="footer-col">
      <h4>Project</h4>
      <a href="#">Documentation</a>
      <a href="#">Source Code</a>
      <a href="#">Contact</a>
    </div>
  </div>
  <div class="footer-bottom">
    <div>© 2025 RetinaAI · AI-Based Diabetic Retinopathy Detection</div>
    <div>Built with Streamlit · EfficientNetB0</div>
  </div>
</div>
""")
