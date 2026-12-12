from datetime import datetime, timedelta
import pandas as pd  # Optional: makes table formatting clean (pip install pandas)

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
        "Gann Harmonic": [687.0, 343.5, 172.0, 730.5]  # Includes 2-yr cycle (730.5d)
    },
    "Jupiter": {
        "Heliocentric (Sidereal)": [4332.6],
        "Geocentric / Synodic": [398.88],
        "Gann Harmonic": [12 * 365.25, 6 * 365.25, 3 * 365.25]  # 12y, 6y, 3y
    },
    "Saturn": {
        "Heliocentric (Sidereal)": [10759.0],
        "Geocentric / Synodic": [378.09],
        "Gann Harmonic": [30 * 365.25, 15 * 365.25, 7.5 * 365.25]  # 30y, 15y, 7.5y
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

def calculate_planetary_cycles(assets: dict, reference_date_str: str = None, lookahead_days: int = 90):
    """
    Calculates upcoming and recent planetary cycle dates from natal/listing dates.
    
    :param assets: Dict of {"Symbol/Name": "YYYY-MM-DD"}
    :param reference_date_str: Date to scan from (defaults to today)
    :param lookahead_days: Filter upcoming cycles within X days (set to None to see all)
    """
    ref_date = datetime.strptime(reference_date_str, "%Y-%m-%d") if reference_date_str else datetime.now()
    results = []

    for asset_name, natal_str in assets.items():
        natal_date = datetime.strptime(natal_str, "%Y-%m-%d")
        days_elapsed = (ref_date - natal_date).days

        if days_elapsed < 0:
            continue

        for body, categories in CYCLES.items():
            for category, periods in categories.items():
                for period in periods:
                    # Find which cycle repetition we are currently in
                    completed_cycles = int(days_elapsed // period)
                    next_cycle_num = completed_cycles + 1
                    
                    next_date = natal_date + timedelta(days=round(next_cycle_num * period))
                    days_away = (next_date - ref_date).days

                    if lookahead_days is None or (0 <= days_away <= lookahead_days):
                        results.append({
                            "Asset": asset_name,
                            "Natal Date": natal_str,
                            "Body": body,
                            "Cycle Type": category,
                            "Period (Days)": round(period, 2),
                            "Cycle #": f"{next_cycle_num}x",
                            "Upcoming Cycle Date": next_date.strftime("%Y-%m-%d"),
                            "Days Left": days_away
                        })

    df = pd.DataFrame(results)
    if not df.empty:
        df = df.sort_values(by=["Upcoming Cycle Date", "Asset"]).reset_index(drop=True)
    return df

# =====================================================================
# 2. ENTER YOUR INDICES & STOCKS WITH THEIR NATAL / LISTING DATES HERE
# =====================================================================
my_portfolio = {
    "Nifty 50 (Base Date)": "1995-11-03",      # Nifty 50 historical base date
    "Nifty 50 (Launch Date)": "1996-04-22",    # Nifty 50 official launch date
    "Bank Nifty": "2000-01-01",                # Bank Nifty base date
    "Reliance Industries": "1977-11-29",       # NSE/BSE IPO listing
    "TCS": "2004-08-25",                       # NSE listing date
    "HDFC Bank": "1995-05-19"                  # NSE listing date
}

# Run scan for all cycles hitting within the next 60 days from today
upcoming_cycles = calculate_planetary_cycles(
    assets=my_portfolio,
    reference_date_str=None,  # Uses today's date automatically; or pass "2026-12-12"
    lookahead_days=60         # Change to None if you want every single cycle regardless of date
)

# Print full table
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

print(upcoming_cycles.to_string(index=False))

# Optional: Export directly to Excel or CSV for charting/filtering
# upcoming_cycles.to_csv("planetary_cycle_dates.csv", index=False)