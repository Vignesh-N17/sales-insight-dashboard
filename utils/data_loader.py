import os
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta

# Define product pricing, baseline sales, and annual growth rates
PRODUCTS_INFO = {
    "Horizon Pro": {"price": 150.0, "base_sales": 20, "growth": 0.10},
    "Quantum Lite": {"price": 49.0, "base_sales": 35, "growth": 0.05},
    "Apex Enterprise": {"price": 1200.0, "base_sales": 3, "growth": 0.15},
    "Nova Core": {"price": 250.0, "base_sales": 12, "growth": 0.20},
    "Stellar Elite": {"price": 599.0, "base_sales": 6, "growth": 0.08}
}

REGIONS_INFO = {
    "East": 1.2,
    "West": 1.1,
    "North": 0.9,
    "South": 0.8
}

def generate_sample_data(filepath="data/sales_data.csv"):
    """Generates 2 years of synthetic sales data with trends and seasonality."""
    # Ensure directory exists
    dir_name = os.path.dirname(filepath)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    
    np.random.seed(42)  # For reproducible results
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    delta = end_date - start_date
    
    data = []
    
    # Pre-generate dates to iterate
    for i in range(delta.days + 1):
        curr_date = start_date + timedelta(days=i)
        day_of_week = curr_date.weekday()  # 0 = Monday, 6 = Sunday
        day_of_year = curr_date.timetuple().tm_yday
        
        # Seasonality factors
        # 1. Weekly seasonality: weekends have lower sales
        weekly_factor = 1.15 if day_of_week < 4 else (1.25 if day_of_week == 4 else (0.75 if day_of_week == 5 else 0.6))
        
        # 2. Yearly seasonality: peak in Nov-Dec (shopping season), dip in Jul-Aug
        yearly_angle = 2 * np.pi * (day_of_year / 365.0)
        yearly_factor = 1.0 + 0.15 * np.sin(yearly_angle - np.pi/2)  # Dip in summer, rise in winter
        if curr_date.month in [11, 12]:
            yearly_factor += 0.25  # Holiday boost
        elif curr_date.month in [7, 8]:
            yearly_factor -= 0.1   # Summer slump
            
        # 3. Overall time growth factor (linear growth over time)
        days_fraction = i / 730.0  # From 0.0 to 1.0
        
        for product, p_info in PRODUCTS_INFO.items():
            price = p_info["price"]
            base = p_info["base_sales"]
            growth_rate = p_info["growth"]
            
            # Growth multiplier: e.g. if growth_rate is 0.10, growth is from 1.0 to 1.20 over 2 years
            product_growth = 1.0 + (growth_rate * 2.0) * days_fraction
            
            for region, r_factor in REGIONS_INFO.items():
                # Combine factors
                expected_units = base * r_factor * weekly_factor * yearly_factor * product_growth
                
                # Add noise
                noise_std = max(1.5, expected_units * 0.18)
                units = int(np.round(np.random.normal(expected_units, noise_std)))
                units = max(0, units)
                
                revenue = round(units * price, 2)
                
                data.append({
                    "date": curr_date.strftime("%Y-%m-%d"),
                    "product": product,
                    "region": region,
                    "units_sold": units,
                    "revenue": revenue
                })
                
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)
    return df

@st.cache_data
def load_data(file_source=None):
    """
    Loads data from file_source (could be a file-like object from st.file_uploader or a path).
    If file_source is None, loads default sample data (generating it if missing).
    """
    # Use absolute path resolving or relative to current workspace
    default_path = os.path.join("data", "sales_data.csv")
    
    if file_source is None:
        if not os.path.exists(default_path):
            df = generate_sample_data(default_path)
        else:
            df = pd.read_csv(default_path)
    else:
        df = pd.read_csv(file_source)
        
    # Convert date to datetime
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        
    return df

def validate_data(df):
    """
    Validates that the dataframe has the required columns and types.
    Returns (is_valid, error_message).
    """
    required_cols = ["date", "product", "region", "units_sold", "revenue"]
    
    # Check columns
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        return False, f"Missing required columns: {', '.join(missing_cols)}"
        
    # Check date column
    try:
        pd.to_datetime(df["date"])
    except Exception:
        return False, "Column 'date' could not be parsed as date. Format should be YYYY-MM-DD."
        
    # Check numeric columns
    if not pd.api.types.is_numeric_dtype(df["units_sold"]):
        return False, "Column 'units_sold' must be numeric."
        
    if not pd.api.types.is_numeric_dtype(df["revenue"]):
        return False, "Column 'revenue' must be numeric."
        
    # Check if dataframe is empty
    if df.empty:
        return False, "The uploaded dataset is empty."
        
    return True, ""

def inject_custom_css():
    """Injects high-end professional dark theme styling to Streamlit UI."""
    st.markdown("""
    <style>
        /* Modern Font and Background tweaks */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Glassmorphism KPI Card styling */
        .kpi-card {
            background: rgba(30, 41, 59, 0.45);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
            transition: all 0.3s ease-in-out;
            margin-bottom: 20px;
        }
        
        .kpi-card:hover {
            transform: translateY(-5px);
            border: 1px solid rgba(99, 102, 241, 0.4);
            box-shadow: 0 12px 40px 0 rgba(99, 102, 241, 0.15);
        }
        
        .kpi-title {
            color: #94a3b8;
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            margin-bottom: 8px;
        }
        
        .kpi-value {
            color: #f8fafc;
            font-size: 28px;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin-bottom: 4px;
        }
        
        .kpi-subtext {
            color: #64748b;
            font-size: 12px;
            font-weight: 400;
        }
        
        /* Sidebar styling customisations */
        [data-testid="stSidebar"] {
            background-color: #0b0f19;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }
        
        /* Interactive button styles */
        div.stButton > button:first-child {
            background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 24px;
            font-weight: 600;
            box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.4);
            transition: all 0.2s ease-in-out;
            width: 100%;
        }
        
        div.stButton > button:first-child:hover {
            background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%);
            box-shadow: 0 6px 20px 0 rgba(99, 102, 241, 0.6);
            transform: translateY(-1px);
        }
        
        /* Metric display adjustments */
        [data-testid="stMetricValue"] {
            font-size: 2rem !important;
            font-weight: 700 !important;
        }
        
        /* Hide default Streamlit decoration line */
        div[data-testid="stDecoration"] {
            background-image: linear-gradient(90deg, #6366f1, #ec4899) !important;
            height: 3px !important;
        }
        
        /* Darker container backgrounds */
        .stAlert {
            background-color: rgba(30, 41, 59, 0.3) !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-radius: 12px !important;
        }
    </style>
    """, unsafe_allow_html=True)

def render_kpi_card(title, value, subtext="", card_id=""):
    """HTML renderer for premium KPI cards."""
    st.markdown(f"""
    <div class="kpi-card" id="{card_id}">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-subtext">{subtext}</div>
    </div>
    """, unsafe_allow_html=True)
