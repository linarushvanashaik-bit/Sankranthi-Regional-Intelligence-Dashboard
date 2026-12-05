"""
Sankranthi Regional Intelligence Dashboard
Premium Streamlit BI interface for the project's existing JSON outputs.

Design principles:
- Reads the existing reports; does not call Gemini or modify analysis.
- Uses source-derived metrics only. Missing values are shown as "—".
- Keeps all six dashboard sections and report-download features.
- Compatible with Streamlit 1.68.0.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION AND EXISTING PROJECT FILE LOCATIONS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "final": BASE_DIR / "sankranthi_final_report.json",
    "sentiment": BASE_DIR / "sentiment_analysis.json",
    "business": BASE_DIR / "business_intelligence.json",
    "regional": BASE_DIR / "regional_intelligence.json",
    "coverage": BASE_DIR / "source_coverage.json",
    "evidence": BASE_DIR / "evaluated_evidence.json",
    "raw_evidence": BASE_DIR / "evidence.json",
}

NAV_ITEMS = [
    "Executive Overview",
    "Regional Intelligence",
    "Sentiment Radar",
    "Business Opportunities",
    "Evidence Explorer",
    "Strategy & Limitations",
]

COLORS = {
    "navy": "#0B1220",
    "navy_2": "#111C31",
    "panel": "#15233A",
    "panel_2": "#1B2B45",
    "saffron": "#F59E0B",
    "orange": "#F97316",
    "gold": "#FBBF24",
    "teal": "#2DD4BF",
    "blue": "#60A5FA",
    "purple": "#A78BFA",
    "pink": "#F472B6",
    "red": "#FB7185",
    "text": "#F5F7FB",
    "muted": "#AAB8CE",
    "grid": "rgba(180, 196, 220, 0.13)",
}

PALETTE = [
    COLORS["orange"],
    COLORS["gold"],
    COLORS["teal"],
    COLORS["blue"],
    COLORS["purple"],
    COLORS["pink"],
]

st.set_page_config(
    page_title="Sankranthi Regional Intelligence | 2027",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. DESIGN SYSTEM
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --bg: #0B1220;
        --panel: #15233A;
        --panel-soft: rgba(255,255,255,.055);
        --line: rgba(190,205,230,.14);
        --text: #F5F7FB;
        --muted: #AAB8CE;
        --saffron: #F59E0B;
        --orange: #F97316;
        --teal: #2DD4BF;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 5% 0%, rgba(249,115,22,.12), transparent 30%),
            radial-gradient(ellipse at 95% 8%, rgba(96,165,250,.11), transparent 28%),
            linear-gradient(145deg, #0B1220 0%, #101B2E 54%, #171B31 100%);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(11,18,32,.84);
        backdrop-filter: blur(14px);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101A2C 0%, #15233A 60%, #1B2138 100%);
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem;
    }

    [data-testid="stSidebar"] * {
        color: #E8EEF8;
    }

    h1, h2, h3, h4 {
        color: #F8FAFF !important;
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -.025em;
    }

    h1 { font-weight: 800 !important; }
    h2, h3 { font-weight: 700 !important; }

    p, li, label, [data-testid="stMarkdownContainer"] {
        color: #D5DEEC;
    }

    .block-container {
        max-width: 1540px;
        padding-top: 1.55rem;
        padding-bottom: 2.5rem;
    }

    /* Brand and page header */
    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 7px 2px 15px 2px;
    }

    .brand-mark {
        width: 43px;
        height: 43px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        background: linear-gradient(135deg, #F59E0B, #EA580C);
        box-shadow: 0 8px 24px rgba(249,115,22,.24);
        font-size: 22px;
    }

    .brand-name {
        color: #FFFFFF;
        font-family: 'Manrope', sans-serif;
        font-size: 1.02rem;
        font-weight: 800;
        line-height: 1.2;
    }

    .brand-sub {
        color: #9EADC4;
        font-size: .66rem;
        letter-spacing: .13em;
        font-weight: 700;
        margin-top: 3px;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 31px 34px;
        border-radius: 24px;
        margin-bottom: 22px;
        background:
            radial-gradient(circle at 88% 22%, rgba(251,191,36,.22), transparent 23%),
            linear-gradient(112deg, rgba(194,65,12,.27), rgba(124,45,18,.12) 40%, rgba(37,99,235,.20));
        border: 1px solid rgba(255,255,255,.15);
        box-shadow: 0 22px 55px rgba(0,0,0,.22);
    }

    .hero:after {
        content: "🌾";
        position: absolute;
        right: 5%;
        top: 5%;
        font-size: clamp(4rem, 9vw, 7rem);
        opacity: .15;
        transform: rotate(-12deg);
        pointer-events: none;
    }

    .hero-kicker {
        color: #FDBA74;
        font-size: .72rem;
        letter-spacing: .19em;
        font-weight: 800;
        text-transform: uppercase;
    }

    .hero-title {
        color: #FFFFFF;
        font-family: 'Manrope', sans-serif;
        font-size: clamp(1.9rem, 4.3vw, 3.25rem);
        font-weight: 800;
        line-height: 1.08;
        margin: 10px 0 9px 0;
        max-width: 900px;
    }

    .hero-copy {
        color: #D9E3F2;
        font-size: .96rem;
        line-height: 1.65;
        max-width: 900px;
    }

    .eyebrow {
        color: #FDBA74;
        font-size: .70rem;
        font-weight: 800;
        letter-spacing: .16em;
        text-transform: uppercase;
        margin: 3px 0 7px 0;
    }

    .page-intro {
        color: #AAB8CE;
        font-size: .94rem;
        margin-top: -5px;
        margin-bottom: 18px;
    }

    /* KPI cards */
    .kpi-card {
        position: relative;
        overflow: hidden;
        min-height: 139px;
        padding: 19px 20px 17px 20px;
        border-radius: 18px;
        background: linear-gradient(145deg, rgba(255,255,255,.095), rgba(255,255,255,.035));
        border: 1px solid rgba(220,232,250,.13);
        box-shadow: 0 12px 30px rgba(0,0,0,.14);
        transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    }

    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(251,191,36,.42);
        box-shadow: 0 17px 34px rgba(0,0,0,.22);
    }

    .kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }

    .kpi-label {
        color: #B8C6DA;
        font-size: .69rem;
        font-weight: 800;
        letter-spacing: .095em;
        text-transform: uppercase;
    }

    .kpi-icon {
        width: 34px;
        height: 34px;
        border-radius: 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(245,158,11,.13);
        color: #FBBF24;
        font-size: 17px;
    }

    .kpi-value {
        color: #FFFFFF;
        font-family: 'Manrope', sans-serif;
        font-size: 2.05rem;
        font-weight: 800;
        line-height: 1.25;
        margin-top: 11px;
    }

    .kpi-note {
        color: #9EADC4;
        font-size: .76rem;
        margin-top: 3px;
    }

    /* Cards */
    .insight-card {
        padding: 17px 19px;
        margin: 7px 0;
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(255,255,255,.075), rgba(255,255,255,.035));
        border: 1px solid rgba(220,232,250,.11);
        box-shadow: 0 9px 24px rgba(0,0,0,.10);
        transition: transform .2s ease, border-color .2s ease;
    }

    .insight-card:hover {
        transform: translateY(-2px);
        border-color: rgba(45,212,191,.32);
    }

    .insight-heading {
        color: #F8FAFF;
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
        font-size: .98rem;
        line-height: 1.4;
        margin-bottom: 7px;
    }

    .insight-body {
        color: #C5D1E2;
        font-size: .88rem;
        line-height: 1.62;
        overflow-wrap: anywhere;
    }

    .pill {
        display: inline-block;
        padding: 4px 9px;
        margin: 7px 5px 0 0;
        border-radius: 999px;
        color: #FED7AA;
        background: rgba(249,115,22,.13);
        border: 1px solid rgba(249,115,22,.25);
        font-size: .68rem;
        font-weight: 800;
        letter-spacing: .04em;
    }

    .status-positive { color: #5EEAD4; }
    .status-negative { color: #FDA4AF; }
    .status-neutral { color: #FCD34D; }

    .section-divider {
        border: 0;
        border-top: 1px solid rgba(190,205,230,.13);
        margin: 22px 0;
    }

    /* Streamlit controls */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,.055);
        border: 1px solid rgba(220,232,250,.12);
        padding: 14px 16px;
        border-radius: 15px;
    }

    div[data-testid="stMetric"] label {
        color: #B8C6DA !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
    }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid rgba(220,232,250,.12);
        border-radius: 13px;
        overflow: hidden;
    }

    .stTextInput input, .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div {
        background: #17263D;
        border-color: rgba(190,205,230,.18);
        color: #F5F7FB;
        border-radius: 10px;
    }

    .stButton button, .stDownloadButton button {
        border-radius: 11px;
        border: 1px solid rgba(251,146,60,.38);
        background: linear-gradient(100deg, #C2410C, #EA580C);
        color: #FFFFFF;
        font-weight: 700;
        transition: transform .18s ease, box-shadow .18s ease;
    }

    .stButton button:hover, .stDownloadButton button:hover {
        border-color: #FDBA74;
        box-shadow: 0 8px 20px rgba(234,88,12,.20);
        transform: translateY(-1px);
    }

    .stTabs [data-baseweb="tab"] {
        color: #C8D4E6;
        font-weight: 700;
    }

    .stTabs [aria-selected="true"] {
        color: #FDBA74 !important;
    }

    [data-testid="stExpander"] {
        border: 1px solid rgba(190,205,230,.14);
        border-radius: 13px;
        background: rgba(255,255,255,.035);
    }

    [data-testid="stAlert"] {
        border-radius: 13px;
    }

    a { color: #FDBA74 !important; }

    .sidebar-caption {
        color: #9EADC4;
        font-size: .72rem;
        line-height: 1.5;
    }

    .footer {
        text-align: center;
        color: #8292AA;
        font-size: .74rem;
        line-height: 1.7;
        padding: 16px 8px 5px 8px;
    }

    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .hero { padding: 24px 22px; }
        .kpi-card { min-height: 125px; }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *:before, *:after {
            transition-duration: .01ms !important;
            animation-duration: .01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. REUSABLE DATA-HANDLING FUNCTIONS
# ============================================================

def read_json(path: Path) -> Any:
    """Read a JSON file safely. Return an empty dict if unavailable."""
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        st.warning(f"Unable to read {path.name}: {exc}")
        return {}


def first_value(obj: Any, keys: list[str], default: Any = None) -> Any:
    """Return the first present, non-empty key from a dictionary."""
    if not isinstance(obj, dict):
        return default
    for key in keys:
        value = obj.get(key)
        if value is not None and value != "" and value != [] and value != {}:
            return value
    return default


def as_list(value: Any) -> list:
    """Normalise list-like JSON sections without inventing records."""
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return list(value.values())
    return []


def format_structured_text(value: Any, level: int = 0) -> str:
    """
    Convert nested JSON values into readable dashboard text.
    This is for presentation only; the original JSON files remain unchanged.
    """
    if value is None or value == "":
        return ""

    if isinstance(value, (str, int, float, bool)):
        return str(value)

    if isinstance(value, list):
        parts = []
        for item in value:
            rendered = format_structured_text(item, level + 1).strip()
            if rendered:
                # Keep nested objects readable without exposing Python/JSON syntax.
                lines = rendered.splitlines()
                parts.append("• " + lines[0])
                parts.extend("  " + line for line in lines[1:])
        return "\\n".join(parts)

    if isinstance(value, dict):
        parts = []
        for key, item in value.items():
            key_lower = str(key).lower()

            # URLs are rendered as links in the Evidence Explorer, not as long text.
            if key_lower in {"evidence_urls", "urls", "url", "article_url", "link"}:
                continue
            if item in (None, "", [], {}):
                continue

            label = str(key).replace("_", " ").replace("-", " ").strip().title()
            rendered = format_structured_text(item, level + 1).strip()
            if not rendered:
                continue

            if isinstance(item, list):
                parts.append(f"{label}:")
                parts.extend("  " + line for line in rendered.splitlines())
            elif isinstance(item, dict):
                parts.append(f"{label}:")
                parts.extend("  " + line for line in rendered.splitlines())
            else:
                parts.append(f"{label}: {rendered}")

        return "\\n".join(parts)

    return str(value)


def clean_text(value: Any, fallback: str = "Not specified") -> str:
    if value is None or value == "":
        return fallback
    if isinstance(value, (dict, list)):
        formatted = format_structured_text(value).strip()
        return formatted if formatted else fallback
    return str(value)


def safe_html(value: Any, fallback: str = "Not specified") -> str:
    """Escape report content before inserting it into a custom HTML card."""
    return html.escape(clean_text(value, fallback)).replace("\n", "<br>")


def flatten_records(value: Any) -> list[dict]:
    return [item for item in as_list(value) if isinstance(item, dict)]


def find_section(data: Any, names: list[str]) -> Any:
    if not isinstance(data, dict):
        return {}
    for name in names:
        value = data.get(name)
        if value not in (None, "", [], {}):
            return value
    return {}


def recursive_find(obj: Any, candidate_keys: list[str]) -> Any:
    """Search nested JSON for a matching key, preserving source values."""
    wanted = {key.lower() for key in candidate_keys}
    if isinstance(obj, dict):
        for key, value in obj.items():
            if str(key).lower() in wanted and value not in (None, "", [], {}):
                return value
        for value in obj.values():
            found = recursive_find(value, candidate_keys)
            if found not in (None, "", [], {}):
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = recursive_find(value, candidate_keys)
            if found not in (None, "", [], {}):
                return found
    return None


def get_section_list(data: Any, keys: list[str]) -> list[dict]:
    return flatten_records(first_value(data, keys, []))


def get_article_records(data: Any) -> list[dict]:
    items = first_value(
        data,
        ["evidence", "relevant_evidence", "articles", "evaluated_evidence", "records"],
        None,
    )
    if items is None:
        items = data
    if isinstance(items, dict):
        # A single article object has a title or URL; otherwise treat values as records.
        if any(key in items for key in ("title", "url", "article_url")):
            return [items]
        items = list(items.values())
    return [item for item in as_list(items) if isinstance(item, dict)]


def metric_value(primary: Any, keys: list[str], fallback_count: int | None = None) -> int | None:
    """Read a numeric metric; use a record count only when it is source-derived."""
    value = first_value(primary, keys, None)
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return fallback_count


def extract_state_coverage(coverage: Any, evidence: Any, regional_rows: list[dict]) -> pd.DataFrame:
    """Build state counts from the existing coverage report, with evidence-based fallbacks."""
    rows: list[dict] = []
    source = coverage

    if isinstance(source, dict):
        source = first_value(
            source,
            ["state_coverage", "coverage_by_state", "states", "regional_coverage"],
            source,
        )

    if isinstance(source, dict):
        for state, details in source.items():
            if not isinstance(details, dict):
                details = {"article_count": details}
            count = first_value(
                details,
                ["article_count", "total_articles", "articles_found", "relevant_articles", "count"],
                None,
            )
            region_list = first_value(details, ["regions", "cities", "locations"], [])
            if isinstance(count, (int, float)) or (isinstance(count, str) and count.isdigit()):
                rows.append(
                    {
                        "State": str(state).replace("_", " ").title(),
                        "Articles": int(count),
                        "Regions": len(region_list) if isinstance(region_list, list) else 0,
                    }
                )

    if rows:
        return pd.DataFrame(rows).sort_values("Articles", ascending=False)

    # Fallback to actual evaluated article records.
    article_records = get_article_records(evidence)
    counts: dict[str, int] = {}
    for item in article_records:
        state = first_value(item, ["state", "state_name"], None)
        if state:
            counts[str(state)] = counts.get(str(state), 0) + 1

    if counts:
        return pd.DataFrame(
            [{"State": state, "Articles": count, "Regions": 0} for state, count in counts.items()]
        ).sort_values("Articles", ascending=False)

    # Last fallback: sum the source-provided city-level counts by state.
    for item in regional_rows:
        state = first_value(item, ["state", "state_name"], None)
        count = first_value(item, ["article_count", "articles", "count", "total_articles"], None)
        if state and isinstance(count, (int, float)):
            counts[str(state)] = counts.get(str(state), 0) + int(count)

    if counts:
        return pd.DataFrame(
            [{"State": state, "Articles": count, "Regions": 0} for state, count in counts.items()]
        ).sort_values("Articles", ascending=False)

    return pd.DataFrame(columns=["State", "Articles", "Regions"])


def extract_regional_dataframe(regional_rows: list[dict]) -> pd.DataFrame:
    if not regional_rows:
        return pd.DataFrame(columns=["Region", "State", "Article Count"])

    frame = pd.DataFrame(regional_rows)
    rename_map = {}
    for column in frame.columns:
        key = str(column).lower()
        if key in {"region", "city", "location", "region_name"}:
            rename_map[column] = "Region"
        elif key in {"state", "state_name"}:
            rename_map[column] = "State"
        elif key in {"article_count", "articles", "count", "total_articles"}:
            rename_map[column] = "Article Count"

    frame = frame.rename(columns=rename_map)
    if "Region" not in frame.columns:
        frame["Region"] = [f"Region {index + 1}" for index in range(len(frame))]
    if "State" not in frame.columns:
        frame["State"] = "Not specified"
    if "Article Count" not in frame.columns:
        frame["Article Count"] = pd.NA

    return frame


def sentiment_label(section: Any) -> str:
    if isinstance(section, str):
        return section.replace("_", " ").title()
    if isinstance(section, dict):
        value = first_value(
            section,
            ["sentiment", "overall_sentiment", "sentiment_label", "outlook", "status", "classification"],
        )
        if value:
            return clean_text(value).replace("_", " ").title()
        if section:
            return "Analysis available"
    return "Not reported"


def sentiment_narrative(section: Any) -> str:
    """
    Build a readable narrative from sentiment JSON.
    Prefer an existing summary; otherwise present observations as bullets.
    Raw dictionary syntax and evidence URL arrays are never shown.
    """
    if isinstance(section, str):
        return section

    if isinstance(section, dict):
        narrative_parts = []

        summary = first_value(
            section,
            [
                "analysis", "summary", "observation", "overall_analysis",
                "sentiment_explanation", "description", "insight", "narrative",
            ],
            None,
        )
        if summary:
            narrative_parts.append(clean_text(summary))

        observations = first_value(
            section,
            [
                "key_observations", "observations", "findings",
                "highlights", " 주요_observations",
            ],
            None,
        )
        if observations:
            narrative_parts.append("Key observations")
            narrative_parts.append(format_structured_text(observations))

        opportunities = first_value(
            section,
            ["opportunities", "business_opportunities"],
            None,
        )
        if opportunities:
            narrative_parts.append("Opportunities")
            narrative_parts.append(format_structured_text(opportunities))

        risks = first_value(section, ["risks", "business_risks", "threats"], None)
        if risks:
            narrative_parts.append("Risks")
            narrative_parts.append(format_structured_text(risks))

        # Include other meaningful scalar fields while excluding technical/source arrays.
        known = {
            "sentiment", "overall_sentiment", "sentiment_label", "outlook",
            "status", "classification", "analysis", "summary", "observation",
            "overall_analysis", "sentiment_explanation", "description", "insight",
            "narrative", "key_observations", "observations", "findings",
            "highlights", "opportunities", "business_opportunities",
            "risks", "business_risks", "threats", "evidence_urls", "urls",
        }
        extra_fields = {
            key: value for key, value in section.items()
            if str(key).lower() not in known
            and not str(key).lower().endswith("_url")
            and value not in (None, "", [], {})
        }
        if extra_fields:
            narrative_parts.append(format_structured_text(extra_fields))

        return "\\n\\n".join(part for part in narrative_parts if part).strip() or (
            "The report contains a sentiment result but no narrative observations."
        )

    return "No narrative was provided in the source report."


def get_report_summary(final_report: dict) -> str:
    value = first_value(
        final_report,
        ["overall_summary", "executive_summary", "summary", "project_summary"],
        None,
    )
    if value:
        return clean_text(value)
    return "The final report does not contain a recognised executive-summary field."


# ============================================================
# 4. REUSABLE PRESENTATION FUNCTIONS
# ============================================================

def section_header(kicker: str, title: str, description: str) -> None:
    st.markdown(f'<div class="eyebrow">{safe_html(kicker)}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="page-intro">{safe_html(description)}</div>', unsafe_allow_html=True)


def kpi_card(container, label: str, value: Any, note: str, icon: str) -> None:
    display_value = "—" if value is None else clean_text(value)
    container.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-label">{safe_html(label)}</div>
                <div class="kpi-icon">{safe_html(icon)}</div>
            </div>
            <div class="kpi-value">{safe_html(display_value)}</div>
            <div class="kpi-note">{safe_html(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_card(container, title: str, body: Any, tag: str | None = None) -> None:
    tag_html = f'<span class="pill">{safe_html(tag)}</span>' if tag else ""
    container.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-heading">{safe_html(title)}</div>
            <div class="insight-body">{safe_html(body)}</div>
            {tag_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(fig, height: int = 360, show_legend: bool = True):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#D5DEEC", size=12),
        title_font=dict(family="Manrope, sans-serif", size=16, color="#F8FAFF"),
        margin=dict(l=18, r=18, t=55, b=22),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor="#17263D",
            bordercolor="rgba(255,255,255,.18)",
            font=dict(color="#FFFFFF", family="DM Sans"),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="rgba(190,205,230,.18)",
        tickfont=dict(color="#B9C7DA"),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        zeroline=False,
        linecolor="rgba(190,205,230,.18)",
        tickfont=dict(color="#B9C7DA"),
    )
    return fig


def render_status_card(container, title: str, section: Any, description: str) -> None:
    label = sentiment_label(section)
    lowered = label.lower()
    if any(word in lowered for word in ("positive", "favourable", "favorable", "optimistic")):
        status_class = "status-positive"
        marker = "●"
    elif any(word in lowered for word in ("negative", "unfavourable", "unfavorable", "risk")):
        status_class = "status-negative"
        marker = "●"
    elif any(word in lowered for word in ("insufficient", "not reported", "unavailable", "evidence gap")):
        status_class = "status-neutral"
        marker = "●"
    else:
        status_class = "status-neutral"
        marker = "●"

    container.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-heading">{safe_html(title)}</div>
            <div class="{status_class}" style="font-weight:800;margin:5px 0 8px;">
                {marker} {safe_html(label)}
            </div>
            <div class="insight-body">{safe_html(description)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_json_downloads() -> None:
    st.markdown("#### 📦 Download project reports")
    labels = [
        ("Final consolidated report", "final"),
        ("Sentiment analysis", "sentiment"),
        ("Business intelligence", "business"),
        ("Regional intelligence", "regional"),
        ("Source coverage", "coverage"),
        ("Evaluated evidence", "evidence"),
    ]
    available = [(label, key) for label, key in labels if FILES[key].exists()]
    if not available:
        st.info("No downloadable JSON reports were found in the project folder.")
        return

    columns = st.columns(min(3, len(available)))
    for index, (label, key) in enumerate(available):
        with columns[index % len(columns)]:
            path = FILES[key]
            st.download_button(
                label=f"⬇️ {label}",
                data=path.read_bytes(),
                file_name=path.name,
                mime="application/json",
                key=f"download_{key}",
                use_container_width=True,
            )


# ============================================================
# 5. LOAD THE EXISTING JSON REPORTS
# ============================================================

with st.spinner("Loading project intelligence reports..."):
    final_report = read_json(FILES["final"])
    sentiment_file = read_json(FILES["sentiment"])
    business_file = read_json(FILES["business"])
    regional_file = read_json(FILES["regional"])
    coverage_file = read_json(FILES["coverage"])
    evidence_file = read_json(FILES["evidence"])
    raw_evidence_file = read_json(FILES["raw_evidence"])

if not isinstance(final_report, dict) or not final_report:
    st.error(
        "The final report could not be loaded. Place app.py in the same folder as "
        "sankranthi_final_report.json and try again."
    )
    st.stop()

sentiment_data = first_value(final_report, ["sentiment_analysis"], sentiment_file)
business_data = first_value(final_report, ["business_intelligence"], business_file)
regional_data = first_value(final_report, ["regional_intelligence"], regional_file)

evidence_summary = first_value(final_report, ["evidence_summary"], {})
if not isinstance(evidence_summary, dict):
    evidence_summary = {}

regional_evidence = first_value(
    regional_data,
    ["regional_evidence", "region_evidence", "regional_coverage"],
    [],
)
if isinstance(regional_evidence, dict):
    regional_evidence = list(regional_evidence.values())
regional_rows = flatten_records(regional_evidence)

regional_insights = get_section_list(
    regional_data, ["regional_insights", "insights", "region_insights"]
)
opportunities = get_section_list(
    business_data, ["opportunities", "business_opportunities"]
)
risks = get_section_list(
    business_data, ["business_risks", "risks"]
)
sector_insights = get_section_list(
    business_data, ["sector_insights", "sectors"]
)
recommendations = get_section_list(
    business_data, ["regional_recommendations", "recommendations"]
)

limitations = first_value(final_report, ["evidence_limitations"], None)
if limitations is None:
    limitations = first_value(business_data, ["evidence_limitations"], [])
if isinstance(limitations, (str, dict)):
    limitations = [limitations]
limitations = as_list(limitations)

article_records = get_article_records(evidence_file)
raw_article_records = get_article_records(raw_evidence_file)

# KPI values are sourced from report metadata or counts of actual records.
total_articles = metric_value(
    evidence_summary,
    ["total_articles", "articles_collected", "total_collected"],
    len(raw_article_records) if raw_article_records else None,
)
relevant_articles = metric_value(
    evidence_summary,
    ["relevant_articles", "relevant_articles_found", "total_relevant", "relevant_articles_count"],
    len(article_records) if article_records else None,
)

regions_identified = metric_value(
    evidence_summary,
    ["regions_identified", "total_regions", "region_count"],
    len(regional_rows) if regional_rows else None,
)

state_df = extract_state_coverage(coverage_file, evidence_file, regional_rows)
states_covered = metric_value(
    evidence_summary,
    ["states_covered", "total_states", "state_count"],
    int(state_df["State"].nunique()) if not state_df.empty else None,
)

festival_value = final_report.get("festival", "Sankranthi and Pongal 2027")
if isinstance(festival_value, dict):
    festival_name = first_value(
        festival_value, ["name", "festival_name", "title"], "Sankranthi and Pongal 2027"
    )
else:
    festival_name = clean_text(festival_value)

report_generated_at = first_value(
    final_report, ["report_generated_at", "generated_at", "created_at"], "Not recorded"
)

regional_df = extract_regional_dataframe(regional_rows)


# ============================================================
# 6. SIDEBAR NAVIGATION AND PROJECT BRANDING
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-mark">🌾</div>
            <div>
                <div class="brand-name">Sankranthi Pulse</div>
                <div class="brand-sub">REGIONAL INTELLIGENCE • 2027</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        '<div class="eyebrow">Workspace</div>',
        unsafe_allow_html=True,
    )

    selected_page = st.radio(
        "Dashboard navigation",
        NAV_ITEMS,
        format_func=lambda value: {
            "Executive Overview": "🏛️  Executive Overview",
            "Regional Intelligence": "🗺️  Regional Intelligence",
            "Sentiment Radar": "💬  Sentiment Radar",
            "Business Opportunities": "💼  Business Opportunities",
            "Evidence Explorer": "📰  Evidence Explorer",
            "Strategy & Limitations": "🧭  Strategy & Limitations",
        }[value],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown('<div class="eyebrow">Report snapshot</div>', unsafe_allow_html=True)
    st.markdown(f"**Festival**  \n{safe_html(festival_name)}", unsafe_allow_html=True)
    st.markdown(f"**Generated**  \n{safe_html(report_generated_at)}", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        """
        <div class="sidebar-caption">
            <b>Technology stack</b><br>
            Python · LangChain · Google Gemini<br>
            Streamlit · Pandas · Plotly
            <br><br>
            Dashboard mode: reads saved JSON outputs.
            Opening this dashboard does not trigger a new Gemini analysis.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 7. GLOBAL DASHBOARD HEADER
# ============================================================

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">Festival economy · Regional signals · Decision intelligence</div>
        <div class="hero-title">Sankranthi Regional<br>Intelligence Dashboard</div>
        <div class="hero-copy">
            An evidence-led decision support view of cultural signals, business opportunities
            and agricultural information gaps across the five-state study area for
            <b>{safe_html(festival_name)}</b>.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 8. PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if selected_page == "Executive Overview":
    section_header(
        "01 / Executive command centre",
        "Festival intelligence at a glance",
        "A consolidated snapshot for business leaders, regional planners and decision-makers.",
    )

    metric_columns = st.columns(4)
    kpi_card(
        metric_columns[0],
        "Articles collected",
        total_articles,
        "Records in the source evidence set",
        "📰",
    )
    kpi_card(
        metric_columns[1],
        "Relevant evidence",
        relevant_articles,
        "Records retained after relevance evaluation",
        "🎯",
    )
    kpi_card(
        metric_columns[2],
        "Regions identified",
        regions_identified,
        "Regions represented in the regional report",
        "📍",
    )
    kpi_card(
        metric_columns[3],
        "States covered",
        states_covered,
        "States represented in the report",
        "🗺️",
    )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.markdown("### Executive summary")
        insight_card(
            st,
            "📌 Consolidated report interpretation",
            get_report_summary(final_report),
            "SOURCE: FINAL REPORT",
        )

    with right:
        st.markdown("### Intelligence dimensions")
        cultural = find_section(
            sentiment_data, ["cultural_sentiment", "cultural_analysis", "cultural"]
        )
        business_sentiment = find_section(
            sentiment_data, ["business_sentiment", "business_analysis", "business"]
        )
        agricultural = find_section(
            sentiment_data,
            ["agricultural_sentiment", "agricultural_analysis", "agriculture"],
        )

        render_status_card(
            st,
            "Cultural intelligence",
            cultural,
            sentiment_narrative(cultural),
        )
        render_status_card(
            st,
            "Business intelligence",
            business_sentiment,
            sentiment_narrative(business_sentiment),
        )
        render_status_card(
            st,
            "Agricultural intelligence",
            agricultural,
            sentiment_narrative(agricultural),
        )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Geographic evidence distribution")

    if not state_df.empty:
        chart_col, table_col = st.columns([1.2, 1], gap="large")
        with chart_col:
            state_chart = px.bar(
                state_df,
                x="State",
                y="Articles",
                color="State",
                text="Articles",
                color_discrete_sequence=PALETTE,
                title="Relevant evidence by state",
            )
            state_chart.update_traces(
                textposition="outside",
                marker_line_width=0,
                hovertemplate="<b>%{x}</b><br>Articles: %{y}<extra></extra>",
            )
            state_chart.update_layout(
                yaxis_title="Article count",
                xaxis_title="",
                showlegend=False,
            )
            st.plotly_chart(
                style_figure(state_chart, height=380, show_legend=False),
                use_container_width=True,
            )
        with table_col:
            st.markdown("#### State coverage details")
            st.dataframe(
                state_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Articles": st.column_config.NumberColumn("Articles", format="%d"),
                    "Regions": st.column_config.NumberColumn("Regions", format="%d"),
                },
            )
    else:
        st.info("State-wise evidence distribution is not available in the loaded JSON structure.")

    st.markdown("### Business takeaways")
    takeaways = [
        (
            "Travel and logistics",
            "Use the travel-demand signals in the report as a prompt to monitor booking velocity, "
            "waitlists, route capacity and service readiness. Validate demand with operator data.",
            "OPERATIONAL PLANNING",
        ),
        (
            "Festival retail and local commerce",
            "Retailers can review seasonal assortments, sourcing and inventory plans. Local sales "
            "history and compliance checks should guide purchasing decisions.",
            "SEASONAL READINESS",
        ),
        (
            "Evidence-led investment",
            "Treat AI-generated opportunities as directional intelligence. Validate them against "
            "real sales, pricing, inventory, occupancy and customer-demand data.",
            "VALIDATION REQUIRED",
        ),
    ]
    takeaway_columns = st.columns(3)
    for column, (title, body, tag) in zip(takeaway_columns, takeaways):
        insight_card(column, title, body, tag)


# ============================================================
# 9. PAGE 2 — REGIONAL INTELLIGENCE
# ============================================================

elif selected_page == "Regional Intelligence":
    section_header(
        "02 / Geographic intelligence",
        "Regional opportunity landscape",
        "Explore the locations appearing in the evidence and compare their report-backed regional signals.",
    )

    if not regional_df.empty:
        filter_col, search_col = st.columns([1, 1], gap="medium")
        state_options = ["All states"] + sorted(
            regional_df["State"].dropna().astype(str).unique().tolist()
        )
        with filter_col:
            chosen_state = st.selectbox("Filter by state", state_options, key="regional_state")
        with search_col:
            region_search = st.text_input(
                "Search region",
                placeholder="Enter a city or region name...",
                key="regional_search",
            )

        regional_view = regional_df.copy()
        if chosen_state != "All states":
            regional_view = regional_view[
                regional_view["State"].astype(str) == chosen_state
            ]
        if region_search:
            regional_view = regional_view[
                regional_view["Region"].astype(str).str.contains(
                    region_search, case=False, na=False
                )
            ]

        chart_col, table_col = st.columns([1.15, 1], gap="large")
        with chart_col:
            if regional_view["Article Count"].notna().any():
                region_chart = px.bar(
                    regional_view,
                    x="Region",
                    y="Article Count",
                    color="State",
                    text="Article Count",
                    color_discrete_sequence=PALETTE,
                    title="Regional evidence distribution",
                    hover_data=["State"],
                )
                region_chart.update_traces(
                    textposition="outside",
                    marker_line_width=0,
                    hovertemplate=(
                        "<b>%{x}</b><br>State: %{customdata[0]}"
                        "<br>Articles: %{y}<extra></extra>"
                    ),
                )
                region_chart.update_layout(
                    xaxis_title="",
                    yaxis_title="Article count",
                    legend_title="State",
                )
                st.plotly_chart(
                    style_figure(region_chart, height=390),
                    use_container_width=True,
                )
            else:
                st.info("Regional records exist, but they do not include numeric article counts.")
        with table_col:
            st.markdown("#### Regional evidence register")
            st.dataframe(
                regional_view,
                use_container_width=True,
                hide_index=True,
            )
        st.caption(f"Displaying {len(regional_view)} regional records after filtering.")
    else:
        st.info(
            "Regional evidence records could not be parsed from regional_intelligence.json. "
            "The dashboard has not generated substitute locations or counts."
        )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Regional insights from the report")

    if regional_insights:
        for index, item in enumerate(regional_insights, start=1):
            heading = first_value(
                item,
                ["region", "location", "state", "title", "area"],
                f"Regional insight {index}",
            )
            body = first_value(
                item,
                ["insight", "summary", "observation", "analysis", "finding", "description"],
                item,
            )
            insight_card(st, f"📍 {clean_text(heading)}", body)
    else:
        st.info("No separate regional-insight list was found in the regional report.")


# ============================================================
# 10. PAGE 3 — SENTIMENT RADAR
# ============================================================

elif selected_page == "Sentiment Radar":
    section_header(
        "03 / Multi-dimensional sentiment",
        "Cultural · Business · Agricultural",
        "Read the three analytical dimensions separately, with explicit visibility into missing evidence.",
    )

    cultural = find_section(
        sentiment_data, ["cultural_sentiment", "cultural_analysis", "cultural"]
    )
    business_sentiment = find_section(
        sentiment_data, ["business_sentiment", "business_analysis", "business"]
    )
    agricultural = find_section(
        sentiment_data,
        ["agricultural_sentiment", "agricultural_analysis", "agriculture"],
    )

    sentiment_columns = st.columns(3, gap="medium")
    render_status_card(
        sentiment_columns[0],
        "🎭 Cultural sentiment",
        cultural,
        sentiment_narrative(cultural),
    )
    render_status_card(
        sentiment_columns[1],
        "💼 Business sentiment",
        business_sentiment,
        sentiment_narrative(business_sentiment),
    )
    render_status_card(
        sentiment_columns[2],
        "🌾 Agricultural sentiment",
        agricultural,
        sentiment_narrative(agricultural),
    )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### How to interpret the sentiment results")

    left, right = st.columns(2, gap="large")
    with left:
        insight_card(
            st,
            "Positive or favourable signals",
            "A positive label reflects the model's interpretation of the collected articles. "
            "It does not prove that sales, revenue, demand or economic activity will increase.",
            "INTERPRETATION",
        )
        insight_card(
            st,
            "Negative or risk signals",
            "Negative findings should be read in the context of the specific evidence and location. "
            "They are not automatically representative of every state or business sector.",
            "CONTEXT REQUIRED",
        )
    with right:
        insight_card(
            st,
            "Insufficient evidence",
            "When the source report indicates insufficient evidence, the dashboard preserves that "
            "status instead of assigning a positive or negative sentiment.",
            "EVIDENCE QUALITY",
        )
        insight_card(
            st,
            "Traceability",
            "Use Evidence Explorer to inspect the article records and source URLs associated with "
            "the project. This helps separate source material from AI-generated interpretation.",
            "SOURCE REVIEW",
        )


# ============================================================
# 11. PAGE 4 — BUSINESS OPPORTUNITIES
# ============================================================

elif selected_page == "Business Opportunities":
    section_header(
        "04 / Commercial decision support",
        "Business opportunities & risk register",
        "Explore the business opportunities, confidence labels, risks and sector recommendations recorded in the report.",
    )

    business_outlook = first_value(
        business_data, ["business_outlook", "overall_outlook", "summary"], None
    )
    if business_outlook:
        insight_card(
            st,
            "📈 Business outlook",
            business_outlook,
            "FROM BUSINESS INTELLIGENCE REPORT",
        )

    st.markdown("### Opportunity portfolio")
    if opportunities:
        opportunity_rows = []
        for item in opportunities:
            opportunity_rows.append(
                {
                    "Region": first_value(item, ["region", "location"], "Not specified"),
                    "State": first_value(item, ["state", "state_name"], "Not specified"),
                    "Sector": first_value(
                        item, ["business_sector", "sector", "industry"], "Not specified"
                    ),
                    "Opportunity": first_value(
                        item, ["opportunity", "description", "insight"], "Not specified"
                    ),
                    "Confidence": first_value(item, ["confidence"], "Not specified"),
                }
            )

        opportunity_df = pd.DataFrame(opportunity_rows)
        filter_columns = st.columns(3, gap="medium")
        with filter_columns[0]:
            sector_options = ["All sectors"] + sorted(
                opportunity_df["Sector"].astype(str).unique().tolist()
            )
            selected_sector = st.selectbox(
                "Business sector", sector_options, key="opportunity_sector"
            )
        with filter_columns[1]:
            opportunity_states = ["All states"] + sorted(
                opportunity_df["State"].astype(str).unique().tolist()
            )
            selected_op_state = st.selectbox(
                "Region / state", opportunity_states, key="opportunity_state"
            )
        with filter_columns[2]:
            confidence_options = ["All confidence levels"] + sorted(
                opportunity_df["Confidence"].astype(str).unique().tolist()
            )
            selected_confidence = st.selectbox(
                "AI-assessed confidence", confidence_options, key="opportunity_confidence"
            )

        opportunity_view = opportunity_df.copy()
        if selected_sector != "All sectors":
            opportunity_view = opportunity_view[
                opportunity_view["Sector"].astype(str) == selected_sector
            ]
        if selected_op_state != "All states":
            opportunity_view = opportunity_view[
                opportunity_view["State"].astype(str) == selected_op_state
            ]
        if selected_confidence != "All confidence levels":
            opportunity_view = opportunity_view[
                opportunity_view["Confidence"].astype(str) == selected_confidence
            ]

        st.dataframe(
            opportunity_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Opportunity": st.column_config.TextColumn("Opportunity", width="large"),
                "Confidence": st.column_config.TextColumn("AI confidence label", width="medium"),
            },
        )
        st.caption(f"Showing {len(opportunity_view)} of {len(opportunity_df)} opportunity records.")

        # Confidence distribution is a count of source records, not a probability score.
        confidence_counts = (
            opportunity_df["Confidence"].fillna("Not specified").astype(str).value_counts()
        )
        chart_col, explanation_col = st.columns([1, 1], gap="large")
        with chart_col:
            confidence_df = confidence_counts.rename_axis("Confidence").reset_index(name="Records")
            confidence_chart = px.pie(
                confidence_df,
                names="Confidence",
                values="Records",
                hole=0.66,
                color_discrete_sequence=PALETTE,
                title="Distribution of reported confidence labels",
            )
            confidence_chart.update_traces(
                textposition="inside",
                textinfo="label+value",
                hovertemplate="%{label}<br>Records: %{value}<extra></extra>",
            )
            st.plotly_chart(
                style_figure(confidence_chart, height=350),
                use_container_width=True,
            )
        with explanation_col:
            insight_card(
                st,
                "How to read this chart",
                "This chart counts the confidence labels attached to opportunity records. "
                "It does not represent the probability of commercial success or a statistical confidence interval.",
                "COUNT OF SOURCE LABELS",
            )
    else:
        st.info("No opportunity records were found in the business intelligence report.")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Business risks")

    if risks:
        for index, item in enumerate(risks, start=1):
            region = first_value(item, ["region", "state", "location"], "Regional")
            risk_text = first_value(item, ["risk", "description", "issue"], item)
            impact = first_value(
                item, ["potential_impact", "impact"], "Impact not specified in the report."
            )
            action = first_value(
                item,
                ["suggested_action", "mitigation", "action"],
                "No mitigation action specified in the report.",
            )
            insight_card(
                st,
                f"Risk {index} · {clean_text(region)}",
                f"Risk: {clean_text(risk_text)}\n\nPotential impact: {clean_text(impact)}\n\nSuggested action: {clean_text(action)}",
                "RISK REGISTER",
            )
    else:
        st.info("No business-risk records were found in the loaded report.")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Sector intelligence")

    if sector_insights:
        sector_columns = st.columns(2, gap="medium")
        for index, item in enumerate(sector_insights):
            sector_name = first_value(
                item, ["business_sector", "sector", "industry", "name"], f"Sector {index + 1}"
            )
            detail = first_value(
                item, ["insight", "analysis", "opportunity", "summary", "description"], item
            )
            insight_card(
                sector_columns[index % 2],
                f"🏭 {clean_text(sector_name)}",
                detail,
                "SECTOR INSIGHT",
            )
    else:
        st.info("No sector-insight records were found.")

    st.markdown("### Regional recommendations")
    if recommendations:
        for item in recommendations:
            region = first_value(
                item, ["region", "state", "title", "location"], "Regional recommendation"
            )
            recommendation = first_value(
                item, ["recommendation", "action", "details", "insight"], item
            )
            insight_card(st, f"🧭 {clean_text(region)}", recommendation)
    else:
        st.info("No regional recommendation records were found.")

    st.warning(
        "Business opportunities and confidence labels are AI-assisted qualitative assessments. "
        "They are not verified revenue forecasts, measured market demand or statistically validated probabilities."
    )


# ============================================================
# 12. PAGE 5 — EVIDENCE EXPLORER
# ============================================================

elif selected_page == "Evidence Explorer":
    section_header(
        "05 / Evidence transparency",
        "Evidence explorer",
        "Search and inspect the article records that form the evidence base for the analysis.",
    )

    if article_records:
        rows = []
        for item in article_records:
            rows.append(
                {
                    "State": first_value(item, ["state", "state_name"], "Unknown"),
                    "Region": first_value(item, ["region", "city", "location"], "Unknown"),
                    "Title": first_value(item, ["title", "headline"], "Untitled article"),
                    "Publisher": first_value(item, ["publisher", "source", "source_name"], "Unknown"),
                    "Published": first_value(
                        item, ["published_at", "published_date", "date"], "Unknown"
                    ),
                    "Relevance score": first_value(
                        item, ["relevance_score", "score"], None
                    ),
                    "URL": first_value(item, ["article_url", "url", "link"], ""),
                    "Description": first_value(
                        item, ["description", "summary", "snippet"], ""
                    ),
                }
            )

        evidence_df = pd.DataFrame(rows)

        st.markdown("### Search and filter")
        search_col, state_col, region_col = st.columns([1.4, 1, 1], gap="medium")
        with search_col:
            search_query = st.text_input(
                "Search articles",
                placeholder="Title, publisher, region or keyword...",
                key="evidence_search",
            )
        with state_col:
            state_values = ["All states"] + sorted(
                evidence_df["State"].astype(str).unique().tolist()
            )
            evidence_state = st.selectbox(
                "State", state_values, key="evidence_state_filter"
            )
        with region_col:
            region_values = ["All regions"] + sorted(
                evidence_df["Region"].astype(str).unique().tolist()
            )
            evidence_region = st.selectbox(
                "Region", region_values, key="evidence_region_filter"
            )

        evidence_view = evidence_df.copy()
        if search_query:
            searchable = evidence_view[
                ["State", "Region", "Title", "Publisher", "Description"]
            ].astype(str)
            mask = searchable.apply(
                lambda column: column.str.contains(
                    search_query, case=False, na=False, regex=False
                )
            ).any(axis=1)
            evidence_view = evidence_view[mask]

        if evidence_state != "All states":
            evidence_view = evidence_view[
                evidence_view["State"].astype(str) == evidence_state
            ]
        if evidence_region != "All regions":
            evidence_view = evidence_view[
                evidence_view["Region"].astype(str) == evidence_region
            ]

        st.markdown(
            f'<div class="eyebrow">Search results · {len(evidence_view)} records</div>',
            unsafe_allow_html=True,
        )

        display_columns = [
            "State", "Region", "Title", "Publisher", "Published", "Relevance score"
        ]
        st.dataframe(
            evidence_view[display_columns],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Title": st.column_config.TextColumn("Article title", width="large"),
                "Relevance score": st.column_config.NumberColumn(
                    "Relevance score", format="%.2f"
                ),
            },
        )

        st.markdown("### Article details")
        for index, row in evidence_view.reset_index(drop=True).iterrows():
            title = clean_text(row["Title"], "Untitled article")
            with st.expander(f"📰 {title}"):
                detail_left, detail_right = st.columns(2)
                with detail_left:
                    st.markdown(f"**State:** {clean_text(row['State'])}")
                    st.markdown(f"**Region:** {clean_text(row['Region'])}")
                    st.markdown(f"**Publisher:** {clean_text(row['Publisher'])}")
                with detail_right:
                    st.markdown(f"**Published:** {clean_text(row['Published'])}")
                    st.markdown(
                        f"**Relevance score:** {clean_text(row['Relevance score'])}"
                    )
                st.write(clean_text(row["Description"], "No description available."))
                url = clean_text(row["URL"], "")
                if url.startswith(("https://", "http://")):
                    st.link_button("Open source article ↗", url)
                elif url:
                    st.caption("A source URL is present but is not a valid HTTP(S) link.")
                else:
                    st.caption("No article URL was included in this evidence record.")

        csv_data = evidence_view.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download filtered evidence as CSV",
            data=csv_data,
            file_name="filtered_evidence.csv",
            mime="text/csv",
            key="download_filtered_evidence",
        )
    else:
        st.info(
            "No article-level records could be loaded from evaluated_evidence.json. "
            "Check that the file exists and contains an article list."
        )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    show_json_downloads()


# ============================================================
# 13. PAGE 6 — STRATEGY AND LIMITATIONS
# ============================================================

elif selected_page == "Strategy & Limitations":
    section_header(
        "06 / From signals to action",
        "Strategy, recommendations & evidence gaps",
        "Translate the report's findings into practical business questions while keeping uncertainty visible.",
    )

    st.markdown("### Recommendations generated by the project")
    if recommendations:
        for item in recommendations:
            region = first_value(
                item, ["region", "state", "title", "location"], "Regional recommendation"
            )
            recommendation = first_value(
                item, ["recommendation", "action", "details", "insight"], item
            )
            insight_card(st, f"📍 {clean_text(region)}", recommendation)
    else:
        st.info("No regional recommendation list was found in the business report.")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Sector-specific strategic considerations")

    strategic_framework = [
        (
            "Travel & logistics",
            "Monitor booking velocity, waitlists, route-level demand, service capacity and customer communication. "
            "Use actual operator data before changing capacity or staffing.",
            "DEMAND MONITORING",
        ),
        (
            "Tourism & hospitality",
            "Review occupancy, booking lead times, local events and package performance in locations represented "
            "by the evidence. Validate demand with property-level booking data.",
            "CAPACITY & PRICING",
        ),
        (
            "Festival retail & traditional products",
            "Review seasonal assortment, supplier lead times, inventory, local demand and applicable product rules "
            "before committing purchasing budgets.",
            "INVENTORY READINESS",
        ),
        (
            "Media & entertainment",
            "Track release calendars, regional audience response and campaign timing. Use actual audience and "
            "ticketing data to evaluate campaign performance.",
            "AUDIENCE SIGNALS",
        ),
        (
            "Agricultural markets",
            "Add verified mandi prices, arrivals, procurement data, crop estimates and weather information before "
            "making harvest, farmer-income or commodity-price claims.",
            "ADDITIONAL DATA REQUIRED",
        ),
    ]

    strategy_columns = st.columns(2, gap="medium")
    for index, (title, body, tag) in enumerate(strategic_framework):
        insight_card(strategy_columns[index % 2], title, body, tag)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Evidence limitations recorded in the report")

    if limitations:
        for item in limitations:
            if isinstance(item, dict):
                detail = first_value(
                    item, ["limitation", "issue", "description", "details"], item
                )
                heading = first_value(item, ["category", "type", "title"], "Evidence limitation")
                insight_card(st, f"🔎 {clean_text(heading)}", detail)
            else:
                insight_card(st, "🔎 Evidence limitation", item)
    else:
        st.info("No evidence-limitations list was found in the final or business report.")

    st.markdown("### Additional data required for stronger business forecasting")
    data_needs = [
        ("Demand", "Booking volumes, occupancy, footfall and sales by date and city."),
        ("Pricing", "Hotel rates, transport fares, product prices and competitor offers."),
        ("Supply", "Inventory, staffing, logistics capacity and supplier lead times."),
        ("Agriculture", "Mandi arrivals, commodity prices, crop estimates, procurement and weather data."),
        ("Validation", "Compare AI-generated signals with verified operational and market data."),
    ]
    needs_columns = st.columns(2, gap="medium")
    for index, (title, body) in enumerate(data_needs):
        insight_card(needs_columns[index % 2], title, body, "DATA ENHANCEMENT")


# ============================================================
# 14. GLOBAL FOOTER
# ============================================================

st.markdown("---")
st.markdown(
    """
    <div class="footer">
        <b style="color:#DCE5F2;">SANKRANTHI REGIONAL INTELLIGENCE · 2027</b><br>
        Evidence-led analysis · AI-assisted interpretation · Human validation required<br>
        <span style="color:#72839D;">Python · LangChain · Google Gemini · Streamlit · Plotly</span>
    </div>
    """,
    unsafe_allow_html=True,
)
