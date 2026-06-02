"""
Premium fintech theme system for SmartBudget AI (CSS only).

This module is intentionally UI-only:
- No database calls
- No Streamlit widget logic
- Pure CSS strings, injected via components.ui.apply_theme()
"""

from __future__ import annotations


def shared_css() -> str:
    # NOTE: Keep icon fonts isolated; do not globally override them.
    return r"""
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0');

*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp {
  overflow-x: hidden !important;
  max-width: 100vw !important;
}

/* Typography (avoid breaking Material Symbols ligatures) */
.stApp,
.stApp label,
.stApp p,
.stApp h1, .stApp h2, .stApp h3,
.stApp input:not(.material-symbols-rounded),
.stApp textarea,
.stApp button,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stMetric"],
.stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span:not(.material-symbols-rounded) {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Material symbols */
.material-symbols-rounded,
.material-icons,
[class*="material-symbols"],
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] span {
  font-family: 'Material Symbols Rounded', sans-serif !important;
  font-weight: normal !important;
  font-style: normal !important;
  line-height: 1 !important;
  -webkit-font-feature-settings: 'liga' !important;
  font-feature-settings: 'liga' !important;
  font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24 !important;
  -webkit-font-smoothing: antialiased;
}

/* App layout */
.block-container {
  padding: 1.35rem 1.6rem 2.75rem 1.6rem !important;
  max-width: 1360px !important;
  width: 100% !important;
}

[data-testid="column"] { min-width: 0 !important; }
[data-testid="stVerticalBlock"] { gap: 0.85rem !important; }

/* Hide default chrome */
footer, #MainMenu, [data-testid="stHeader"] {
  visibility: hidden !important;
  height: 0 !important;
  min-height: 0 !important;
}

/* Scrollbars */
*::-webkit-scrollbar { height: 10px; width: 10px; }
*::-webkit-scrollbar-thumb { border-radius: 999px; background: rgba(148,163,184,0.22); }
*::-webkit-scrollbar-track { background: rgba(15,23,42,0.0); }

/* Plotly containers */
[data-testid="stPlotlyChart"], [data-testid="stPlotlyChart"] > div,
.js-plotly-plot, .plotly { max-width: 100% !important; }

/* Dataframes / tables */
[data-testid="stDataFrame"], [data-testid="stTable"] { max-width: 100% !important; overflow-x: auto !important; }

/* Premium card primitives */
.sb-card {
  width: 100%;
  max-width: 100%;
  border-radius: 22px;
  overflow: hidden;
}

.sb-glass {
  border: 1px solid var(--glass-border);
  box-shadow: var(--card-shadow);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
}

.sb-glass:hover {
  transform: translateY(-3px);
  box-shadow: var(--card-shadow-hover);
  border-color: var(--glass-border-hover);
}

/* Headings */
.page-title { font-size: clamp(1.45rem, 2.7vw, 2.05rem); font-weight: 700; letter-spacing: -0.02em; margin: 0; }
.page-sub { font-size: 0.95rem; font-weight: 500; line-height: 1.55; margin: 0.45rem 0 0 0; }
.page-badge { display:inline-block; font-size:0.65rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; padding:0.42rem 0.9rem; border-radius:999px; }

/* Section header */
.section-header {
  display:flex; align-items:baseline; justify-content:space-between;
  flex-wrap:wrap; gap:0.6rem;
  margin: 2.1rem 0 1.05rem 0;
  padding-bottom: 0.7rem;
  border-bottom: 1px solid var(--border-subtle);
}
.section-title { font-size:0.72rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color: var(--text-secondary); }
.section-desc { font-size:0.82rem; font-weight:500; color: var(--text-muted); }

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
  border-radius: 14px !important;
  min-height: 44px !important;
  padding: 0.65rem 1.05rem !important;
  transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease !important;
}

.stButton > button:hover, .stFormSubmitButton > button:hover { transform: translateY(-2px); }

/* Inputs */
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
.stTextInput input, .stNumberInput input, .stTextArea textarea,
.stDateInput input, input[type="password"], input[type="email"], input[type="text"] {
  border-radius: 14px !important;
  min-height: 46px !important;
  padding: 0.7rem 0.95rem !important;
}

.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus,
.stDateInput input:focus, div[data-baseweb="input"] input:focus {
  outline: none !important;
  box-shadow: 0 0 0 4px var(--focus-ring) !important;
}

/* Sidebar nav */
section[data-testid="stSidebar"], [data-testid="stSidebar"] {
  overflow-x: hidden !important;
}

[data-testid="stSidebar"] [data-testid="stExpander"] {
  border-radius: 16px !important;
  border: 1px solid var(--glass-border) !important;
  box-shadow: 0 10px 26px rgba(0,0,0,0.10);
  overflow: hidden !important;
}

[data-testid="stSidebar"] [data-testid="stExpander"] details > summary {
  border-radius: 16px !important;
  padding: 0.6rem 0.75rem !important;
}

[data-testid="stSidebar"] .stButton > button {
  justify-content: flex-start !important;
  text-align: left !important;
  border-radius: 14px !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
  transform: translateX(3px);
}

/* Tables */
table { border-collapse: separate !important; border-spacing: 0 8px !important; }
"""


def dark_css() -> str:
    return r"""
:root{
  --bg: #0F172A;
  --bg-deep: #070b14;
  --surface: #1E293B;
  --card: rgba(255,255,255,0.06);
  --border-subtle: rgba(255,255,255,0.08);
  --glass-border: rgba(255,255,255,0.10);
  --glass-border-hover: rgba(255,255,255,0.16);
  --text: #F8FAFC;
  --text-secondary: #CBD5E1;
  --text-muted: #94A3B8;
  --accent: #00D09C;
  --accent-purple: #7C3AED;
  --accent-cyan: #38BDF8;
  --accent-orange: #F59E0B;
  --card-shadow: 0 10px 30px rgba(0,0,0,0.22);
  --card-shadow-hover: 0 18px 48px rgba(0,0,0,0.38);
  --focus-ring: rgba(0,208,156,0.32);
  --input-bg: rgba(30,41,59,0.85);
  --input-text: #F8FAFC;
  --input-border: rgba(148,163,184,0.28);
}

.stApp{
  background:
    radial-gradient(ellipse 80% 55% at 10% -10%, rgba(124,58,237,0.22), transparent 55%),
    radial-gradient(ellipse 70% 45% at 95% 5%, rgba(56,189,248,0.14), transparent 48%),
    radial-gradient(ellipse 55% 35% at 50% 110%, rgba(0,208,156,0.08), transparent 55%),
    linear-gradient(180deg, #0F172A 0%, #070b14 100%) !important;
  color: var(--text) !important;
}

/* Sidebar */
[data-testid="stSidebar"]{
  background:
    radial-gradient(ellipse 80% 70% at 50% 0%, rgba(0,208,156,0.08), transparent 55%),
    linear-gradient(180deg, #0F172A 0%, #1E293B 60%, #0F172A 100%) !important;
  border-right: 1px solid rgba(255,255,255,0.10) !important;
}

/* Premium panels/cards */
.hero-premium, .kpi-card, .panel-card, .copilot-panel, .command-center, .judge-bar, .exec-metric, .sidebar-profile-card, .sidebar-wallet{
  background: rgba(255,255,255,0.06);
}

.hero-premium{
  border: 1px solid rgba(0,208,156,0.22);
  box-shadow: 0 22px 58px rgba(0,0,0,0.40), 0 0 80px rgba(124,58,237,0.10);
}

.page-badge{
  background: rgba(0,208,156,0.14);
  border: 1px solid rgba(0,208,156,0.28);
  color: var(--accent);
}

/* Widgets */
div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"]>div{
  background: var(--input-bg) !important;
  border: 1px solid var(--input-border) !important;
  border-radius: 14px !important;
}
input, textarea, select{
  color: var(--input-text) !important;
  -webkit-text-fill-color: var(--input-text) !important;
}
input::placeholder, textarea::placeholder{ color: rgba(148,163,184,0.9) !important; opacity: 1 !important; }

/* Primary buttons */
.stFormSubmitButton > button, .stButton > button[kind="primary"]{
  background: linear-gradient(135deg, rgba(0,208,156,0.95), rgba(56,189,248,0.85)) !important;
  color: #041b14 !important;
  border: none !important;
  box-shadow: 0 10px 26px rgba(0,208,156,0.22) !important;
}
.stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover{
  box-shadow: 0 14px 34px rgba(0,208,156,0.32) !important;
}

/* Secondary buttons */
.stButton > button[kind="secondary"]{
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.10) !important;
  color: var(--text) !important;
}

/* Expander text */
[data-testid="stExpander"] summary p{ color: var(--text-secondary) !important; font-weight: 650 !important; }

/* Dataframe text */
[data-testid="stDataFrame"] div { color: rgba(226,232,240,0.95) !important; }
"""


def light_css() -> str:
    return r"""
:root{
  --bg: #F1F5F9;
  --surface: #FFFFFF;
  --card: #FFFFFF;
  --border-subtle: #E2E8F0;
  --glass-border: rgba(15,23,42,0.10);
  --glass-border-hover: rgba(15,23,42,0.16);
  --text: #0F172A;
  --text-secondary: #475569;
  --text-muted: #64748B;
  --accent: #059669;
  --accent-purple: #7C3AED;
  --accent-cyan: #0284C7;
  --accent-orange: #F59E0B;
  --card-shadow: 0 10px 28px rgba(15,23,42,0.10);
  --card-shadow-hover: 0 16px 40px rgba(15,23,42,0.14);
  --focus-ring: rgba(5,150,105,0.26);
  --input-bg: #FFFFFF;
  --input-text: #0F172A;
  --input-border: #CBD5E1;
}

.stApp{
  background:
    radial-gradient(ellipse 70% 50% at 0% 0%, rgba(124,58,237,0.08), transparent 55%),
    radial-gradient(ellipse 60% 40% at 100% 0%, rgba(56,189,248,0.08), transparent 48%),
    linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%) !important;
  color: var(--text) !important;
}

[data-testid="stSidebar"]{
  background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
  border-right: 1px solid #E2E8F0 !important;
}

.page-badge{
  background: rgba(5,150,105,0.10);
  border: 1px solid rgba(5,150,105,0.20);
  color: var(--accent);
}

div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"]>div{
  background: #FFFFFF !important;
  border: 1px solid #CBD5E1 !important;
  border-radius: 14px !important;
}
input, textarea, select{
  color: #0F172A !important;
  -webkit-text-fill-color: #0F172A !important;
}
input::placeholder, textarea::placeholder{ color: #64748B !important; opacity: 1 !important; }

.stFormSubmitButton > button, .stButton > button[kind="primary"]{
  background: linear-gradient(135deg, rgba(5,150,105,0.92), rgba(124,58,237,0.75)) !important;
  color: #FFFFFF !important;
  border: none !important;
  box-shadow: 0 12px 30px rgba(5,150,105,0.18) !important;
}

.stButton > button[kind="secondary"]{
  background: #FFFFFF !important;
  border: 1px solid #E2E8F0 !important;
  color: #0F172A !important;
}

[data-testid="stExpander"] summary p{ color: #475569 !important; font-weight: 650 !important; }
"""


def build_css(theme: str) -> str:
    css = shared_css()
    css += dark_css() if theme == "dark" else light_css()
    return css

