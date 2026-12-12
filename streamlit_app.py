import streamlit as st
import pandas as pd
from datetime import timedelta, date

# Page configuration
st.set_page_config(
    page_title="Planetary & Gann Cycle Calculator",
    page_icon="🪐",
    layout="wide"
)

# 1. Planetary & Gann Cycle Definitions (in exact Earth days, using 365.25 days/year)
CYCLES = {
    "Moon": {
        "Heliocentric (Sidereal)": [27.32],
        "Geocentric / Synodic": [29.53],
        "Gann Harmonic": [28.0, 14.0, 7.0, 3.5]
    },
    "Mercury": {
        "Heliocentric (Sidereal)": [87.97],
        "Geocentric / Synodic": [115.88],
        "Gann Harmonic": [88.0, 90.0, 44.0, 22.0]
    },
    "Venus": {
        "Heliocentric (Sidereal)": [224.70],
        "Geocentric / Synodic": [583.92],
        "Gann Harmonic": [225.0, 144.0, 112.5]
    },
    "Earth / Sun": {
        "Heliocentric (Sidereal)": [365.25],
        "Geocentric / Synodic": [365.25],
        "Gann Harmonic": [360.0, 180.0, 90.0, 45.0]
    },
    "Mars": {
        "Heliocentric (Sidereal)": [686.98],
        "Geocentric / Synodic": [779.94],
        "Gann Harmonic": [687.0, 343.5, 172.0, 730.5]
    },
    "Jupiter": {
        "Heliocentric (Sidereal)": [4332.6],
        "Geocentric / Synodic": [398.88],
        "Gann Harmonic": [12 * 365.25, 6 * 365.25, 3 * 365.25]
    },
    "Saturn": {
        "Heliocentric (Sidereal)": [10759.0],
        "Geocentric / Synodic": [378.09],
        "Gann Harmonic": [30 * 365.25, 15 * 365.25, 7.5 * 365.25]
    },
    "Uranus": {
        "Heliocentric (Sidereal)": [30681.0],
        "Geocentric / Synodic": [369.66],
        "Gann Harmonic": [84 * 365.25, 42 * 365.25, 21 * 365.25, 7 * 365.25]
    },
    "Neptune": {
        "Heliocentric (Sidereal)": [60190.0],
        "Geocentric / Synodic": [367.49],
        "Gann Harmonic": [165 * 365.25, 82.5 * 365.25, 41.25 * 365.25]
    },
    "Pluto": {
        "Heliocentric (Sidereal)": [90582.0],
        "Geocentric / Synodic": [366.73],
        "Gann Harmonic": [248 * 365.25, 124 * 365.25, 62 * 365.25]
    },
    "Lunar Nodes (Rahu/Ketu)": {
        "Heliocentric (Sidereal)": [],
        "Geocentric / Synodic": [6798.0],
        "Gann Harmonic": [18.6 * 365.25, 9.3 * 365.25]
    }
}

# Default Portfolio
DEFAULT_ASSETS = {
    "Nifty 50 (Base Date)": date(1995, 11, 3),
    "Nifty 50 (Launch Date)": date(1996, 4, 22),
    "Bank Nifty": date(2000, 1, 1),
    "Reliance Industries": date(1977, 11, 29),
    "TCS": date(2004, 8, 25),
    "HDFC Bank": date(1995, 5, 19)
}

if "portfolio" not in st.session_state:
    st.session_state.portfolio = DEFAULT_ASSETS.copy()

# --- Header ---
st.title("🪐 Planetary & Gann Cycle Date Calculator")
st.markdown("Calculate upcoming **Heliocentric**, **Geocentric/Synodic**, and **Gann Harmonic** time cycle dates from any stock or index natal/listing date.")

# --- Sidebar Controls ---
with st.sidebar:
    st.header("⚙️ Scan Settings")
    ref_date = st.date_input("Reference Scan Date", value=date.today())

    use_lookahead = st.checkbox("Filter by Lookahead Window", value=True)
    lookahead_days = st.slider("Lookahead Days", min_value=7, max_value=365, value=60) if use_lookahead else None

    st.divider()
    st.subheader("Filter Cycles")
    selected_bodies = st.multiselect(
        "Planetary Bodies",
        options=list(CYCLES.keys()),
        default=list(CYCLES.keys())
    )
    selected_categories = st.multiselect(
        "Cycle Categories",
        options=["Heliocentric (Sidereal)", "Geocentric / Synodic", "Gann Harmonic"],
        default=["Heliocentric (Sidereal)", "Geocentric / Synodic", "Gann Harmonic"]
    )

# --- Add / Manage Stocks Section ---
with st.expander("➕ Add or Manage Stocks & Indices", expanded=False):
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        new_name = st.text_input("Stock / Index Name", placeholder="e.g., Infosys")
    with col2:
        new_date = st.date_input(
            "Natal / Listing Date",
            value=date(1993, 6, 14),
            min_value=date(1800, 1, 1),
            max_value=date.today()
        )
    with col3:
        st.write("")
        st.write("")
        if st.button("Add Asset", use_container_width=True):
            if new_name.strip():
                st.session_state.portfolio[new_name.strip()] = new_date
                st.success(f"Added {new_name.strip()}")
            else:
                st.warning("Enter an asset name.")

    st.markdown("**Active Watchlist:**")
    selected_assets = st.multiselect(
        "Select assets to include in scan",
        options=list(st.session_state.portfolio.keys()),
        default=list(st.session_state.portfolio.keys())
    )

# --- Calculation Engine ---
def calculate_cycles(assets_dict, ref_dt, lookahead, bodies_filter, cat_filter):
    results = []
    for asset_name, natal_dt in assets_dict.items():
        days_elapsed = (ref_dt - natal_dt).days
        if days_elapsed < 0:
            continue

        for body, categories in CYCLES.items():
            if body not in bodies_filter:
                continue
            for category, periods in categories.items():
                if category not in cat_filter:
                    continue
                for period in periods:
                    completed_cycles = int(days_elapsed // period)
                    next_cycle_num = completed_cycles + 1
                    last_date = natal_dt + timedelta(days=round(completed_cycles * period))
                    next_date = natal_dt + timedelta(days=round(next_cycle_num * period))
                    days_away = (next_date - ref_dt).days

                    if lookahead is None or (0 <= days_away <= lookahead):
                        results.append({
                            "Asset": asset_name,
                            "Natal Date": natal_dt.strftime("%Y-%m-%d"),
                            "Body": body,
                            "Cycle Type": category,
                            "Period (Days)": round(period, 2),
                            "Last Cycle Date": last_date.strftime("%Y-%m-%d"),
                            "Cycle #": f"{next_cycle_num}x",
                            "Upcoming Cycle Date": next_date.strftime("%Y-%m-%d"),
                            "Days Left": days_away
                        })

    df = pd.DataFrame(results)
    if not df.empty:
        df = df.sort_values(by=["Upcoming Cycle Date", "Asset"]).reset_index(drop=True)
    return df

# --- Run Calculation & Display Results ---
filtered_portfolio = {k: st.session_state.portfolio[k] for k in selected_assets}

df_results = calculate_cycles(
    filtered_portfolio,
    ref_date,
    lookahead_days,
    selected_bodies,
    selected_categories
)

st.subheader(f"📅 Cycle Dates ({len(df_results)} matches found)")

if df_results.empty:
    st.info("No planetary cycles fall within your selected filters. Try increasing the Lookahead Days or unchecking the filter.")
else:
    st.dataframe(df_results, use_container_width=True, hide_index=True)

    csv_data = df_results.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Results as CSV",
        data=csv_data,
        file_name=f"planetary_cycles_{ref_date.strftime('%Y_%m_%d')}.csv",
        mime="text/csv"
    )
