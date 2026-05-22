import streamlit as st
import os
from utils.data_loader import load_data, validate_data, inject_custom_css

# 1. Page Configuration (Must be the very first Streamlit command)
st.set_page_config(
    page_title="Sales Insight Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inject premium CSS styling
inject_custom_css()

# 3. Sidebar Brand Header
st.sidebar.markdown("""
<div style="padding: 10px 0px; text-align: center;">
    <h1 style="color: #6366f1; font-size: 24px; font-weight: 800; margin-bottom: 2px; letter-spacing: 0.5px;">
        SALES INSIGHT
    </h1>
    <p style="color: #94a3b8; font-size: 11px; font-weight: 600; text-transform: uppercase; margin-bottom: 20px; letter-spacing: 1px;">
        Prophet Forecasting Engine
    </p>
</div>
""", unsafe_allow_html=True)

# 4. Sidebar File Uploader & Data Management
st.sidebar.subheader("📁 Data Source")
uploaded_file = st.sidebar.file_uploader(
    "Upload Sales CSV", 
    type=["csv"], 
    help="Provide a CSV with columns: date, product, region, units_sold, revenue"
)

# Process data and manage session state
try:
    if uploaded_file is not None:
        # Load the uploaded file
        # We don't cache uploaded files dynamically directly using the same key, but load_data handles pandas reading.
        # To avoid caching issues with different files, load_data caches on file_source.
        df = load_data(uploaded_file)
        is_valid, err_msg = validate_data(df)
        if not is_valid:
            st.sidebar.error(f"CSV Format Error: {err_msg}")
            st.error(f"The uploaded file is not formatted correctly: {err_msg}")
            st.stop()
        st.sidebar.success("Custom sales data active!")
    else:
        # Load sample data
        df = load_data(None)
        st.sidebar.info("Using default sales_data.csv")

    # Store dataframe in session state for easy access by other pages
    st.session_state["sales_data"] = df

except Exception as e:
    st.sidebar.error(f"Error reading CSV: {str(e)}")
    st.error(f"An unexpected error occurred during data loading: {str(e)}")
    st.stop()

st.sidebar.markdown("---")

# 5. Define multi-page structure using st.Page and st.navigation
overview_page = st.Page("pages/overview.py", title="Overview", icon="📊", default=True)
products_page = st.Page("pages/products.py", title="Product Analysis", icon="🛍️")
regions_page = st.Page("pages/regions.py", title="Region Analysis", icon="🌍")
forecast_page = st.Page("pages/forecast.py", title="Forecasting", icon="📈")
export_page = st.Page("pages/export.py", title="Export", icon="📥")

# Define navigation categories for a professional corporate dashboard look
pg = st.navigation({
    "Dashboard": [overview_page, products_page, regions_page],
    "Analytics": [forecast_page],
    "Tools": [export_page]
})

# Run the page routing
pg.run()
