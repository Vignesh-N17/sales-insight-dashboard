import streamlit as st
import pandas as pd
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_index_data, fetch_stock_info

# Set page config
st.set_page_config(
    page_title="MarketPulse - Stock Analytics Platform",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page title / Welcome banner
st.markdown(
    """
    <div style='background-color: #131722; padding: 25px; border-radius: 4px; border: 1px solid #2A2E39; margin-bottom: 25px;'>
        <h1 style='color: #FFFFFF; margin-top: 0; font-weight: 700; letter-spacing: 0.5px;'>Welcome to MarketPulse Terminal</h1>
        <p style='color: #D1D4DC; font-size: 1.1rem; max-width: 900px; margin-bottom: 0;'>
            A high-performance Bloomberg-style financial analytics dashboard. Track indices, run in-depth technical analysis on individual stocks, compare performance across assets, and manage your personal stock portfolio.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Indices summary at top of hub
indices_data = fetch_index_data()
if indices_data:
    st.markdown("<p style='font-size: 1.1rem; font-weight: 600; color: #FFFFFF; margin-bottom: 10px; letter-spacing: 0.5px;'>MAJOR INDICES SUMMARY</p>", unsafe_allow_html=True)
    cols = st.columns(3)
    for idx, (name, data) in enumerate(indices_data.items()):
        with cols[idx]:
            if data:
                price = f"{data['price']:,.2f}"
                chg_val = data['change_val']
                chg_pct = data['change_pct']
                sign = "+" if chg_val >= 0 else ""
                color_class = "gain-text" if chg_val >= 0 else "loss-text"
                
                st.markdown(
                    f"""
                    <div class='terminal-card' style='margin-bottom: 0;'>
                        <div style='font-size: 0.85rem; color: #787B86; font-weight: 600;'>{name.upper()}</div>
                        <div style='font-size: 1.8rem; font-weight: 700; color: #FFFFFF; font-family: Courier New, Courier, monospace; margin: 5px 0;'>{price}</div>
                        <div class='{color_class}' style='font-size: 1rem;'>{sign}{chg_val:,.2f} ({sign}{chg_pct:.2f}%)</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"""
                    <div class='terminal-card' style='margin-bottom: 0;'>
                        <div style='font-size: 0.85rem; color: #787B86;'>{name}</div>
                        <div style='color: #ff4466;'>Data Unavailable</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

# Quick grid for active stock and navigation directions
st.markdown("<br>", unsafe_allow_html=True)
c1, c2 = st.columns([2, 1])

with c1:
    st.markdown(
        f"""
        <div class='terminal-card' style='height: 100%;'>
            <div class='terminal-header'>QUICK NAVIGATION GUIDE</div>
            <div style='line-height: 2; color: #D1D4DC;'>
                👉 <b>Market Overview</b>: Comprehensive dashboard with stock performance grids, charts, and index statistics.<br>
                👉 <b>Stock Analysis</b>: Full deep-dive for the active stock (currently <b style='color: #00ff88;'>{active_stock}</b>) with candlestick charts, moving averages, and metrics.<br>
                👉 <b>Compare Stocks</b>: Side-by-side performance overlays and fundamental ratios comparison.<br>
                👉 <b>Technical Indicators</b>: Focused chart layouts for RSI, MACD, and Bollinger Bands.<br>
                👉 <b>Portfolio Tracker</b>: Log your stock purchases and track your net profit/loss and asset distribution.<br>
            </div>
            <p style='margin-top: 15px; color: #787B86; font-size: 0.9rem;'>
                <i>Use the sidebar to change the active stock ticker (currently <b style='color: #FFFFFF;'>{active_stock}</b>) and the time frame (currently <b style='color: #FFFFFF;'>{st.session_state.selected_period}</b>). These selections apply globally to all analysis and indicator charts.</i>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with c2:
    st.markdown("<div class='terminal-card' style='height: 100%;'>", unsafe_allow_html=True)
    st.markdown("<div class='terminal-header'>ACTIVE STOCK STATUS</div>", unsafe_allow_html=True)
    with st.spinner(f"Loading {active_stock}..."):
        try:
            info = fetch_stock_info(active_stock)
            price = f"${info['price']:,.2f}"
            chg_val = info['change_val']
            chg_pct = info['change_pct']
            sign = "+" if chg_val >= 0 else ""
            color_class = "gain-text" if chg_val >= 0 else "loss-text"
            
            st.markdown(
                f"""
                <div style='margin-bottom: 15px;'>
                    <span style='font-size: 1.3rem; font-weight: 700; color: #FFFFFF;'>{active_stock}</span><br>
                    <span style='color: #787B86; font-size: 0.9rem;'>{info['name']}</span>
                </div>
                <div style='margin-bottom: 15px;'>
                    <span style='font-size: 2.2rem; font-weight: 700; font-family: Courier New, Courier, monospace; color: #FFFFFF;'>{price}</span><br>
                    <span class='{color_class}' style='font-size: 1.1rem; font-weight: 600;'>{sign}${chg_val:,.2f} ({sign}{chg_pct:.2f}%)</span>
                </div>
                <div style='font-size: 0.85rem; border-top: 1px solid #2A2E39; padding-top: 15px; line-height: 1.6;'>
                    <span style='color: #787B86;'>Sector:</span> <span style='color: #FFFFFF;'>{info['sector']}</span><br>
                    <span style='color: #787B86;'>Industry:</span> <span style='color: #FFFFFF;'>{info['industry']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )
        except Exception as e:
            st.error(f"Error loading {active_stock}: {str(e)}")
    st.markdown("</div>", unsafe_allow_html=True)
