
"""Shared EquipEase UI components and light SaaS styling."""

import html

import streamlit as st


def inject_custom_css() -> None:
    """Apply the EquipEase theme and load the icon font."""

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,400,0,0');

        :root {
            --background: #F5F7FB;
            --surface: #FFFFFF;
            --text: #172033;
            --muted: #64748B;
            --border: #E5EAF2;
            --primary: #4F46E5;
            --primary-hover: #4338CA;
            --primary-light: #EEF2FF;
        }

        /* Base layout */

        html, body {
            font-family: 'Inter', sans-serif;
        }

        .stApp,
        [data-testid="stAppViewContainer"] {
            background: var(--background);
            color: var(--text);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 1500px;
            padding: 2rem 2.5rem 3rem;
        }

        /* Typography */

        h1, h2, h3, h4 {
            color: var(--text) !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 700 !important;
            line-height: 1.3 !important;
        }

        p, label {
            font-family: 'Inter', sans-serif;
        }

        /* Material Symbols icon font */

        .material-symbols-rounded {
            font-family: 'Material Symbols Rounded' !important;
            font-weight: normal;
            font-style: normal;
            font-size: 24px;
            line-height: 1;
            letter-spacing: normal;
            text-transform: none;
            display: inline-block;
            white-space: nowrap;
            word-wrap: normal;
            direction: ltr;
            font-feature-settings: 'liga';
            -webkit-font-feature-settings: 'liga';
            -webkit-font-smoothing: antialiased;
            font-variation-settings:
                'FILL' 0,
                'wght' 400,
                'GRAD' 0,
                'opsz' 24;
            flex-shrink: 0;
        }

        /* Sidebar */

        section[data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid var(--border);
        }

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] label p {
            color: #334155;
        }

        section[data-testid="stSidebar"] [role="radiogroup"] {
            gap: 0.45rem;
        }

        section[data-testid="stSidebar"] [role="radiogroup"] label {
            padding: 0.55rem 0.7rem;
            border-radius: 9px;
        }

        section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: var(--primary-light);
        }

        /* Branding */

        .ee-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 0.6rem 0 1.7rem;
            min-width: 0;
        }

        .ee-brand-icon {
            width: 43px;
            height: 43px;
            min-width: 43px;
            border-radius: 12px;
            background: var(--primary-light);
            color: var(--primary);
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .ee-brand-name {
            color: var(--text);
            font-size: 1.3rem;
            font-weight: 800;
            line-height: 1.3;
        }

        .ee-brand-subtitle {
            color: var(--muted);
            font-size: 0.75rem;
            line-height: 1.4;
        }

        /* Page header */

        .ee-page-header {
            margin-bottom: 1.7rem;
            width: 100%;
        }

        .ee-page-title-row {
            display: flex;
            align-items: center;
            gap: 13px;
            min-width: 0;
        }

        .ee-page-icon {
            width: 46px;
            height: 46px;
            min-width: 46px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: var(--primary-light);
            color: var(--primary);
            border-radius: 12px;
        }

        .ee-page-icon .material-symbols-rounded {
            font-size: 25px;
        }

        .ee-page-title {
            font-family: 'Inter', sans-serif;
            font-size: 1.8rem;
            font-weight: 800;
            line-height: 1.3;
            color: var(--text);
            margin: 0;
            overflow-wrap: anywhere;
        }

        .ee-page-subtitle {
            color: var(--muted);
            font-size: 0.91rem;
            line-height: 1.6;
            margin: 0.55rem 0 0;
        }

        /* General cards */

        .ee-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 13px;
            padding: 1.2rem;
            box-shadow: 0 2px 7px rgba(15, 23, 42, 0.035);
            margin-bottom: 0.8rem;
            min-width: 0;
        }

        /* KPI cards */

        .ee-kpi-label {
            display: flex;
            align-items: flex-start;
            gap: 10px;
            color: var(--muted);
            font-size: 0.76rem;
            font-weight: 700;
            line-height: 1.5;
            text-transform: uppercase;
            margin-bottom: 0.8rem;
            min-width: 0;
        }

        .ee-kpi-label-text {
            display: block;
            min-width: 0;
            overflow-wrap: anywhere;
        }

        .ee-kpi-icon {
            color: var(--primary);
            font-size: 22px;
        }

        .ee-kpi-value {
            font-size: 2rem;
            font-weight: 800;
            color: var(--text);
            line-height: 1.25;
            overflow-wrap: anywhere;
        }

        /* Charts */

        [data-testid="stVegaLiteChart"],
        [data-testid="stArrowVegaLiteChart"],
        [data-testid="stPlotlyChart"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 0.55rem;
            max-width: 100%;
            overflow: hidden;
        }

        /* Dataframes */

        [data-testid="stDataFrame"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 11px;
            overflow: hidden;
            max-width: 100%;
        }

        /* Buttons */

        .stButton > button,
        .stFormSubmitButton > button {
            border-radius: 9px;
            font-weight: 600;
            min-height: 40px;
            font-family: 'Inter', sans-serif;
            transition: background 0.2s ease;
        }

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background: var(--primary);
            border-color: var(--primary);
            color: #FFFFFF;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {
            background: var(--primary-hover);
            border-color: var(--primary-hover);
        }

        /* Input fields */

        .stTextInput input,
        .stTextArea textarea,
        .stDateInput input,
        .stTimeInput input,
        .stSelectbox div[data-baseweb="select"] > div {
            border-radius: 8px;
            background: #FFFFFF;
            color: var(--text);
        }

        /* Tabs */

        .stTabs [data-baseweb="tab"] {
            font-weight: 600;
        }

        .stTabs [aria-selected="true"] {
            color: var(--primary);
        }

        /* Status badges */

        .ee-badge {
            display: inline-block;
            padding: 0.27rem 0.7rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: capitalize;
            white-space: nowrap;
        }

        .ee-badge-available,
        .ee-badge-confirmed {
            background: #DCFCE7;
            color: #166534;
        }

        .ee-badge-maintenance {
            background: #FEF3C7;
            color: #92400E;
        }

        .ee-badge-retired,
        .ee-badge-cancelled {
            background: #FEE2E2;
            color: #991B1B;
        }

        .ee-badge-category {
            background: #EEF2FF;
            color: #4338CA;
        }

        /* Chat messages */

        [data-testid="stChatMessage"] {
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 13px;
            padding: 1rem;
            margin-bottom: 0.7rem;
        }

        [data-testid="stChatInput"] {
            border-radius: 12px;
        }

        /* Alerts and dividers */

        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        hr {
            border-color: var(--border);
        }

        /* Responsive layout */

        @media (max-width: 900px) {
            .block-container {
                padding: 1.5rem 1.2rem 2rem;
            }
        }

        @media (max-width: 600px) {
            .block-container {
                padding: 1rem 0.8rem 2rem;
            }

            .ee-page-title {
                font-size: 1.45rem;
            }

            .ee-page-icon {
                width: 40px;
                height: 40px;
                min-width: 40px;
            }

            .ee-kpi-value {
                font-size: 1.7rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(
    title: str,
    subtitle: str,
    icon: str = "dashboard",
) -> None:
    """Render a consistent application page header."""

    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    safe_icon = html.escape(str(icon))

    st.markdown(
        f"""
        <div class="ee-page-header">
            <div class="ee-page-title-row">
                <div class="ee-page-icon">
                    <span class="material-symbols-rounded">{safe_icon}</span>
                </div>
                <h1 class="ee-page-title">{safe_title}</h1>
            </div>
            <p class="ee-page-subtitle">{safe_subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: int | str,
    icon: str,
) -> None:
    """Render a dashboard KPI card."""

    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_icon = html.escape(str(icon))

    st.markdown(
        f"""
        <div class="ee-card">
            <div class="ee-kpi-label">
                <span class="material-symbols-rounded ee-kpi-icon">
                    {safe_icon}
                </span>
                <span class="ee-kpi-label-text">{safe_label}</span>
            </div>
            <div class="ee-kpi-value">{safe_value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge_html(status: str) -> str:
    """Generate a safe equipment or reservation status badge."""

    allowed_statuses = {
        "available",
        "maintenance",
        "retired",
        "confirmed",
        "cancelled",
    }

    clean = (status or "").strip().lower()

    if clean not in allowed_statuses:
        clean = "retired"

    return (
        f'<span class="ee-badge ee-badge-{clean}">'
        f'{html.escape(clean)}</span>'
    )
