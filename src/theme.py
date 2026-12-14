"""
Futuristic dark-mode theme, CSS styling, and UI helper components for DATA VISION X.
"""

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-primary: #080B12;
    --bg-surface: #101827;
    --bg-card: rgba(16, 24, 39, 0.72);
    --neon-purple: #A855F7;
    --electric-blue: #3B82F6;
    --cyan-highlight: #22D3EE;
    --text-primary: #F8FAFC;
    --text-muted: #94A3B8;
    --border-glow: rgba(168, 85, 247, 0.28);
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

code, pre, .stCode {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Main container background with subtle radial gradients */
.stApp {
    background:
        radial-gradient(circle at 12% 15%, rgba(168, 85, 247, 0.10) 0%, transparent 38%),
        radial-gradient(circle at 88% 20%, rgba(59, 130, 246, 0.10) 0%, transparent 38%),
        radial-gradient(circle at 50% 85%, rgba(34, 211, 238, 0.06) 0%, transparent 45%),
        #080B12;
}

/* Hide default Streamlit header/footer clutter */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(8, 11, 18, 0.65);
    backdrop-filter: blur(10px);
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0C1220 0%, #080B12 100%);
    border-right: 1px solid rgba(168, 85, 247, 0.22);
}

section[data-testid="stSidebar"] .stRadio > label {
    font-weight: 600;
    color: #94A3B8;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    font-size: 0.75rem;
}

/* Glassmorphism Card */
.dvx-card {
    background: rgba(16, 24, 39, 0.72);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.dvx-card:hover {
    border-color: rgba(168, 85, 247, 0.45);
    box-shadow: 0 10px 36px rgba(168, 85, 247, 0.14);
}

/* Animated KPI Card */
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 14px rgba(168, 85, 247, 0.16); }
    50% { box-shadow: 0 0 24px rgba(34, 211, 238, 0.24); }
}

.dvx-kpi {
    background: linear-gradient(145deg, rgba(16, 24, 39, 0.88), rgba(12, 18, 32, 0.92));
    border: 1px solid rgba(168, 85, 247, 0.28);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    position: relative;
    overflow: hidden;
    animation: pulseGlow 4s ease-in-out infinite;
    transition: transform 0.25s ease, border-color 0.25s ease;
}

.dvx-kpi:hover {
    transform: translateY(-3px);
    border-color: #22D3EE;
}

.dvx-kpi::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #A855F7, #3B82F6, #22D3EE);
}

.dvx-kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    margin-bottom: 0.35rem;
}

.dvx-kpi-value {
    font-size: 1.85rem;
    font-weight: 800;
    background: linear-gradient(90deg, #F8FAFC, #22D3EE);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.15;
}

.dvx-kpi-sub {
    font-size: 0.76rem;
    color: #64748B;
    margin-top: 0.3rem;
}

/* Hero Banner */
.dvx-hero {
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.16) 0%, rgba(59, 130, 246, 0.12) 50%, rgba(34, 211, 238, 0.10) 100%);
    border: 1px solid rgba(168, 85, 247, 0.32);
    border-radius: 20px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}

.dvx-hero-title {
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #FFFFFF 0%, #A855F7 45%, #22D3EE 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}

.dvx-hero-subtitle {
    color: #CBD5E1;
    font-size: 0.98rem;
    margin-top: 0.45rem;
    margin-bottom: 0;
}

/* Badges */
.dvx-badge {
    display: inline-block;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    background: rgba(168, 85, 247, 0.18);
    color: #E9D5FF;
    border: 1px solid rgba(168, 85, 247, 0.4);
    margin-right: 0.4rem;
}

.dvx-badge-cyan {
    background: rgba(34, 211, 238, 0.14);
    color: #A5F3FC;
    border-color: rgba(34, 211, 238, 0.4);
}

.dvx-badge-blue {
    background: rgba(59, 130, 246, 0.16);
    color: #BFDBFE;
    border-color: rgba(59, 130, 246, 0.4);
}

/* Section Heading */
.dvx-section-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0.5rem 0 0.85rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #7C3AED, #3B82F6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.5rem 1.1rem;
    transition: all 0.2s ease;
    box-shadow: 0 4px 14px rgba(124, 58, 237, 0.3);
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(34, 211, 238, 0.35);
    background: linear-gradient(90deg, #A855F7, #22D3EE);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(16, 24, 39, 0.55);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(148, 163, 184, 0.12);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #94A3B8;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, rgba(168, 85, 247, 0.25), rgba(59, 130, 246, 0.25)) !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(168, 85, 247, 0.45);
}

/* DataFrames */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 12px;
    overflow: hidden;
}
</style>
"""


def inject_theme() -> None:
    """Inject the custom futuristic CSS into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_hero(title: str, subtitle: str, badges: list[str] | None = None) -> None:
    """Render a futuristic hero header banner."""
    badge_html = ""
    if badges:
        classes = ["dvx-badge", "dvx-badge dvx-badge-cyan", "dvx-badge dvx-badge-blue"]
        badge_html = "".join(
            f'<span class="{classes[i % len(classes)]}">{b}</span>'
            for i, b in enumerate(badges)
        )
        badge_html = f'<div style="margin-bottom: 0.6rem;">{badge_html}</div>'

    st.markdown(
        f"""
        <div class="dvx-hero">
            {badge_html}
            <h1 class="dvx-hero-title">{title}</h1>
            <p class="dvx-hero-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    """Render an animated futuristic KPI card."""
    st.markdown(
        f"""
        <div class="dvx-kpi">
            <div class="dvx-kpi-label">{label}</div>
            <div class="dvx-kpi-value">{value}</div>
            <div class="dvx-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_glass_card(title: str, body_html: str) -> None:
    """Render a glassmorphism info card."""
    st.markdown(
        f"""
        <div class="dvx-card">
            <div class="dvx-section-title">{title}</div>
            <div style="color: #CBD5E1; font-size: 0.93rem; line-height: 1.55;">
                {body_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
