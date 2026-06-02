import streamlit as st

from utils.currency import fmt


def get_theme():
    user = st.session_state.get("user", {})
    return user.get("theme", "dark")


def _shared_css():
    return """
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0');

    *, *::before, *::after { box-sizing: border-box; }

    html, body, .stApp {
        overflow-x: hidden !important;
        max-width: 100vw !important;
    }

  /* App typography — do NOT apply to Material icon spans (shows "arrow_down" as text) */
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
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    /* Streamlit Material Symbols (expanders, selects, icons) */
    .material-symbols-rounded,
    .material-icons,
    [class*="material-symbols"],
    [data-testid="stIconMaterial"],
    [data-testid="stIconMaterial"] span {
        font-family: 'Material Symbols Rounded', sans-serif !important;
        font-weight: normal !important;
        font-style: normal !important;
        font-size: 1.25rem !important;
        line-height: 1 !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        display: inline-block !important;
        white-space: nowrap !important;
        word-wrap: normal !important;
        overflow-wrap: normal !important;
        width: 1.25em !important;
        height: 1.25em !important;
        flex-shrink: 0 !important;
        -webkit-font-feature-settings: 'liga' !important;
        font-feature-settings: 'liga' !important;
        font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24 !important;
        -webkit-font-smoothing: antialiased;
    }

    .block-container {
        padding: 1.25rem 1.5rem 2.5rem 1.5rem !important;
        max-width: 1320px !important;
        width: 100% !important;
    }

    [data-testid="column"] {
        min-width: 0 !important;
        overflow: hidden;
    }

    [data-testid="stVerticalBlock"] { gap: 0.75rem !important; }

    [data-testid="stPlotlyChart"], [data-testid="stPlotlyChart"] > div,
    .js-plotly-plot, .plotly { max-width: 100% !important; }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        max-width: 100% !important;
        overflow-x: auto !important;
    }

    footer, #MainMenu, [data-testid="stHeader"] {
        visibility: hidden !important;
        height: 0 !important;
        min-height: 0 !important;
    }

    /* ── Typography hierarchy ── */
    .page-title {
        font-size: clamp(1.4rem, 2.6vw, 1.95rem);
        font-weight: 700;
        line-height: 1.2;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .page-sub {
        font-size: 0.92rem;
        font-weight: 500;
        line-height: 1.55;
        margin: 0.4rem 0 0 0;
    }
    .page-badge {
        display: inline-block;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        padding: 0.4rem 0.85rem;
        border-radius: 100px;
        margin-bottom: 0.55rem;
    }

    /* ── Premium glass card system ── */
    .sb-card,
    .kpi-card,
    .panel-card,
    .copilot-panel,
    .command-center,
    .judge-bar,
    .hero-premium,
    .sidebar-profile-card,
    .sidebar-wallet {
        border: 1px solid var(--glass-border, rgba(255,255,255,0.08));
        box-shadow: var(--card-shadow, 0 10px 30px rgba(0,0,0,0.18));
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
    }

    .kpi-card:hover,
    .panel-card:hover,
    .copilot-panel:hover,
    .exec-metric:hover,
    .cmd-metric:hover {
        transform: translateY(-3px);
        box-shadow: var(--card-shadow-hover, 0 16px 40px rgba(0,0,0,0.28));
        border-color: var(--glass-border-hover, rgba(255,255,255,0.14));
    }

    .hero-premium:hover {
        box-shadow: var(--hero-shadow-hover, 0 24px 56px rgba(0,0,0,0.35));
        border-color: rgba(0,208,156,0.25);
    }

    /* ── Layout helpers ── */
    .sb-card {
        width: 100%;
        max-width: 100%;
        overflow: hidden;
        border-radius: 22px;
        margin-bottom: 1rem;
    }

    .sb-grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.65rem; }
    .sb-grid-cmd { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 0.75rem; }
    .sb-grid-exec { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; }

    .hero-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        flex-wrap: wrap;
        gap: 1.25rem;
        position: relative;
        z-index: 2;
    }

    .hero-left { flex: 1 1 240px; min-width: 0; }
    .hero-right {
        flex: 0 1 auto;
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 0.65rem;
        min-width: 0;
    }

    .hero-balance {
        font-size: clamp(1.75rem, 4.5vw, 2.75rem);
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -0.03em;
        margin: 0.25rem 0;
    }

    .hero-stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        gap: 1rem 1.5rem;
        margin-top: 1.5rem;
        position: relative;
        z-index: 2;
    }

    .hero-stat-item label {
        display: block;
        font-size: 0.65rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 0.3rem;
        color: var(--text-muted-strong, #94a3b8);
    }

    .hero-stat-item span { font-size: 0.95rem; font-weight: 700; color: var(--text, #f1f5f9); }

    .hero-premium {
        position: relative;
        border-radius: 24px;
        padding: 1.65rem 1.85rem;
        margin-bottom: 1.25rem;
        overflow: hidden;
    }

    .hero-premium::before {
        content: '';
        position: absolute;
        top: -40%;
        right: -10%;
        width: 55%;
        height: 120%;
        background: radial-gradient(circle, rgba(124,58,237,0.35) 0%, transparent 65%);
        pointer-events: none;
        z-index: 0;
    }

    .hero-premium::after {
        content: '';
        position: absolute;
        bottom: -30%;
        left: -5%;
        width: 45%;
        height: 80%;
        background: radial-gradient(circle, rgba(56,189,248,0.2) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
    }

    .hero-glow-ring {
        position: absolute;
        inset: 0;
        border-radius: 24px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.12);
        pointer-events: none;
        z-index: 1;
    }

    .health-box {
        border-radius: 16px;
        padding: 0.95rem 1.2rem;
        text-align: center;
        min-width: 100px;
        max-width: 140px;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    .health-box:hover {
        transform: scale(1.03);
    }

    .health-box-label {
        font-size: 0.62rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.2rem;
        color: var(--text-muted-strong, #94a3b8);
    }

    .health-box-value { font-size: 1.65rem; font-weight: 800; line-height: 1; }

    .section-header {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.65rem;
        border-bottom: 1px solid var(--border-subtle);
    }

    .section-title {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--text-secondary, #cbd5e1);
    }

    .section-desc {
        font-size: 0.8rem;
        font-weight: 500;
        color: var(--text-muted-strong, #94a3b8);
    }

    .judge-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.65rem;
        padding: 0.85rem 1.15rem;
        border-radius: 18px;
        margin-bottom: 1.25rem;
    }

    .series-badge {
        display: inline-flex;
        align-items: center;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 0.35rem 0.75rem;
        border-radius: 100px;
        white-space: nowrap;
    }

    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        font-size: 0.72rem;
        font-weight: 600;
        white-space: nowrap;
    }

    .live-dot {
        width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
    }

    .growth-badge {
        display: inline-block;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.2rem 0.55rem;
        border-radius: 6px;
        line-height: 1.3;
    }

    .growth-up {
        background: rgba(0,208,156,0.15);
        color: var(--accent, #00D09C);
        border: 1px solid rgba(0,208,156,0.25);
    }
    .growth-down {
        background: rgba(248,113,113,0.12);
        color: #F87171;
        border: 1px solid rgba(248,113,113,0.2);
    }

    /* ── KPI ── */
    .kpi-card {
        width: 100%;
        min-height: 138px;
        padding: 1.35rem 1.4rem;
        border-radius: 20px;
        overflow: hidden;
        position: relative;
    }

    .kpi-card::before{
        content:'';
        position:absolute;
        inset:-2px;
        background: var(--accent-grad-soft);
        opacity: 0.95;
        filter: blur(10px);
        transform: translate3d(0,0,0);
        pointer-events:none;
    }

    .kpi-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--accent-grad);
        opacity: 0.85;
        border-radius: 20px 20px 0 0;
    }

    .kpi-icon {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        margin-bottom: 0.85rem;
        border: 1px solid rgba(255,255,255,0.06);
    }

    .kpi-label {
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 0.3rem;
        line-height: 1.3;
    }

    .kpi-value {
        font-size: clamp(1.2rem, 2.4vw, 1.75rem);
        font-weight: 800;
        line-height: 1.2;
        letter-spacing: -0.02em;
    }

    .kpi-trend { font-size: 0.72rem; font-weight: 600; margin-top: 0.4rem; line-height: 1.3; }

    /* ── Panels ── */
    .panel-card {
        width: 100%;
        max-width: 100%;
        padding: 1.35rem 1.45rem;
        border-radius: 20px;
        margin-bottom: 0.85rem;
        overflow: hidden;
    }

    .panel-title {
        font-size: 0.88rem;
        font-weight: 700;
        margin-bottom: 0.85rem;
        line-height: 1.4;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .panel-title::before {
        content: '';
        width: 3px; height: 14px; border-radius: 2px; flex-shrink: 0;
    }

    /* ── Copilot ── */
    .copilot-panel {
        width: 100%;
        padding: 1.45rem 1.5rem;
        border-radius: 22px;
        overflow: hidden;
    }
    .copilot-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 1rem; flex-wrap: wrap; }
    .copilot-avatar {
        width: 40px; height: 40px; border-radius: 11px; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.1rem; font-weight: 800;
    }
    .copilot-title { font-size: 0.95rem; font-weight: 700; line-height: 1.3; }
    .copilot-sub { font-size: 0.72rem; line-height: 1.4; margin-top: 0.1rem; }
    .copilot-item {
        padding: 0.85rem 1rem;
        border-radius: 14px;
        margin-bottom: 0.55rem;
        transition: border-color 0.2s ease, background 0.2s ease;
    }

    .copilot-item:hover {
        border-color: rgba(0,208,156,0.2) !important;
    }

    .copilot-item-label {
        font-size: 0.65rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.35rem;
        line-height: 1.3;
    }

    .copilot-item-value {
        font-size: 0.88rem;
        font-weight: 500;
        line-height: 1.55;
    }

    /* ── Command center (AI neural aesthetic) ── */
    .command-center {
        width: 100%;
        padding: 1.65rem 1.75rem;
        border-radius: 24px;
        margin: 1.15rem 0;
        overflow: hidden;
        position: relative;
    }

    .command-center::before {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 24px;
        padding: 1px;
        background: linear-gradient(135deg, rgba(0,208,156,0.5), rgba(124,58,237,0.4), rgba(56,189,248,0.35));
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }

    .command-center::after {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 60%;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0,208,156,0.6), transparent);
        pointer-events: none;
    }
    .command-head { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.75rem; margin-bottom: 1.25rem; }
    .command-title { font-size: clamp(0.95rem, 2vw, 1.1rem); font-weight: 800; line-height: 1.3; }
    .command-sub { font-size: 0.76rem; line-height: 1.45; margin-top: 0.2rem; }

    .cmd-metric {
        padding: 1rem 0.75rem;
        border-radius: 16px;
        text-align: center;
        min-width: 0;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    .cmd-metric-highlight {
        box-shadow: 0 12px 28px rgba(0,208,156,0.12);
        border-color: rgba(0,208,156,0.22) !important;
    }
    .cmd-metric-val { font-size: clamp(1.1rem, 2.5vw, 1.65rem); font-weight: 800; line-height: 1.2; word-break: break-word; }
    .cmd-metric-label {
        font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.05em; margin-top: 0.35rem; line-height: 1.3;
    }

    /* ── Timeline ── */
    .timeline-item {
        display: flex; align-items: flex-start; gap: 0.75rem;
        padding: 0.7rem 0; border-bottom: 1px solid var(--border-subtle);
    }
    .timeline-item:last-child { border-bottom: none; }
    .timeline-dot {
        width: 36px; height: 36px; border-radius: 10px; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center; font-size: 0.85rem;
    }
    .timeline-body { flex: 1; min-width: 0; }
    .timeline-title { font-size: 0.86rem; font-weight: 600; line-height: 1.35; }
    .timeline-meta {
        font-size: 0.72rem;
        font-weight: 500;
        line-height: 1.45;
        margin-top: 0.2rem;
    }
    .timeline-amt { font-size: 0.88rem; font-weight: 700; flex-shrink: 0; text-align: right; max-width: 40%; line-height: 1.3; }

    /* ── Exec metrics ── */
    .exec-metric { padding: 1rem 0.75rem; border-radius: 16px; text-align: center; min-width: 0; }
    .exec-metric-val { font-size: clamp(1rem, 2vw, 1.3rem); font-weight: 800; line-height: 1.25; word-break: break-word; }
    .exec-metric-lbl {
        font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.06em; margin-top: 0.35rem; line-height: 1.3;
    }

    /* ── Insights ── */
    .insight-warn, .insight-ok, .insight-info {
        border-radius: 11px; padding: 0.8rem 1rem; margin: 0.4rem 0;
        font-size: 0.85rem; line-height: 1.55;
    }

    .rec-feed-item {
        display: flex; gap: 0.6rem; align-items: flex-start;
        padding: 0.7rem; border-radius: 10px; margin-bottom: 0.45rem;
    }

    .spacer-md { height: 1rem; }
    .spacer-lg { height: 1.75rem; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {
        overflow-x: hidden !important;
        overflow-y: auto !important;
    }

    /* Safety: force sidebar visible (prevents accidental collapse) */
    section[data-testid="stSidebar"]{
        min-width: 320px !important;
        width: 320px !important;
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        transform: none !important;
    }
    [data-testid="stSidebar"]{
        min-width: 320px !important;
        width: 320px !important;
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        transform: none !important;
    }
    [data-testid="stSidebarNav"]{ display: block !important; visibility: visible !important; opacity: 1 !important; }

    [data-testid="stSidebar"] > div:first-child { padding: 1rem 0.85rem 1.5rem 0.85rem !important; }

    /* Expander nav: proper chevron + no label/icon overlap */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        margin-bottom: 0.4rem !important;
        overflow: hidden !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] details > summary {
        display: flex !important;
        align-items: center !important;
        gap: 0.5rem !important;
        flex-wrap: nowrap !important;
        list-style: none !important;
        padding: 0.5rem 0.65rem !important;
        min-height: 2.5rem !important;
        overflow: hidden !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] details > summary::-webkit-details-marker,
    [data-testid="stSidebar"] [data-testid="stExpander"] details > summary::marker {
        display: none !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span:not(.material-symbols-rounded) {
        margin: 0 !important;
        flex: 1 1 auto !important;
        min-width: 0 !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        white-space: nowrap !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] .material-symbols-rounded {
        order: -1 !important;
        margin-right: 0.15rem !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        width: 100% !important;
        min-height: 44px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        border-radius: 12px !important;
        padding: 0.6rem 0.9rem !important;
        transition: transform 0.2s ease, background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        transform: translateX(3px);
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        box-shadow: 0 4px 16px rgba(0,208,156,0.2) !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] {
        border-radius: 14px !important;
        border: 1px solid var(--glass-border, rgba(255,255,255,0.06)) !important;
    }

    .sidebar-logout button {
        border: 1px solid rgba(248,113,113,0.25) !important;
    }

    .sidebar-logout button:hover {
        background: rgba(248,113,113,0.08) !important;
    }

    .sidebar-profile-card {
        padding: 1rem 1.05rem;
        border-radius: 20px;
        margin-bottom: 0.75rem;
    }

    .sidebar-avatar {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        font-weight: 800;
        margin-bottom: 0.65rem;
        box-shadow: 0 8px 20px rgba(0,208,156,0.25);
    }

    .sidebar-brand-text { font-size: 1.12rem; font-weight: 700; line-height: 1.3; }
    .sidebar-wallet {
        padding: 1rem 1.1rem;
        border-radius: 18px;
        margin: 0.65rem 0;
    }

    .sidebar-status-pill {
        font-size: 0.72rem;
        font-weight: 600;
        margin: 0.35rem 0 0.65rem;
        padding: 0.45rem 0.75rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid var(--glass-border, rgba(255,255,255,0.08));
    }
    .sidebar-wallet-label { font-size: 0.62rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; }
    .sidebar-wallet-value { font-size: clamp(1.1rem, 2.5vw, 1.35rem); font-weight: 800; margin: 0.3rem 0 0.55rem 0; line-height: 1.2; word-break: break-word; }
    .sidebar-wallet-footer { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.35rem; font-size: 0.72rem; padding-top: 0.55rem; border-top: 1px solid var(--border-subtle); }
    .sidebar-funding { font-size: 0.65rem; font-weight: 700; text-align: center; padding: 0.5rem 0.75rem; border-radius: 10px; margin: 0.45rem 0 0.65rem 0; line-height: 1.35; }

    /* ── Forms: labels, inputs, focus ── */
    .stTextInput label, .stNumberInput label, .stTextArea label,
    .stSelectbox label, .stDateInput label, .stCheckbox label,
    [data-testid="stWidgetLabel"] {
        font-size: 0.84rem !important;
        font-weight: 600 !important;
        line-height: 1.4 !important;
        margin-bottom: 0.35rem !important;
    }

    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea, div[data-baseweb="select"] > div {
        min-height: 44px !important;
        font-size: 0.95rem !important;
        line-height: 1.4 !important;
        border-radius: 10px !important;
        padding: 0.65rem 0.85rem !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }

    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus,
    .stDateInput input:focus, div[data-baseweb="input"] input:focus {
        outline: none !important;
        box-shadow: 0 0 0 3px var(--focus-ring) !important;
    }

    .stTextInput input::placeholder, .stTextArea textarea::placeholder,
    div[data-baseweb="input"] input::placeholder {
        opacity: 1 !important;
        font-size: 0.9rem !important;
    }

    .stFormSubmitButton > button, .stButton > button {
        min-height: 44px !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.15rem !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stMetric"] {
        padding: 0.85rem 1rem !important;
        border-radius: 14px !important;
        min-width: 0 !important;
    }

    div[data-testid="stMetric"] label {
        font-size: 0.68rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: clamp(1rem, 2vw, 1.35rem) !important;
        font-weight: 800 !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }

    [data-testid="stExpander"] { border-radius: 12px !important; }

    [data-testid="stExpander"] details > summary {
        display: flex !important;
        align-items: center !important;
        gap: 0.5rem !important;
    }

    [data-testid="stExpander"] details > summary::-webkit-details-marker,
    [data-testid="stExpander"] details > summary::marker {
        display: none !important;
    }

    /* Radio / option groups (e.g. theme) — prevent label collision */
    div[role="radiogroup"] label {
        display: flex !important;
        align-items: center !important;
        gap: 8px !important;
        margin-bottom: 6px !important;
    }

    /* ── Streamlit widgets: tabs, captions, chat, tables ── */
    .stTabs [data-baseweb="tab-list"] { gap: 0.5rem; background: transparent; }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.88rem !important; font-weight: 600 !important;
        padding: 0.5rem 1rem !important; border-radius: 8px !important;
    }

    .stCaption, [data-testid="stCaptionContainer"] {
        color: var(--text-muted-strong, #94a3b8) !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        line-height: 1.5 !important;
    }

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: var(--text-secondary, #cbd5e1);
        font-weight: 500;
        line-height: 1.6;
    }

    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        min-height: 44px !important; font-size: 0.95rem !important;
        border-radius: 10px !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.75rem !important;
        max-width: 100% !important;
    }

    [data-testid="stForm"] {
        border: none !important;
        padding: 0 !important;
    }

    /* Baseweb input wrappers — fix invisible/dark fields */
    div[data-baseweb="input"],
    div[data-baseweb="textarea"],
    div[data-baseweb="select"] > div {
        background-color: var(--input-bg) !important;
        border-color: var(--input-border) !important;
        border-radius: 10px !important;
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="base-input"] {
        background-color: transparent !important;
    }

    /* ── BaseWeb select / multiselect (Streamlit) — FIX invisible selected text ── */
    [data-baseweb="select"]{
        background: transparent !important;
    }
    /* Closed select control (selected value area) */
    [data-baseweb="select"] > div{
        background-color: var(--sb-select-bg) !important;
        border: 1px solid var(--sb-select-border) !important;
        border-radius: 12px !important;
    }
    /* Selected value / placeholder / typed input text */
    [data-baseweb="select"] input,
    [data-baseweb="select"] [role="combobox"],
    [data-baseweb="select"] [role="combobox"] *,
    [data-baseweb="select"] span{
        color: var(--sb-select-fg) !important;
        -webkit-text-fill-color: var(--sb-select-fg) !important;
        opacity: 1 !important;
        visibility: visible !important;
        text-shadow: none !important;
    }
    /* Multi-select tags/chips */
    [data-baseweb="tag"]{
        background-color: var(--sb-select-bg) !important;
        border: 1px solid var(--sb-select-border) !important;
        border-radius: 999px !important;
    }
    [data-baseweb="tag"] *{
        color: var(--sb-select-fg) !important;
        -webkit-text-fill-color: var(--sb-select-fg) !important;
        opacity: 1 !important;
        visibility: visible !important;
    }
    /* Dropdown popover should render above everything */
    div[data-baseweb="popover"]{ z-index: 9999 !important; }
    /* Dropdown menu surface + options */
    div[data-baseweb="popover"] [role="listbox"],
    div[data-baseweb="menu"]{
        background-color: var(--sb-select-menu-bg) !important;
        border: 1px solid var(--sb-select-border) !important;
        border-radius: 12px !important;
    }
    div[data-baseweb="menu"] *,
    div[data-baseweb="popover"] [role="listbox"] *{
        color: var(--sb-select-menu-fg) !important;
        -webkit-text-fill-color: var(--sb-select-menu-fg) !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    input, textarea, select {
        color: var(--input-text) !important;
        -webkit-text-fill-color: var(--input-text) !important;
    }

    input::placeholder, textarea::placeholder {
        color: var(--input-placeholder) !important;
        opacity: 1 !important;
    }

    input[type="password"] {
        color: var(--input-text) !important;
        -webkit-text-fill-color: var(--input-text) !important;
    }

    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus {
        -webkit-box-shadow: 0 0 0 1000px var(--input-bg) inset !important;
        -webkit-text-fill-color: var(--input-text) !important;
        caret-color: var(--input-text) !important;
    }

    @media (max-width: 992px) {
        .sb-grid-exec { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .sb-grid-cmd { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    @media (max-width: 768px) {
        .block-container { padding: 1rem 0.85rem 2rem 0.85rem !important; }
        .hero-right { align-items: flex-start; width: 100%; }
        .hero-top { flex-direction: column; }
        .timeline-amt { max-width: 100%; text-align: left; margin-top: 0.25rem; flex: 1 1 100%; }
        .timeline-item { flex-wrap: wrap; }
        .judge-bar { border-radius: 12px; flex-direction: column; align-items: flex-start; }
        .command-center { padding: 1.15rem 1.1rem; }
        .command-head { flex-direction: column; }
        .section-header { flex-direction: column; align-items: flex-start; gap: 0.25rem; }
        .sb-grid-2, .sb-grid-exec, .sb-grid-cmd { grid-template-columns: 1fr; }
        .hero-stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    @media (max-width: 480px) {
        .hero-stat-grid { grid-template-columns: 1fr; }
        .health-box { max-width: 100%; width: 100%; }
    }
    """


def _dark_css():
    return """
    :root {
        --bg: #0F172A;
        --bg-deep: #0a0f1a;
        --surface: #1E293B;
        --card: rgba(255,255,255,0.05);
        --card-solid: #1E293B;
        --border: rgba(255,255,255,0.08);
        --border-subtle: rgba(255,255,255,0.05);
        --glass-border: rgba(255,255,255,0.08);
        --glass-border-hover: rgba(255,255,255,0.14);
        --text: #F8FAFC;
        --text-secondary: #CBD5E1;
        --text-muted-strong: #94A3B8;
        --muted: #94A3B8;
        --accent: #00D09C;
        --accent-purple: #7C3AED;
        --accent-cyan: #38BDF8;
        --accent-grad: linear-gradient(135deg, rgba(0,208,156,0.95), rgba(56,189,248,0.9), rgba(124,58,237,0.85));
        --accent-grad-soft: linear-gradient(135deg, rgba(0,208,156,0.18), rgba(56,189,248,0.14), rgba(124,58,237,0.12));
        --accent-dim: rgba(0,208,156,0.14);
        --card-shadow: 0 10px 30px rgba(0,0,0,0.18);
        --card-shadow-hover: 0 16px 44px rgba(0,0,0,0.32);
        --hero-shadow-hover: 0 24px 56px rgba(0,208,156,0.12);
        --input-bg: #1E293B;
        --input-text: #F8FAFC;
        --input-border: #475569;
        --input-placeholder: #94A3B8;
        --label-color: #E2E8F0;
        --focus-ring: rgba(0,208,156,0.3);
        --sb-select-bg: #1E293B;
        --sb-select-fg: #F8FAFC;
        --sb-select-border: #475569;
        --sb-select-menu-bg: #0B1220;
        --sb-select-menu-fg: #F8FAFC;
    }

    .stApp {
        background:
            radial-gradient(ellipse 90% 55% at 10% -10%, rgba(124,58,237,0.18), transparent 50%),
            radial-gradient(ellipse 70% 45% at 95% 5%, rgba(56,189,248,0.1), transparent 45%),
            radial-gradient(ellipse 50% 30% at 50% 100%, rgba(0,208,156,0.06), transparent 50%),
            linear-gradient(180deg, #0F172A 0%, #0a0f1a 100%) !important;
        color: var(--text) !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 55%, #0F172A 100%) !important;
        border-right: 1px solid var(--border) !important;
        box-shadow: 4px 0 24px rgba(0,0,0,0.15);
    }

    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label { color: var(--text-secondary) !important; }

    .hero-premium {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 40%, #1a1040 75%, #0F172A 100%);
        border: 1px solid rgba(0,208,156,0.2);
        box-shadow: 0 20px 50px rgba(0,0,0,0.35), 0 0 60px rgba(124,58,237,0.08);
    }

    .hero-greeting {
        color: #94A3B8;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .hero-name {
        font-size: clamp(1.2rem, 2.5vw, 1.55rem);
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.5rem;
        line-height: 1.3;
    }
    .hero-balance {
        color: #FFFFFF;
        text-shadow: 0 0 40px rgba(0,208,156,0.35);
    }
    .hero-balance-sub {
        font-size: 0.8rem;
        font-weight: 500;
        color: #94A3B8;
        line-height: 1.45;
    }

    .health-box {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(0,208,156,0.25);
        box-shadow: 0 8px 24px rgba(0,208,156,0.12);
    }
    .health-box-label { color: #94A3B8; }
    .health-box-value { color: #00D09C; }

    .ai-status {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(0,208,156,0.12);
        border: 1px solid rgba(0,208,156,0.35);
        color: #00D09C;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.4rem 0.85rem;
        border-radius: 100px;
        white-space: nowrap;
        box-shadow: 0 0 20px rgba(0,208,156,0.15);
    }

    .live-dot { background: #00D09C; box-shadow: 0 0 10px rgba(0,208,156,0.7); }

    .page-badge {
        background: var(--accent-dim);
        color: #00D09C;
        border: 1px solid rgba(0,208,156,0.3);
    }
    .page-title { color: #F8FAFC; }
    .page-sub { color: #94A3B8; }

    .kpi-card {
        background: linear-gradient(165deg, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0.03) 100%);
    }
    .kpi-label { color: #94A3B8; }
    .kpi-value { color: #F8FAFC; }
    .trend-up { color: #00D09C; }
    .trend-down { color: #F87171; }
    .trend-neutral { color: #94A3B8; }

    .panel-card {
        background: linear-gradient(165deg, rgba(30,41,59,0.9) 0%, rgba(15,23,42,0.85) 100%);
    }
    .panel-title { color: #F8FAFC; font-weight: 700; }
    .panel-title::before { background: linear-gradient(180deg, #00D09C, #7C3AED); }

    .copilot-panel {
        background: linear-gradient(160deg, rgba(30,41,59,0.95), rgba(15,23,42,0.9));
        border: 1px solid rgba(0,208,156,0.2);
        box-shadow: 0 12px 36px rgba(0,0,0,0.22), 0 0 40px rgba(124,58,237,0.06);
    }
    .copilot-avatar {
        background: linear-gradient(135deg, #00D09C, #7C3AED);
        color: #0F172A;
        box-shadow: 0 6px 18px rgba(124,58,237,0.35);
    }
    .copilot-title { color: #F8FAFC; }
    .copilot-sub { color: #94A3B8; }
    .copilot-item {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
    }
    .copilot-item-label { color: #94A3B8; }
    .copilot-item-value { color: #E2E8F0; font-weight: 500; }

    .command-center {
        background: linear-gradient(145deg, #0F172A 0%, #1a1040 45%, #0F172A 100%);
        border: 1px solid rgba(124,58,237,0.25);
        box-shadow: 0 16px 48px rgba(0,0,0,0.3), 0 0 80px rgba(0,208,156,0.06);
    }
    .command-title {
        color: #FFFFFF;
        text-shadow: 0 0 24px rgba(56,189,248,0.25);
    }
    .command-sub { color: #94A3B8; }
    .cmd-metric {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
    }
    .cmd-metric-val { color: #F8FAFC; }
    .cmd-metric-label { color: #94A3B8; }

    .judge-bar {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
    }
    .series-badge {
        background: rgba(124,58,237,0.15);
        border: 1px solid rgba(124,58,237,0.35);
        color: #C4B5FD;
    }
    .live-pill { color: #00D09C; font-weight: 600; }
    .section-header { border-color: rgba(255,255,255,0.08); }
    .section-title { color: #CBD5E1; }
    .section-desc { color: #94A3B8; }

    .exec-metric {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
    }
    .exec-metric-val { color: #F8FAFC; }
    .exec-metric-lbl { color: #94A3B8; }

    .timeline-item { border-color: rgba(255,255,255,0.06); }
    .timeline-title { color: #F8FAFC; }
    .timeline-meta { color: #94A3B8; }
    .timeline-dot.income { background: rgba(0,208,156,0.15); border: 1px solid rgba(0,208,156,0.25); }
    .timeline-dot.expense { background: rgba(248,113,113,0.12); border: 1px solid rgba(248,113,113,0.2); }
    .timeline-amt.income { color: #00D09C; }
    .timeline-amt.expense { color: #F87171; }

    .insight-warn { background: rgba(248,113,113,0.1); border: 1px solid rgba(248,113,113,0.25); border-left: 3px solid #F87171; color: #FECACA; }
    .insight-ok { background: rgba(0,208,156,0.1); border: 1px solid rgba(0,208,156,0.25); border-left: 3px solid #00D09C; color: #A7F3D0; }
    .insight-info { background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); border-left: 3px solid #38BDF8; color: #BAE6FD; }

    .rec-feed-item {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
    }

    .sidebar-profile-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
    }
    .sidebar-avatar {
        background: linear-gradient(135deg, #00D09C, #7C3AED);
        color: #0F172A;
    }
    .sidebar-brand-text { color: #F8FAFC; }
    .sidebar-brand-text span { color: #00D09C; }
    .sidebar-wallet {
        background: linear-gradient(145deg, rgba(0,208,156,0.08), rgba(124,58,237,0.06));
        border: 1px solid rgba(0,208,156,0.2);
    }
    .sidebar-wallet-label { color: #94A3B8; }
    .sidebar-wallet-value { color: #00D09C; }
    .sidebar-wallet-footer { color: #94A3B8; border-color: rgba(255,255,255,0.08); }
    .sidebar-funding {
        background: rgba(251,191,36,0.1);
        border: 1px solid rgba(251,191,36,0.2);
        color: #FCD34D;
    }
    .sidebar-status-pill {
        background: rgba(255,255,255,0.04);
        color: #CBD5E1;
    }

    [data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background: transparent !important;
        color: #94A3B8 !important;
        border: 1px solid transparent !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: rgba(255,255,255,0.06) !important;
        color: #F8FAFC !important;
        border-color: rgba(255,255,255,0.08) !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, rgba(0,208,156,0.2), rgba(124,58,237,0.15)) !important;
        color: #00D09C !important;
        border: 1px solid rgba(0,208,156,0.35) !important;
        font-weight: 700 !important;
    }

    .stTextInput label, .stNumberInput label, .stTextArea label,
    .stSelectbox label, .stDateInput label, [data-testid="stWidgetLabel"] {
        color: var(--label-color) !important;
    }

    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, input[type="password"], input[type="text"], input[type="email"],
    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea,
    [data-testid="stChatInput"] textarea {
        background-color: var(--input-bg) !important;
        color: var(--input-text) !important;
        border: 1px solid var(--input-border) !important;
        -webkit-text-fill-color: var(--input-text) !important;
    }

    .stTextInput > div, .stNumberInput > div, .stTextArea > div {
        background: transparent !important;
    }

    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        color: var(--accent) !important;
        border-bottom-color: var(--accent) !important;
    }
    .stTabs [data-baseweb="tab"] { color: var(--text-secondary) !important; }

    .stFormSubmitButton > button, .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00A67E, #00D09C) !important;
        color: #042015 !important;
        border: none !important;
        box-shadow: 0 6px 20px rgba(0,208,156,0.25) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    .stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 28px rgba(0,208,156,0.35) !important;
    }
    .stButton > button[kind="secondary"] {
        background: rgba(255,255,255,0.05) !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background: rgba(255,255,255,0.08) !important;
        border-color: rgba(255,255,255,0.15) !important;
    }

    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12) !important;
    }
    div[data-testid="stMetric"] label { color: #94A3B8 !important; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #F8FAFC !important; }

    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        color: #F8FAFC !important;
        border-radius: 14px !important;
    }
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
        color: #CBD5E1 !important;
        font-weight: 600 !important;
    }

    .glass-gradient {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 22px !important;
    }

    [data-testid="stDataFrame"] div { color: #E2E8F0 !important; }

    .hero-stat-income { color: #00D09C !important; }
    .hero-stat-expense { color: #F87171 !important; }
    .growth-up { background: rgba(0,208,156,0.15); color: #00D09C; border: 1px solid rgba(0,208,156,0.25); }
    .growth-down { background: rgba(248,113,113,0.12); color: #F87171; border: 1px solid rgba(248,113,113,0.2); }
    """


def _light_css():
    return """
    :root {
        --bg: #F1F5F9;
        --surface: #FFFFFF;
        --card: #FFFFFF;
        --border: #E2E8F0;
        --border-subtle: #F1F5F9;
        --glass-border: rgba(15,23,42,0.08);
        --glass-border-hover: rgba(15,23,42,0.12);
        --text: #0F172A;
        --text-secondary: #475569;
        --text-muted-strong: #64748B;
        --muted: #64748B;
        --accent: #059669;
        --accent-purple: #7C3AED;
        --accent-cyan: #0284C7;
        --accent-grad: linear-gradient(135deg, rgba(5,150,105,0.95), rgba(2,132,199,0.9), rgba(124,58,237,0.8));
        --accent-grad-soft: linear-gradient(135deg, rgba(5,150,105,0.14), rgba(2,132,199,0.12), rgba(124,58,237,0.10));
        --accent-dim: rgba(5,150,105,0.1);
        --card-shadow: 0 10px 30px rgba(15,23,42,0.08);
        --card-shadow-hover: 0 16px 40px rgba(15,23,42,0.12);
        --hero-shadow-hover: 0 20px 48px rgba(37,99,235,0.15);
        --input-bg: #FFFFFF;
        --input-text: #0F172A;
        --input-border: #CBD5E1;
        --input-placeholder: #64748B;
        --label-color: #334155;
        --focus-ring: rgba(5,150,105,0.25);
        --sb-select-bg: #FFFFFF;
        --sb-select-fg: #0F172A;
        --sb-select-border: #CBD5E1;
        --sb-select-menu-bg: #FFFFFF;
        --sb-select-menu-fg: #0F172A;
    }

    .stApp {
        background:
            radial-gradient(ellipse 80% 50% at 0% 0%, rgba(124,58,237,0.06), transparent 50%),
            radial-gradient(ellipse 60% 40% at 100% 0%, rgba(56,189,248,0.06), transparent 45%),
            linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%) !important;
        color: var(--text) !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
        border-right: 1px solid #E2E8F0 !important;
        box-shadow: 4px 0 20px rgba(15,23,42,0.04);
    }

    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label { color: #475569 !important; }

    .hero-premium {
        background: linear-gradient(135deg, #1E3A5F 0%, #2563EB 50%, #7C3AED 100%);
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 20px 48px rgba(37,99,235,0.25);
    }

    .hero-greeting, .hero-balance-sub, .health-box-label { color: rgba(255,255,255,0.85); }
    .hero-name, .hero-balance, .command-title { color: #FFFFFF; }
    .hero-balance { text-shadow: 0 0 32px rgba(255,255,255,0.2); }
    .health-box {
        background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.25);
    }
    .health-box-value { color: #6EE7B7; }

    .ai-status {
        background: rgba(255,255,255,0.2);
        border: 1px solid rgba(255,255,255,0.35);
        color: #FFFFFF;
    }
    .live-pill { color: #059669; font-weight: 600; }
    .live-dot { background: #059669; }

    .page-badge { background: var(--accent-dim); color: #059669; border: 1px solid rgba(5,150,105,0.25); }
    .page-title, .kpi-value, .panel-title, .copilot-title { color: #0F172A; }
    .page-sub, .kpi-label, .copilot-sub, .section-desc, .cmd-metric-label { color: #64748B; }

    .kpi-card, .panel-card, .copilot-panel, .judge-bar, .exec-metric {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 10px 30px rgba(15,23,42,0.06) !important;
    }

    .command-center {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #312E81 100%) !important;
        border: 1px solid rgba(124,58,237,0.3) !important;
        box-shadow: 0 16px 48px rgba(15,23,42,0.15) !important;
    }
    .command-title { color: #FFFFFF !important; }
    .command-sub { color: #94A3B8 !important; }
    .cmd-metric {
        background: rgba(255,255,255,0.08) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
    }
    .cmd-metric-val { color: #FFFFFF !important; }
    .cmd-metric-label { color: #94A3B8 !important; }

    .copilot-panel {
        border: 1px solid rgba(5,150,105,0.2) !important;
        box-shadow: 0 12px 32px rgba(15,23,42,0.06) !important;
    }
    .copilot-item { background: #F8FAFC; border: 1px solid #E2E8F0; }
    .copilot-item-value { color: #334155; }
    .copilot-avatar { background: linear-gradient(135deg, #059669, #7C3AED); color: #fff; }

    .panel-title::before { background: linear-gradient(180deg, #059669, #7C3AED); }
    .section-title { color: #475569; }
    .section-header { border-color: #E2E8F0; }

    .series-badge { background: #FEF3C7; border: 1px solid #FCD34D; color: #92400E; }

    .timeline-title, .exec-metric-val { color: #0F172A; }
    .timeline-meta, .exec-metric-lbl { color: #64748B; }
    .timeline-amt.income { color: #059669; }
    .timeline-amt.expense { color: #DC2626; }

    .sidebar-profile-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
    }
    .sidebar-avatar { background: linear-gradient(135deg, #059669, #7C3AED); color: #fff; }
    .sidebar-brand-text { color: #0F172A; }
    .sidebar-brand-text span { color: #059669; }
    .sidebar-wallet {
        background: linear-gradient(145deg, #F0FDF4, #EFF6FF);
        border: 1px solid #BBF7D0;
    }
    .sidebar-wallet-value { color: #059669; }
    .sidebar-funding { background: #FFFBEB; border: 1px solid #FDE68A; color: #92400E; }
    .sidebar-status-pill { background: #F8FAFC; color: #475569; border-color: #E2E8F0; }

    [data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        color: #475569 !important;
        background: transparent !important;
        border: 1px solid transparent !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: #F1F5F9 !important;
        color: #0F172A !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, rgba(5,150,105,0.12), rgba(124,58,237,0.08)) !important;
        color: #059669 !important;
        border: 1px solid rgba(5,150,105,0.25) !important;
        font-weight: 700 !important;
    }

    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, input[type="password"], input[type="text"], input[type="email"],
    div[data-baseweb="input"] input, [data-testid="stChatInput"] textarea {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        -webkit-text-fill-color: #0f172a !important;
    }

    div[data-baseweb="input"], div[data-baseweb="textarea"] {
        background-color: #ffffff !important;
        border-color: #cbd5e1 !important;
    }

    input::placeholder, textarea::placeholder { color: #64748b !important; }

    .stTextInput label, .stNumberInput label, .stTextArea label,
    .stSelectbox label, [data-testid="stWidgetLabel"] { color: #334155 !important; }

    .stTabs [data-baseweb="tab"][aria-selected="true"] { color: #059669 !important; }
    .stTabs [data-baseweb="tab"] { color: #475569 !important; }

    .stFormSubmitButton > button, .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #047857, #059669) !important;
        color: #ffffff !important;
    }

    div[data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
    }
    div[data-testid="stMetric"] label { color: #64748b !important; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #0f172a !important; }

    [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
    }
    [data-testid="stExpander"] summary p { color: #475569 !important; }

    .insight-warn { color: #991B1B; }
    .insight-ok { color: #065F46; }
    .insight-info { color: #1E40AF; }

    .hero-stat-income { color: #059669 !important; }
    .hero-stat-expense { color: #DC2626 !important; }
    .growth-up { background: rgba(5,150,105,0.12); color: #059669; border: 1px solid rgba(5,150,105,0.2); }
    .growth-down { background: rgba(220,38,38,0.1); color: #DC2626; border: 1px solid rgba(220,38,38,0.15); }
    """


def apply_theme(theme="dark"):
    css = f"<style>{_shared_css()}"
    css += _dark_css() if theme == "dark" else _light_css()
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)


def dashboard_judge_bar(user_name=""):
    from datetime import datetime
    now = datetime.now().strftime("%b %d, %Y · %I:%M %p")
    st.markdown(
        f"""<div class="judge-bar sb-card">
        <div style="display:flex;align-items:center;gap:0.65rem;flex-wrap:wrap;min-width:0;">
        <span class="series-badge">✦ Series A · $10M Raised</span>
        <span class="live-pill"><span class="live-dot"></span> Live Intelligence</span>
        </div>
        <div style="font-size:0.72rem;color:var(--muted);white-space:nowrap;">{now}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def section_header(title, description=""):
    desc = f'<span class="section-desc">{description}</span>' if description else ""
    st.markdown(
        f'<div class="section-header"><span class="section-title">{title}</span>{desc}</div>',
        unsafe_allow_html=True,
    )


def executive_metrics(metrics):
    cells = ""
    for item in metrics:
        label, value = item[0], item[1]
        color = item[2] if len(item) > 2 else "var(--text)"
        cells += (
            f'<div class="exec-metric">'
            f'<div class="exec-metric-val" style="color:{color};">{value}</div>'
            f'<div class="exec-metric-lbl">{label}</div></div>'
        )
    st.markdown(f'<div class="sb-grid-exec">{cells}</div>', unsafe_allow_html=True)


def spacer(size="md"):
    st.markdown(f'<div class="spacer-{size}"></div>', unsafe_allow_html=True)


def page_header(badge, title, subtitle):
    st.markdown(
        f"""<div style="margin-bottom:1.25rem;">
        <div class="page-badge">{badge}</div>
        <p class="page-title">{title}</p>
        <p class="page-sub">{subtitle}</p></div>""",
        unsafe_allow_html=True,
    )


def kpi_card(label, value, icon="📊", trend=None, trend_dir="neutral", icon_bg="rgba(0,212,146,0.12)", delay=0):
    trend_html = ""
    if trend:
        arrow = "↑" if trend_dir == "up" else "↓" if trend_dir == "down" else "→"
        trend_html = f'<div class="kpi-trend trend-{trend_dir}">{arrow} {trend}</div>'
    st.markdown(
        f"""<div class="kpi-card sb-card">
        <div class="kpi-icon" style="background:{icon_bg};">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>{trend_html}</div>""",
        unsafe_allow_html=True,
    )


def metric_card(label, value, icon="📊", delta=None):
    kpi_card(label, value, icon, trend=delta, trend_dir="up" if delta and "+" in str(delta) else "neutral")


def hero_premium(name, balance, health_score, growth_pct, monthly_income, monthly_expense, savings_pct, currency):
    growth_cls = "growth-up" if growth_pct >= 0 else "growth-down"
    growth_arrow = "↑" if growth_pct >= 0 else "↓"
    first_name = name.split()[0] if name else "there"
    runway = "Strong" if savings_pct >= 15 else "Monitor" if savings_pct >= 0 else "Critical"
    st.markdown(
        f"""<div class="hero-premium sb-card">
        <div class="hero-glow-ring"></div>
        <div class="hero-top">
        <div class="hero-left">
        <div style="margin-bottom:0.65rem;"><span class="series-badge">Executive Overview</span></div>
        <div class="hero-greeting">Good to see you,</div>
        <div class="hero-name">{first_name}</div>
        <div class="hero-balance">{fmt(balance, currency)}</div>
        <div class="hero-balance-sub">Total portfolio balance</div>
        </div>
        <div class="hero-right">
        <div class="ai-status"><span class="live-dot"></span> AI Copilot Online</div>
        <div class="health-box">
        <div class="health-box-label">Health Score</div>
        <div class="health-box-value">{health_score}</div>
        </div></div></div>
        <div class="hero-stat-grid">
        <div class="hero-stat-item"><label>Monthly Growth</label>
        <span class="growth-badge {growth_cls}">{growth_arrow} {abs(growth_pct):.1f}%</span></div>
        <div class="hero-stat-item"><label>Income</label><span class="hero-stat-income">{fmt(monthly_income, currency)}</span></div>
        <div class="hero-stat-item"><label>Expenses</label><span class="hero-stat-expense">{fmt(monthly_expense, currency)}</span></div>
        <div class="hero-stat-item"><label>Savings Rate</label><span>{savings_pct:.1f}%</span></div>
        <div class="hero-stat-item"><label>Runway</label><span>{runway}</span></div>
        </div></div>""",
        unsafe_allow_html=True,
    )


def hero_card(balance, monthly_income, monthly_expense, savings_pct, currency):
    hero_premium("", balance, 0, 0, monthly_income, monthly_expense, savings_pct, currency)


def ai_copilot_panel(insights, currency):
    st.markdown(
        f"""<div class="copilot-panel sb-card">
        <div class="copilot-header">
        <div class="copilot-avatar">AI</div>
        <div style="min-width:0;flex:1;">
        <div class="copilot-title">AI Budget Coach</div>
        <div class="copilot-sub">Confidence {insights['confidence']}% · Real-time analysis</div>
        </div></div>
        <div class="copilot-item">
        <div class="copilot-item-label">Today's Insight</div>
        <div class="copilot-item-value">{insights['insight']}</div></div>
        <div class="copilot-item">
        <div class="copilot-item-label">Savings Opportunity</div>
        <div class="copilot-item-value">{insights['savings_text']}</div></div>
        <div class="sb-grid-2">
        <div class="copilot-item">
        <div class="copilot-item-label">Risk Level</div>
        <div class="copilot-item-value"><span class="series-badge" style="background:{insights['risk_color']}18;color:{insights['risk_color']};border-color:{insights['risk_color']}40;">{insights['risk']}</span></div></div>
        <div class="copilot-item">
        <div class="copilot-item-label">Financial Score</div>
        <div class="copilot-item-value" style="font-size:1.25rem;font-weight:800;color:var(--accent,#00D09C);">{insights['health_score']}<span style="font-size:0.8rem;color:var(--text-muted-strong,#94A3B8);">/100</span></div></div>
        </div>
        <div class="copilot-item">
        <div class="copilot-item-label">Predicted End-of-Month Balance</div>
        <div class="copilot-item-value" style="font-size:1.1rem;font-weight:800;">{fmt(insights['predicted_balance'], currency)}</div></div>
        </div>""",
        unsafe_allow_html=True,
    )


def command_center(insights, currency):
    st.markdown(
        f"""<div class="command-center sb-card">
        <div class="command-head">
        <div style="min-width:0;flex:1;">
        <div class="command-title">AI Financial Command Center</div>
        <div class="command-sub">Mission control · Real-time AI synthesis</div>
        </div>
        <span class="series-badge" style="background:rgba(124,58,237,0.2);border-color:rgba(124,58,237,0.4);color:#C4B5FD;">◈ Neural Finance OS</span></div>
        <div class="sb-grid-cmd">
        <div class="cmd-metric cmd-metric-highlight"><div class="cmd-metric-val" style="color:var(--accent,#00D09C);">{insights['health_score']}</div><div class="cmd-metric-label">Health Score</div></div>
        <div class="cmd-metric"><div class="cmd-metric-val" style="color:{insights['risk_color']};">{insights['risk']}</div><div class="cmd-metric-label">Spending Risk</div></div>
        <div class="cmd-metric"><div class="cmd-metric-val">{insights['goal_rate']:.0f}%</div><div class="cmd-metric-label">Goal Achievement</div></div>
        <div class="cmd-metric"><div class="cmd-metric-val">{insights['confidence']}%</div><div class="cmd-metric-label">AI Confidence</div></div>
        <div class="cmd-metric"><div class="cmd-metric-val" style="font-size:0.95rem;">{fmt(insights['predicted_balance'], currency)}</div><div class="cmd-metric-label">Predicted Balance</div></div>
        </div></div>""",
        unsafe_allow_html=True,
    )


def recommendation_feed(recommendations):
    st.markdown('<div class="panel-card sb-card"><div class="panel-title">Smart Recommendations</div>', unsafe_allow_html=True)
    for icon, text, kind in recommendations:
        cls = {"warn": "insight-warn", "ok": "insight-ok", "info": "insight-info"}.get(kind, "insight-info")
        st.markdown(
            f'<div class="rec-feed-item"><span style="flex-shrink:0;">{icon}</span>'
            f'<div class="{cls}" style="margin:0;border:none;padding:0;background:transparent;flex:1;min-width:0;">{text}</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


def transaction_timeline(transactions, currency):
    st.markdown('<div class="panel-card sb-card"><div class="panel-title">Recent Transactions</div>', unsafe_allow_html=True)
    if not transactions:
        st.caption("No transactions yet.")
    else:
        for t in transactions:
            is_inc = t["type"] == "Income"
            dot_cls = "income" if is_inc else "expense"
            sign = "+" if is_inc else "−"
            st.markdown(
                f"""<div class="timeline-item">
                <div class="timeline-dot {dot_cls}">{"+" if is_inc else "−"}</div>
                <div class="timeline-body">
                <div class="timeline-title">{t['description']}</div>
                <div class="timeline-meta">{t['type']} · {t['category']} · {t['date']}</div>
                </div>
                <div class="timeline-amt {dot_cls}">{sign}{fmt(t['amount'], currency)}</div>
                </div>""",
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)


def insight_box(text, kind="info"):
    cls = {"warn": "insight-warn", "ok": "insight-ok", "info": "insight-info"}.get(kind, "insight-info")
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def glass_panel(title):
    st.markdown(f'<div class="panel-card sb-card"><div class="panel-title">{title}</div>', unsafe_allow_html=True)


def close_panel():
    st.markdown("</div>", unsafe_allow_html=True)


def panel(title, content_fn):
    glass_panel(title)
    content_fn()
    close_panel()
