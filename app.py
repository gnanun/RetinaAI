import streamlit as st

st.set_page_config(
    page_title="RetinaAI | Dashboard",
    page_icon=":material/visibility:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────
# GLOBAL STYLES — Light clinical theme + restrained glassmorphism
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap');

:root {
  --bg: #f6f9fc;
  --surface: rgba(255,255,255,0.78);
  --surface-solid: #ffffff;
  --border: rgba(15,23,42,0.08);
  --border-strong: rgba(15,23,42,0.14);
  --text: #0f172a;
  --text-muted: #64748b;
  --accent: #0ea5e9;
  --accent-soft: rgba(14,165,233,0.10);
  --accent2: #14b8a6;
  --radius-lg: 20px;
  --radius-md: 14px;
  --shadow: 0 8px 30px rgba(15,23,42,0.06);
  --shadow-hover: 0 14px 40px rgba(14,165,233,0.12);
}

/* Base */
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

/* Hide Streamlit chrome but KEEP sidebar toggle visible */
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }

/* Force sidebar visible & bright */
[data-testid="stSidebar"] {
  background: rgba(255,255,255,0.92) !important;
  backdrop-filter: blur(18px);
  border-right: 1px solid var(--border);
  display: block !important;
  visibility: visible !important;
  min-width: 260px !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] small { color: var(--text-muted) !important; }
[data-testid="stSidebar"] a {
  color: var(--text) !important;
  border-radius: 10px;
  transition: all 0.18s ease;
  font-weight: 500;
  padding: 0.4rem 0.6rem;
}
[data-testid="stSidebar"] a:hover {
  background: var(--accent-soft) !important;
  color: var(--accent) !important;
}
[data-testid="stSidebar"] a[aria-current="page"] {
  background: var(--accent-soft) !important;
  color: var(--accent) !important;
  border-left: 3px solid var(--accent);
}
[data-testid="stSidebar"] hr { border-color: var(--border); }

/* Sidebar brand */
.sb-brand {
  display:flex; align-items:center; gap:10px;
  font-size:1.4rem; font-weight:700; letter-spacing:-0.02em;
  color: var(--text);
  margin-bottom: 2px;
}
.sb-brand svg { color: var(--accent); }
.sb-sub {
  font-size:0.78rem; color: var(--text-muted); font-weight:400;
  padding-left: 34px; margin-bottom: 4px;
}

/* ───────── TOP HEADER ───────── */
.topbar {
  display:flex; align-items:center; justify-content:space-between;
  background: var(--surface);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 0.8rem 1.4rem;
  margin-bottom: 0.8rem;
  box-shadow: var(--shadow);
}
.topbar-left {
  display:flex; align-items:center; gap:0.7rem;
  font-weight:700; font-size:1.1rem; color: var(--text);
}
.topbar-left .badge {
  font-size:0.62rem; font-weight:700; letter-spacing:0.8px;
  background: var(--accent-soft);
  color: var(--accent);
  padding:0.25rem 0.7rem;
  border-radius: 999px;
  text-transform: uppercase;
  border: 1px solid rgba(14,165,233,0.2);
}
.topbar-right {
  display:flex; align-items:center; gap:1rem;
  font-size:0.82rem; color: var(--text-muted); font-weight:500;
}
.topbar-right .chip {
  display:flex; align-items:center; gap:0.45rem;
  background: rgba(15,23,42,0.04);
  border: 1px solid var(--border);
  padding:0.35rem 0.8rem;
  border-radius: 999px;
}
.status-dot {
  width:7px; height:7px; border-radius:50%;
  background:#10b981; box-shadow:0 0 0 3px rgba(16,185,129,0.18);
  display:inline-block;
  animation: pulseDot 2.2s infinite;
}
@keyframes pulseDot {
  0%,100% { opacity:1; }
  50% { opacity:0.45; }
}

/* ───────── TOP NAVBAR (always visible) ───────── */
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
.topnav a:hover {
  background: var(--accent-soft);
  color: var(--accent) !important;
}
.topnav a.active {
  background: var(--accent);
  color: #ffffff !important;
  box-shadow: 0 4px 12px rgba(14,165,233,0.3);
}
.topnav a svg { width:16px; height:16px; }

/* ───────── HERO ───────── */
.hero {
  position: relative;
  background: linear-gradient(120deg, #0ea5e9 0%, #14b8a6 100%);
  padding: 2.2rem 2.5rem;
  border-radius: 24px;
  color: #ffffff;
  margin-bottom: 1.6rem;
  overflow: hidden;
  box-shadow: 0 18px 40px -12px rgba(14,165,233,0.35);
  animation: fadeUp 0.5s ease;
}
.hero::before {
  content:"";
  position:absolute; inset:0;
  background: radial-gradient(600px 300px at 90% 10%, rgba(255,255,255,0.22), transparent 60%);
  pointer-events:none;
}
.hero h1 {
  font-size: 2.4rem; font-weight: 700; letter-spacing: -0.03em;
  margin: 0 0 0.35rem; color:#fff !important;
  display:flex; align-items:center; gap:0.7rem;
}
.hero h3 {
  font-weight: 500; font-size: 1.15rem;
  color: rgba(255,255,255,0.92) !important;
  margin: 0 0 0.7rem;
}
.hero p {
  color: rgba(255,255,255,0.88) !important;
  max-width: 70%; line-height: 1.6; font-size: 0.97rem;
  margin: 0;
}

/* ───────── SECTION TITLE ───────── */
.section-title {
  font-size: 1.15rem; font-weight: 700; color: var(--text);
  display:flex; align-items:center; gap:0.6rem;
  margin: 0.4rem 0 1rem;
  letter-spacing: -0.01em;
}
.section-title svg { color: var(--accent); }

/* ───────── METRIC CARDS ───────── */
.metric-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem 1.3rem;
  box-shadow: var(--shadow);
  transition: all 0.22s ease;
  height: 100%;
  animation: cardUp 0.45s ease backwards;
}
.metric-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-hover);
  border-color: rgba(14,165,233,0.28);
}
.metric-top {
  display:flex; align-items:center; justify-content:space-between;
  margin-bottom: 0.9rem;
}
.metric-icon {
  width: 38px; height: 38px; border-radius: 12px;
  background: var(--accent-soft);
  display:flex; align-items:center; justify-content:center;
  color: var(--accent);
}
.metric-label {
  font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.9px; color: var(--text-muted); font-weight: 600;
}
.metric-value {
  font-size: 2rem; font-weight: 700; color: var(--text);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}
.metric-sub {
  font-size: 0.78rem; color: var(--text-muted); margin-top: 0.2rem;
}

/* ───────── VIZ CARD ───────── */
.viz-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.4rem 1.5rem;
  box-shadow: var(--shadow);
  animation: cardUp 0.45s ease backwards;
}
.viz-head {
  display:flex; align-items:center; justify-content:space-between;
  margin-bottom: 1rem;
}
.viz-title {
  font-size: 0.85rem; font-weight: 600; color: var(--text);
  display:flex; align-items:center; gap:0.5rem;
}
.viz-title svg { color: var(--accent); }
.viz-note {
  font-size: 0.7rem; color: var(--text-muted);
  background: rgba(15,23,42,0.04);
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
}
.dist-row {
  display:flex; align-items:center; gap:0.8rem;
  margin-bottom: 0.7rem;
}
.dist-label {
  font-size: 0.78rem; color: var(--text-muted);
  width: 110px; flex-shrink: 0; font-weight: 500;
}
.dist-track {
  flex:1; height: 8px; border-radius: 999px;
  background: rgba(15,23,42,0.06);
  overflow: hidden;
}
.dist-fill {
  height: 100%; border-radius: 999px;
  background: linear-gradient(90deg, #0ea5e9, #14b8a6);
  transition: width 0.8s cubic-bezier(0.23,1,0.32,1);
}
.dist-val {
  font-size: 0.75rem; font-weight: 600; color: var(--text);
  width: 42px; text-align: right;
  font-variant-numeric: tabular-nums;
}

/* ───────── STEP CARDS ───────── */
.step-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem 1.4rem;
  transition: all 0.22s ease;
  height: 100%;
  animation: cardUp 0.45s ease backwards;
}
.step-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-hover);
  border-color: rgba(14,165,233,0.28);
}
.step-badge {
  display:inline-flex; align-items:center; justify-content:center;
  width: 42px; height: 42px; border-radius: 12px;
  background: linear-gradient(135deg, #0ea5e9, #14b8a6);
  color: #fff; font-weight: 700; font-size: 0.95rem;
  margin-bottom: 0.9rem;
  box-shadow: 0 6px 16px -4px rgba(14,165,233,0.4);
}
.step-title {
  font-size: 1rem; font-weight: 600; color: var(--text);
  margin-bottom: 0.35rem;
}
.step-text {
  font-size: 0.88rem; color: var(--text-muted);
  line-height: 1.5;
}

/* ───────── CATEGORY PILLS ───────── */
.pill-row {
  display:flex; flex-wrap:wrap; gap:0.7rem;
  margin-top: 0.2rem;
}
.pill {
  display:inline-flex; align-items:center; gap:0.55rem;
  background: var(--surface-solid);
  border: 1px solid var(--border);
  padding: 0.65rem 1.15rem;
  border-radius: 999px;
  font-size: 0.86rem; font-weight: 500; color: var(--text);
  box-shadow: 0 2px 8px rgba(15,23,42,0.04);
  transition: all 0.18s ease;
  cursor: default;
}
.pill:hover {
  border-color: rgba(14,165,233,0.4);
  background: var(--accent-soft);
  color: var(--accent);
  transform: translateY(-2px);
}
.pill .grade {
  font-size: 0.66rem; font-weight: 700;
  background: rgba(15,23,42,0.06);
  color: var(--text-muted);
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  letter-spacing: 0.3px;
}
.pill .dot {
  width:7px; height:7px; border-radius:50%;
}

/* ───────── FOOTER ───────── */
.footer-wrap {
  margin-top: 2.4rem;
  background: var(--surface);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 1.6rem 2rem;
  box-shadow: var(--shadow);
}
.footer-grid {
  display:grid;
  grid-template-columns: 1.6fr 1fr 1fr 1fr;
  gap: 1.6rem;
  padding-bottom: 1.2rem;
  border-bottom: 1px solid var(--border);
}
.footer-brand {
  display:flex; align-items:center; gap:0.6rem;
  font-weight: 700; font-size: 1.05rem; color: var(--text);
  margin-bottom: 0.5rem;
}
.footer-brand svg { color: var(--accent); }
.footer-desc {
  font-size: 0.82rem; color: var(--text-muted);
  line-height: 1.55; max-width: 280px;
}
.footer-col h4 {
  font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.9px; color: var(--text-muted);
  font-weight: 700; margin-bottom: 0.7rem;
}
.footer-col a {
  display:block; font-size: 0.84rem; color: var(--text);
  text-decoration: none; padding: 0.25rem 0;
  transition: color 0.15s;
  font-weight: 450;
}
.footer-col a:hover { color: var(--accent); }
.footer-bottom {
  display:flex; align-items:center; justify-content:space-between;
  padding-top: 1rem; font-size: 0.78rem; color: var(--text-muted);
}

/* ───────── ANIMATIONS ───────── */
@keyframes fadeUp {
  0% { opacity: 0; transform: translateY(16px); }
  100% { opacity: 1; transform: translateY(0); }
}
@keyframes cardUp {
  0% { opacity: 0; transform: translateY(12px); }
  100% { opacity: 1; transform: translateY(0); }
}

/* ───────── RESPONSIVE ───────── */
@media (max-width: 900px) {
  .hero p { max-width: 100%; }
  .topbar-right .chip:nth-child(2),
  .topbar-right .chip:nth-child(3) { display: none; }
  .footer-grid { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 600px) {
  .hero h1 { font-size: 1.8rem; }
  .hero { padding: 1.6rem 1.4rem; }
  .footer-grid { grid-template-columns: 1fr; }
  .footer-bottom { flex-direction: column; gap: 0.6rem; align-items: flex-start; }
  .topbar { flex-direction: column; gap: 0.6rem; align-items: flex-start; }
  .topnav { flex-direction: column; align-items: stretch; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# LUCIDE ICONS
# ─────────────────────────────────────────────────────────────
ICONS = {
    "eye": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>',
    "layers": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>',
    "target": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "cpu": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>',
    "chart": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "tag": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/></svg>',
    "activity": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "sparkles": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/></svg>',
    "home": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
    "microscope": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg>',
    "bar_chart": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/></svg>',
    "brain": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/><path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/><path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/><path d="M17.599 6.5a3 3 0 0 0 .399-1.375"/><path d="M6.003 5.125A3 3 0 0 0 6.401 6.5"/><path d="M3.477 10.896a4 4 0 0 1 .585-.396"/><path d="M19.938 10.5a4 4 0 0 1 .585.396"/><path d="M6 18a4 4 0 0 1-1.967-.516"/><path d="M19.967 17.484A4 4 0 0 1 18 18"/></svg>',
    "info": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
    "history": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>',
}

def icon(name, size=20):
    svg = ICONS.get(name, "")
    return svg.replace('width="20"', f'width="{size}"').replace('height="20"', f'height="{size}"')

# ─────────────────────────────────────────────────────────────
# TOP HEADER BAR
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="topbar">
  <div class="topbar-left">
    {icon("eye", 22)}
    RetinaAI
    <span class="badge">Dashboard</span>
  </div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>Model ready</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# TOP NAVBAR — ALWAYS VISIBLE
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="topnav">
  <a href="/" class="active">{icon("home", 16)} Dashboard</a>
  <a href="/Predict">{icon("microscope", 16)} Image Prediction</a>
  <a href="/Analytics">{icon("bar_chart", 16)} Analytics</a>
  <a href="/Model_Info">{icon("brain", 16)} Model Information</a>
  <a href="/About">{icon("info", 16)} About Project</a>
  <a href="/History">{icon("history", 16)} Prediction History</a>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SIDEBAR NAVIGATION (kept expanded & visible)
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div class="sb-brand">{icon("eye", 26)} RetinaAI</div>
    <div class="sb-sub">AI-Powered Retinal Analysis</div>
    """, unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py", label="Dashboard", icon=":material/home:")
    st.page_link("pages/1_Predict.py", label="Image Prediction", icon=":material/biotech:")
    st.page_link("pages/2_Analytics.py", label="Analytics", icon=":material/bar_chart:")
    st.page_link("pages/3_Model_Info.py", label="Model Information", icon=":material/psychology:")
    st.page_link("pages/4_About.py", label="About Project", icon=":material/info:")
    st.page_link("pages/5_History.py", label="Prediction History", icon=":material/history:")

# ─────────────────────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <h1>{icon("eye", 30)} Welcome to RetinaAI</h1>
  <h3>Diabetic Retinopathy Detection System</h3>
  <p>Analyze retinal fundus images using a deep learning model based on EfficientNetB0.</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# PROJECT OVERVIEW
# ─────────────────────────────────────────────────────────────
st.markdown(f'<div class="section-title">{icon("chart", 20)} Project Overview</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="metric-card" style="animation-delay:0.05s;">
      <div class="metric-top"><div class="metric-icon">{icon("layers", 19)}</div></div>
      <div class="metric-label">Classification Grades</div>
      <div class="metric-value">5</div>
      <div class="metric-sub">No DR → Proliferative DR</div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="metric-card" style="animation-delay:0.15s;">
      <div class="metric-top"><div class="metric-icon">{icon("target", 19)}</div></div>
      <div class="metric-label">Test Accuracy</div>
      <div class="metric-value">56.29<span style="font-size:1.1rem;font-weight:600;color:#64748b;">%</span></div>
      <div class="metric-sub">On held-out test set</div>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="metric-card" style="animation-delay:0.25s;">
      <div class="metric-top"><div class="metric-icon">{icon("cpu", 19)}</div></div>
      <div class="metric-label">Architecture</div>
      <div class="metric-value" style="font-size:1.5rem;">EfficientNetB0</div>
      <div class="metric-sub">Transfer learning</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# CLASS DISTRIBUTION
# ─────────────────────────────────────────────────────────────
st.markdown(f'<div class="section-title" style="margin-top:1.6rem;">{icon("activity", 20)} Class Distribution</div>', unsafe_allow_html=True)
dist_data = [
    ("No DR", 40, "#0ea5e9"),
    ("Mild DR", 12, "#38bdf8"),
    ("Moderate DR", 26, "#14b8a6"),
    ("Severe DR", 14, "#22c55e"),
    ("Proliferative DR", 8, "#f59e0b"),
]
dist_html = '<div class="viz-card">'
dist_html += '<div class="viz-head"><div class="viz-title">' + icon("chart", 16) + 'Sample distribution across grades</div><div class="viz-note">Illustrative</div></div>'
for label, val, color in dist_data:
    dist_html += f"""
    <div class="dist-row">
      <div class="dist-label">{label}</div>
      <div class="dist-track"><div class="dist-fill" style="width:{val}%;background:{color};"></div></div>
      <div class="dist-val">{val}%</div>
    </div>
    """
dist_html += '</div>'
st.markdown(dist_html, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# HOW IT WORKS
# ─────────────────────────────────────────────────────────────
st.markdown(f'<div class="section-title" style="margin-top:1.6rem;">{icon("sparkles", 20)} How RetinaAI Works</div>', unsafe_allow_html=True)
s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(f"""
    <div class="step-card" style="animation-delay:0.05s;">
      <div class="step-badge">01</div>
      <div class="step-title">Upload Image</div>
      <div class="step-text">Upload a retinal fundus image from your device.</div>
    </div>
    """, unsafe_allow_html=True)
with s2:
    st.markdown(f"""
    <div class="step-card" style="animation-delay:0.15s;">
      <div class="step-badge">02</div>
      <div class="step-title">AI Analysis</div>
      <div class="step-text">The trained model analyzes the image and extracts features.</div>
    </div>
    """, unsafe_allow_html=True)
with s3:
    st.markdown(f"""
    <div class="step-card" style="animation-delay:0.25s;">
      <div class="step-badge">03</div>
      <div class="step-title">View Results</div>
      <div class="step-text">See the predicted grade and class probabilities.</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# CLASSIFICATION CATEGORIES
# ─────────────────────────────────────────────────────────────
st.markdown(f'<div class="section-title" style="margin-top:1.6rem;">{icon("tag", 20)} Classification Categories</div>', unsafe_allow_html=True)
pill_data = [
    ("No DR", 0, "#10b981"),
    ("Mild DR", 1, "#38bdf8"),
    ("Moderate DR", 2, "#0ea5e9"),
    ("Severe DR", 3, "#f59e0b"),
    ("Proliferative DR", 4, "#ef4444"),
]
pills_html = '<div class="pill-row">'
for name, grade, color in pill_data:
    pills_html += f'<span class="pill"><span class="dot" style="background:{color};"></span>{name}<span class="grade">Grade {grade}</span></span>'
pills_html += '</div>'
st.markdown(pills_html, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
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
""", unsafe_allow_html=True)
