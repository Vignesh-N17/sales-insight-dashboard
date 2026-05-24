import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_index_data, fetch_stock_info

# Set page config
st.set_page_config(
    page_title="Market Overview - MarketPulse",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page Title
st.markdown("<h1 style='color: #FFFFFF; font-weight: 700;'>Market Overview</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #787B86; font-size: 0.95rem; margin-top: -10px;'>Global indices performance and summary of tech giants.</p>", unsafe_allow_html=True)

# 1. INDICES SPARKLINE SECTION
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 15px; margin-bottom: 25px;'>", unsafe_allow_html=True)
st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>MAJOR INDICES DETAIL</h3>", unsafe_allow_html=True)

indices_data = fetch_index_data()

if indices_data:
    cols = st.columns(3)
    for idx, (name, data) in enumerate(indices_data.items()):
        with cols[idx]:
            if data:
                price = data['price']
                chg_val = data['change_val']
                chg_pct = data['change_pct']
                sign = "+" if chg_val >= 0 else ""
                color = "#00ff88" if chg_val >= 0 else "#ff4466"
                color_class = "gain-text" if chg_val >= 0 else "loss-text"
                
                # Render index KPI card
                st.markdown(
                    f"""
                    <div class='terminal-card' style='margin-bottom: 10px;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <span style='font-size: 0.9rem; font-weight: 700; color: #FFFFFF;'>{name.upper()}</span>
                            <span class='{color_class}' style='font-size: 0.95rem; font-weight: 600;'>{sign}{chg_pct:.2f}%</span>
                        </div>
                        <div style='font-size: 2rem; font-weight: 700; color: #FFFFFF; font-family: Courier New, Courier, monospace; margin: 10px 0;'>{price:,.2f}</div>
                        <div style='color: #787B86; font-size: 0.85rem;'>Day Change: <span class='{color_class}'>{sign}{chg_val:,.2f}</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Render Sparkline Chart using Plotly
                df = data['df']
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['Close'],
                    mode='lines',
                    line=dict(color=color, width=2.5),
                    hovertemplate="Date: %{x|%b %d}<br>Price: %{y:,.2f}<extra></extra>"
                ))
                
                # Sleek mini-chart layout
                fig.update_layout(
                    height=130,
                    margin=dict(l=0, r=0, t=10, b=0),
                    xaxis=dict(
                        showgrid=False,
                        showline=False,
                        showticklabels=False,
                        zeroline=False
                    ),
                    yaxis=dict(
                        showgrid=False,
                        showline=False,
                        showticklabels=False,
                        zeroline=False
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False
                )
                
                st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            else:
                st.markdown(
                    f"""
                    <div class='terminal-card'>
                        <div style='font-weight: 700; color: #FFFFFF;'>{name}</div>
                        <div style='color: #ff4466;'>Failed to fetch data</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
else:
    st.warning("Indices data is currently unavailable.")

# 2. DEFAULT STOCKS GRID
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 25px; margin-bottom: 25px;'>", unsafe_allow_html=True)
st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>DEFAULT WATCHLIST STOCKS</h3>", unsafe_allow_html=True)

default_stocks = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA', 'META']
stock_summaries = []

# Fetch data for all default stocks
with st.spinner("Fetching watchlist data..."):
    for ticker in default_stocks:
        try:
            info = fetch_stock_info(ticker)
            stock_summaries.append((ticker, info))
        except Exception:
            stock_summaries.append((ticker, None))

# Render cards in columns (4 on row 1, 3 on row 2)
row1_cols = st.columns(4)
row2_cols = st.columns(3)

all_cols = row1_cols + row2_cols

for idx, (ticker, info) in enumerate(stock_summaries):
    col = all_cols[idx]
    with col:
        if info and info.get("price"):
            price = info['price']
            chg_val = info['change_val']
            chg_pct = info['change_pct']
            sign = "+" if chg_val >= 0 else ""
            color_class = "gain-text" if chg_val >= 0 else "loss-text"
            
            low_52w = info['fiftyTwoWeekLow']
            high_52w = info['fiftyTwoWeekHigh']
            
            # Calculate where the price is in the 52-week range (0 to 100)
            if high_52w > low_52w:
                range_pct = max(0.0, min(100.0, ((price - low_52w) / (high_52w - low_52w)) * 100))
            else:
                range_pct = 50.0
                
            st.markdown(
                f"""
                <div class='terminal-card' style='height: 250px;'>
                    <div style='display: flex; justify-content: space-between; align-items: start;'>
                        <div>
                            <span style='font-size: 1.2rem; font-weight: 700; color: #FFFFFF;'>{ticker}</span><br>
                            <span style='font-size: 0.75rem; color: #787B86;'>{info['name'][:22]}</span>
                        </div>
                        <span class='{color_class}' style='font-size: 0.95rem; font-weight: 600;'>{sign}{chg_pct:.2f}%</span>
                    </div>
                    <div style='font-size: 1.8rem; font-weight: 700; color: #FFFFFF; font-family: Courier New, Courier, monospace; margin: 15px 0 10px 0;'>
                        ${price:,.2f}
                    </div>
                    <div style='font-size: 0.8rem; color: #D1D4DC; margin-bottom: 20px;'>
                        Change: <span class='{color_class}'>{sign}${chg_val:,.2f}</span>
                    </div>
                    <div style='border-top: 1px solid #2A2E39; padding-top: 10px;'>
                        <div style='font-size: 0.75rem; color: #787B86; display: flex; justify-content: space-between; margin-bottom: 4px;'>
                            <span>52W L: ${low_52w:,.1f}</span>
                            <span>52W H: ${high_52w:,.1f}</span>
                        </div>
                        <div style='background-color: #2A2E39; height: 6px; border-radius: 3px; width: 100%; position: relative;'>
                            <div style='background-color: #00ff88; height: 6px; border-radius: 3px; width: {range_pct:.1f}%; position: absolute; left: 0; top: 0;'></div>
                        </div>
                        <div style='text-align: center; font-size: 0.7rem; color: #787B86; margin-top: 5px;'>
                            Current position: {range_pct:.1f}% of 52W range
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div class='terminal-card' style='height: 250px;'>
                    <span style='font-size: 1.2rem; font-weight: 700; color: #FFFFFF;'>{ticker}</span>
                    <div style='color: #ff4466; margin-top: 50px; text-align: center;'>Failed to load stock data</div>
                </div>
                """,
                unsafe_allow_html=True
            )

# 3. PERFORMANCE RANKINGS
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 25px; margin-bottom: 25px;'>", unsafe_allow_html=True)
st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>DAILY PERFORMANCE COMPARISON</h3>", unsafe_allow_html=True)

ranking_data = []
for ticker, info in stock_summaries:
    if info and info.get("change_pct") is not None:
        ranking_data.append({
            "Stock": ticker,
            "Return %": info["change_pct"],
            "Price": info["price"]
        })

if ranking_data:
    df_ranking = pd.DataFrame(ranking_data).sort_values(by="Return %", ascending=True)
    
    # Assign color code
    df_ranking['Color'] = df_ranking['Return %'].apply(lambda x: '#00ff88' if x >= 0 else '#ff4466')
    
    # Plot using Plotly Express
    fig_rank = px.bar(
        df_ranking,
        y="Stock",
        x="Return %",
        orientation='h',
        text=df_ranking['Return %'].apply(lambda x: f"{x:+.2f}%"),
        color="Return %",
        color_continuous_scale=[[0, '#ff4466'], [0.5, '#2A2E39'], [1, '#00ff88']],
        # midpoint at 0
        range_color=[-max(df_ranking['Return %'].abs())-0.5, max(df_ranking['Return %'].abs())+0.5]
    )
    
    fig_rank.update_traces(
        textposition='outside',
        textfont=dict(color='#FFFFFF', size=11, family='Courier New'),
        marker_line_color='#2A2E39',
        marker_line_width=1,
        width=0.6
    )
    
    fig_rank.update_layout(
        height=320,
        margin=dict(l=50, r=50, t=10, b=10),
        xaxis=dict(
            title="Daily Change (%)",
            gridcolor='#1E2330',
            zerolinecolor='#FFFFFF',
            zerolinewidth=1,
            tickfont=dict(color='#787B86'),
            titlefont=dict(color='#FFFFFF')
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color='#FFFFFF', size=12, family='Courier New')
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        coloraxis_showscale=False
    )
    
    st.plotly_chart(fig_rank, use_container_width=True, config={'displayModeBar': False})
else:
    st.warning("No ranking data available.")
