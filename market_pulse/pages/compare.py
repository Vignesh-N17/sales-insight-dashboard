import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_stock_info, fetch_stock_history

# Set page config
st.set_page_config(
    page_title="Compare Stocks - MarketPulse",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page Title
st.markdown("<h1 style='color: #FFFFFF; font-weight: 700;'>Compare Stocks</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #787B86; font-size: 0.95rem; margin-top: -10px;'>Perform side-by-side performance overlays and fundamental ratio comparison.</p>", unsafe_allow_html=True)
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 5px; margin-bottom: 25px;'>", unsafe_allow_html=True)

# Helper formatting function
def format_large_number(num):
    if num is None or pd.isna(num) or num == 0:
        return "N/A"
    if num >= 1e12:
        return f"${num / 1e12:.2f}T"
    elif num >= 1e9:
        return f"${num / 1e9:.2f}B"
    elif num >= 1e6:
        return f"${num / 1e6:.2f}M"
    else:
        return f"${num:,.2f}"

# Stocks list management
default_list = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA', 'META']

# Allow entering custom tickers to append to multi-select
custom_input = st.text_input("Add Custom Ticker to watchlist (e.g. AMD, NFLX, JPM)", "").strip().upper()
if custom_input and custom_input not in default_list:
    default_list.append(custom_input)

# Multi-select stock list
selected_tickers = st.multiselect(
    "Select 2 to 5 Stocks to Compare",
    options=default_list,
    default=['AAPL', 'MSFT', 'GOOGL']
)

if len(selected_tickers) < 2 or len(selected_tickers) > 5:
    st.warning("⚠️ Please select between 2 and 5 stocks to perform the comparison.")
else:
    # 1. CHART OVERLAY
    st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>NORMALIZED PRICE PERFORMANCE OVERLAY</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #787B86; font-size: 0.85rem; margin-top: -10px;'>Tracks cumulative percentage return starting from 0% at the beginning of the period.</p>", unsafe_allow_html=True)
    
    chart_data = {}
    stock_infos = {}
    
    with st.spinner("Fetching data for selected stocks..."):
        for ticker in selected_tickers:
            try:
                # Fetch history and info
                df = fetch_stock_history(ticker, period=active_period)
                info = fetch_stock_info(ticker)
                
                # Check data exists
                if not df.empty and len(df) > 0:
                    chart_data[ticker] = df
                    stock_infos[ticker] = info
            except Exception as e:
                st.error(f"Failed to fetch data for {ticker}: {str(e)}")

    if len(chart_data) >= 2:
        # Create Plotly Line Chart
        fig = go.Figure()
        
        # Color palette for up to 5 lines
        colors = ['#00ff88', '#3399ff', '#ffaa00', '#ff33cc', '#00ffcc']
        
        for idx, (ticker, df) in enumerate(chart_data.items()):
            # Calculate normalized performance
            # formula: (price / start_price - 1) * 100
            start_price = df['Close'].iloc[0]
            norm_close = ((df['Close'] / start_price) - 1) * 100
            
            fig.add_trace(go.Scatter(
                x=df.index,
                y=norm_close,
                mode='lines',
                line=dict(color=colors[idx % len(colors)], width=2.5),
                name=ticker,
                hovertemplate=f"<b>{ticker}</b><br>Date: %{{x|%b %d, %Y}}<br>Return: %{{y:+.2f}}%<extra></extra>"
            ))
            
        fig.update_layout(
            height=450,
            margin=dict(l=50, r=30, t=10, b=10),
            xaxis=dict(
                title="Date",
                gridcolor='#1E2330',
                tickfont=dict(color='#787B86'),
                titlefont=dict(color='#FFFFFF')
            ),
            yaxis=dict(
                title="Normalized Return (%)",
                gridcolor='#1E2330',
                tickfont=dict(color='#787B86'),
                titlefont=dict(color='#FFFFFF'),
                zeroline=True,
                zerolinecolor='#FFFFFF',
                zerolinewidth=0.8
            ),
            paper_bgcolor='#0B0E14',
            plot_bgcolor='#131722',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(color='#D1D4DC', size=11)
            ),
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 2. METRICS COMPARISON GRID
        st.markdown("<br><h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>FUNDAMENTAL & PRICE METRICS</h3>", unsafe_allow_html=True)
        
        # Build custom HTML comparison table
        th_headers = "".join([f"<th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #FFFFFF;'>{t}</th>" for t in selected_tickers])
        
        # Rows data
        # We will loop through defined rows and pull values
        metrics_definitions = [
            ("Company Name", lambda t: stock_infos[t].get("name", "N/A"), "text"),
            ("Current Price", lambda t: f"${stock_infos[t].get('price', 0):,.2f}", "text"),
            ("Daily Change %", lambda t: stock_infos[t].get("change_pct", 0), "pct"),
            ("Market Capitalization", lambda t: format_large_number(stock_infos[t].get("marketCap")), "text"),
            ("P/E Ratio", lambda t: f"{stock_infos[t].get('peRatio'):.2f}" if stock_infos[t].get('peRatio') else "N/A", "text"),
            ("52-Week High", lambda t: f"${stock_infos[t].get('fiftyTwoWeekHigh', 0):,.2f}", "text"),
            ("52-Week Low", lambda t: f"${stock_infos[t].get('fiftyTwoWeekLow', 0):,.2f}", "text"),
            ("Sector", lambda t: stock_infos[t].get("sector", "N/A"), "text"),
            ("Industry", lambda t: stock_infos[t].get("industry", "N/A"), "text"),
        ]
        
        table_rows_html = ""
        for name, getter_fn, field_type in metrics_definitions:
            row_html = f"<tr><td style='padding: 10px; font-weight: 600; border-bottom: 1px solid #1E2330; color: #787B86;'>{name}</td>"
            for t in selected_tickers:
                val = getter_fn(t)
                if field_type == "pct":
                    sign = "+" if val >= 0 else ""
                    color = "#00ff88" if val >= 0 else "#ff4466"
                    td_val = f"<span style='color: {color}; font-weight: 600;'>{sign}{val:.2f}%</span>"
                else:
                    td_val = f"<span style='color: #FFFFFF;'>{val}</span>"
                row_html += f"<td style='padding: 10px; border-bottom: 1px solid #1E2330;'>{td_val}</td>"
            row_html += "</tr>"
            table_rows_html += row_html
            
        html_table = f"""
        <table style='width: 100%; border-collapse: collapse; background-color: #131722; border: 1px solid #2A2E39; text-align: left; font-size: 0.9rem;'>
            <thead>
                <tr style='background-color: #0F121C;'>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>METRIC</th>
                    {th_headers}
                </tr>
            </thead>
            <tbody>
                {table_rows_html}
            </tbody>
        </table>
        """
        
        st.markdown(html_table, unsafe_allow_html=True)
    else:
        st.error("Insufficient historical data fetched to draw comparison charts.")
