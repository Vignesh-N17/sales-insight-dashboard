import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_stock_info

# Set page config
st.set_page_config(
    page_title="Portfolio Tracker - MarketPulse",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page Title
st.markdown("<h1 style='color: #FFFFFF; font-weight: 700;'>Portfolio Tracker</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #787B86; font-size: 0.95rem; margin-top: -10px;'>Add stock holdings to calculate total cost, real-time market value, and performance metrics.</p>", unsafe_allow_html=True)
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 5px; margin-bottom: 25px;'>", unsafe_allow_html=True)

# 1. INITIALIZE PORTFOLIO SESSION STATE
if "portfolio" not in st.session_state:
    st.session_state.portfolio = [
        {"ticker": "AAPL", "quantity": 15.0, "buy_price": 172.50},
        {"ticker": "MSFT", "quantity": 10.0, "buy_price": 375.00},
        {"ticker": "NVDA", "quantity": 25.0, "buy_price": 118.00}
    ]

# 2. TWO-COLUMN LAYOUT
left_col, right_col = st.columns([2.2, 1])

# Fetch live stock data for portfolio
portfolio_data = []
total_cost = 0.0
total_value = 0.0

with st.spinner("Fetching live prices for holdings..."):
    for asset in st.session_state.portfolio:
        ticker = asset["ticker"]
        qty = asset["quantity"]
        buy_p = asset["buy_price"]
        
        # Calculate cost
        cost = qty * buy_p
        total_cost += cost
        
        # Fetch current price
        curr_p = buy_p # default fallback
        live_fetched = False
        try:
            info = fetch_stock_info(ticker)
            if info and info.get("price"):
                curr_p = info["price"]
                live_fetched = True
        except Exception:
            pass
            
        value = qty * curr_p
        total_value += value
        
        gain_val = value - cost
        gain_pct = (gain_val / cost * 100) if cost > 0 else 0.0
        
        portfolio_data.append({
            "Ticker": ticker,
            "Shares": qty,
            "Avg Buy Price": buy_p,
            "Total Cost": cost,
            "Live Price": curr_p,
            "Current Value": value,
            "Gain/Loss $": gain_val,
            "Gain/Loss %": gain_pct,
            "Live Status": "LIVE" if live_fetched else "STATIC (FALLBACK)"
        })

df_portfolio = pd.DataFrame(portfolio_data)

# Net summary statistics
net_gain = total_value - total_cost
net_gain_pct = (net_gain / total_cost * 100) if total_cost > 0 else 0.0
net_sign = "+" if net_gain >= 0 else ""
net_color = "#00ff88" if net_gain >= 0 else "#ff4466"
net_class = "gain-text" if net_gain >= 0 else "loss-text"

with left_col:
    # 3. METRIC CARDS
    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.metric("PORTFOLIO INVESTMENT COST", f"${total_cost:,.2f}")
    with mc2:
        st.metric("CURRENT PORTFOLIO VALUE", f"${total_value:,.2f}")
    with mc3:
        st.metric("TOTAL NET GAIN / LOSS", f"{net_sign}${net_gain:,.2f}", delta=f"{net_sign}{net_gain_pct:.2f}%")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 4. HOLDINGS TABLE (Custom HTML)
    st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>HOLDINGS SUMMARY</h3>", unsafe_allow_html=True)
    
    if df_portfolio.empty:
        st.markdown(
            """
            <div class='terminal-card' style='text-align: center; padding: 40px;'>
                <span style='color: #787B86;'>No assets in portfolio. Use the form on the right to add holdings.</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        table_rows = ""
        for idx, row in df_portfolio.iterrows():
            ticker = row["Ticker"]
            shares = row["Shares"]
            buy_p = row["Avg Buy Price"]
            cost = row["Total Cost"]
            live_p = row["Live Price"]
            val = row["Current Value"]
            gl_val = row["Gain/Loss $"]
            gl_pct = row["Gain/Loss %"]
            status = row["Live Status"]
            
            gl_sign = "+" if gl_val >= 0 else ""
            color = "#00ff88" if gl_val >= 0 else "#ff4466"
            status_style = "color: #00ff88; font-size: 0.7rem;" if status == "LIVE" else "color: #ffaa00; font-size: 0.7rem;"
            
            table_rows += f"""
            <tr>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; font-weight: 700; color: #FFFFFF;'>{ticker}</td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: #D1D4DC; font-family: Courier New, Courier, monospace;'>{shares:.2f}</td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: #D1D4DC; font-family: Courier New, Courier, monospace;'>${buy_p:,.2f}</td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: #D1D4DC; font-family: Courier New, Courier, monospace;'>${cost:,.2f}</td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: #D1D4DC; font-family: Courier New, Courier, monospace;'>
                    ${live_p:,.2f}<br><span style='{status_style}'>● {status}</span>
                </td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: #D1D4DC; font-family: Courier New, Courier, monospace;'>${val:,.2f}</td>
                <td style='padding: 10px; border-bottom: 1px solid #1E2330; color: {color}; font-weight: 600; font-family: Courier New, Courier, monospace;'>
                    {gl_sign}${gl_val:,.2f}<br>{gl_sign}{gl_pct:.2f}%
                </td>
            </tr>
            """
            
        html_table = f"""
        <table style='width: 100%; border-collapse: collapse; background-color: #131722; border: 1px solid #2A2E39; text-align: left; font-size: 0.9rem;'>
            <thead>
                <tr style='background-color: #0F121C;'>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>TICKER</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>SHARES</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>AVG COST</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>TOTAL COST</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>LIVE PRICE</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>MARKET VALUE</th>
                    <th style='padding: 12px; border-bottom: 2px solid #2A2E39; color: #787B86;'>NET RETURN</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>
        """
        st.markdown(html_table, unsafe_allow_html=True)
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # 5. ASSET ALLOCATION PIE CHART
    if not df_portfolio.empty and total_value > 0:
        st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>PORTFOLIO ASSET ALLOCATION</h3>", unsafe_allow_html=True)
        
        # Bloomberg colors
        allocation_colors = ['#00ff88', '#3399ff', '#ffaa00', '#ff33cc', '#00ffcc', '#ff4466', '#a0a0a0']
        
        fig_pie = px.pie(
            df_portfolio,
            values="Current Value",
            names="Ticker",
            hole=0.4,
            color_discrete_sequence=allocation_colors
        )
        
        fig_pie.update_traces(
            textposition='inside',
            textinfo='percent+label',
            marker=dict(line=dict(color='#0B0E14', width=2))
        )
        
        fig_pie.update_layout(
            height=320,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            legend=dict(
                font=dict(color='#D1D4DC')
            )
        )
        
        st.plotly_chart(fig_pie, use_container_width=True)

with right_col:
    # 6. ADD HOLDING FORM
    st.markdown("<div class='terminal-card'>", unsafe_allow_html=True)
    st.markdown("<div class='terminal-header'>ADD ASSET</div>", unsafe_allow_html=True)
    
    with st.form("add_asset_form", clear_on_submit=True):
        new_ticker = st.text_input("Stock Ticker (e.g. AMD, TSLA, AAPL)", placeholder="Enter ticker symbol...").strip().upper()
        new_shares = st.number_input("Number of Shares", min_value=0.0001, step=1.0, format="%.4f")
        new_price = st.number_input("Avg Purchase Price ($)", min_value=0.01, step=1.0, format="%.2f")
        
        submit_btn = st.form_submit_button("Log Transaction")
        
        if submit_btn:
            if not new_ticker:
                st.error("Please enter a valid stock symbol.")
            else:
                # Validate ticker is real by fetching history
                try:
                    # Fetching 1 day of data is a quick way to validate existence
                    test_info = fetch_stock_info(new_ticker)
                    if not test_info or not test_info.get("price"):
                        st.error(f"Ticker '{new_ticker}' not found. Please double check the symbol.")
                    else:
                        # Success, add to portfolio list
                        # If ticker already exists, merge it or append. Let's merge if average price updates.
                        # Wait, let's keep it simple: if asset exists, recalculate average cost and shares, or just replace it.
                        # Recalculating makes it a real portfolio tool!
                        exists = False
                        for asset in st.session_state.portfolio:
                            if asset["ticker"] == new_ticker:
                                total_qty = asset["quantity"] + new_shares
                                avg_buy = ((asset["quantity"] * asset["buy_price"]) + (new_shares * new_price)) / total_qty
                                asset["quantity"] = total_qty
                                asset["buy_price"] = avg_buy
                                exists = True
                                break
                        
                        if not exists:
                            st.session_state.portfolio.append({
                                "ticker": new_ticker,
                                "quantity": new_shares,
                                "buy_price": new_price
                            })
                            
                        st.success(f"Successfully logged {new_shares:.2f} shares of {new_ticker}!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Failed to validate ticker '{new_ticker}': {str(e)}")
                    
    st.markdown("</div>", unsafe_allow_html=True)

    # 7. REMOVE ASSET FORM
    if st.session_state.portfolio:
        st.markdown("<div class='terminal-card'>", unsafe_allow_html=True)
        st.markdown("<div class='terminal-header'>REMOVE ASSET</div>", unsafe_allow_html=True)
        
        tickers_list = [asset["ticker"] for asset in st.session_state.portfolio]
        selected_to_remove = st.selectbox("Select holding to liquidate", options=tickers_list)
        
        remove_btn = st.button("Delete Holding", type="primary")
        if remove_btn:
            # Recreate list without selected asset
            st.session_state.portfolio = [a for a in st.session_state.portfolio if a["ticker"] != selected_to_remove]
            st.success(f"Liquidated position in {selected_to_remove}!")
            st.rerun()
            
        st.markdown("</div>", unsafe_allow_html=True)
