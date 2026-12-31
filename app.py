
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.dashboard import dashboard_page
from modules.chat import show_chat


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RetailBrain AI | Bake Bliss",
    page_icon="🍰",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# APPLICATION STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #F4F7FB;
    color: #172033;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Main text */
h1, h2, h3, h4, h5 {
    color: #172033 !important;
    font-weight: 700 !important;
}

p, li, label, .stMarkdown {
    color: #334155;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #172033;
}

section[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

section[data-testid="stSidebar"] h1 {
    color: #FFFFFF !important;
}

/* Sidebar navigation radio */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: transparent;
    border-radius: 8px;
    padding: 8px;
}

/* Select boxes */
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

div[data-baseweb="select"] * {
    color: #172033 !important;
}

/* Dropdown options */
ul[role="listbox"] {
    background-color: #FFFFFF !important;
}

li[role="option"] {
    color: #172033 !important;
}

/* Date input */
div[data-testid="stDateInput"] input {
    background-color: #FFFFFF !important;
    color: #172033 !important;
}

/* KPI cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4EF;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}

div[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

div[data-testid="stMetricValue"] {
    color: #172033 !important;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4EF;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 12px;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li {
    color: #172033 !important;
}

/* Chat input */
div[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    caret-color: #172033 !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #64748B !important;
}

/* Buttons */
.stButton button {
    background-color: #0D9488;
    color: #FFFFFF !important;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 8px 16px;
}

.stButton button:hover {
    background-color: #0F766E;
    color: #FFFFFF !important;
}

/* Expander */
div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE4EF;
    border-radius: 10px;
}

/* Data table */
div[data-testid="stDataFrame"] {
    border: 1px solid #DCE4EF;
    border-radius: 10px;
}

/* Divider */
hr {
    border-color: #DCE4EF;
}

/* Captions */
.stCaption {
    color: #64748B !important;
}

/* Dashboard banner */
.dashboard-heading {
    background: linear-gradient(120deg, #172033, #243B5A);
    padding: 26px;
    border-radius: 14px;
    margin-bottom: 25px;
}

.dashboard-heading h1 {
    color: #FFFFFF !important;
    margin: 0;
    font-size: 30px;
}

.dashboard-heading p {
    color: #D6E3F0 !important;
    margin-top: 8px;
    margin-bottom: 0;
}

/* Chat message area */
div[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4EF !important;
    border-radius: 14px !important;
    padding: 18px !important;
    margin-bottom: 14px !important;
}

/* Chat answer text */
div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] pre,
div[data-testid="stChatMessage"] div[data-testid="stMarkdownContainer"] {
    color: #172033 !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
}

/* Chat input container */
div[data-testid="stChatInput"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 12px !important;
    padding: 5px !important;
}

/* Chat input text */
div[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    caret-color: #0D9488 !important;
    font-size: 15px !important;
}

/* Chat placeholder */
div[data-testid="stChatInput"] textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}

/* Chat send button */
div[data-testid="stChatInput"] button {
    background-color: #0D9488 !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
}

/* Chat send icon */
div[data-testid="stChatInput"] button svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
}

/* Chat assistant and user text */
div[data-testid="stChatMessage"] * {
    color: #172033;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
EXCEL_FILE = BASE_DIR / "Bake_Bliss.xlsx"


@st.cache_data
def load_data():
    data = pd.read_excel(
        EXCEL_FILE,
        sheet_name="CLEAN_Transactions"
    )

    data.columns = data.columns.astype(str).str.strip()

    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

    return data


try:
    data = load_data()

except FileNotFoundError:
    st.error(
        "Bake_Bliss.xlsx was not found. "
        "Place it in the same folder as app.py."
    )
    st.stop()

except Exception as error:
    st.error(f"Unable to load the Excel dataset: {error}")
    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🍰 RetailBrain AI")

    st.caption("BAKE BLISS BUSINESS ANALYTICS")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Sales Dashboard",
            "Ask RetailBrain AI"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### Dataset Information")

    st.write(f"**Records:** {len(data):,}")

    if "Date" in data.columns and data["Date"].notna().any():
        st.write(
            f"**From:** {data['Date'].min().strftime('%d %b %Y')}"
        )
        st.write(
            f"**To:** {data['Date'].max().strftime('%d %b %Y')}"
        )

    st.divider()

    st.caption("RetailBrain AI | Bake Bliss")


# --------------------------------------------------
# MAIN PAGES
# --------------------------------------------------

if page == "Sales Dashboard":

    dashboard_page(data)

elif page == "Ask RetailBrain AI":

    show_chat(data)
