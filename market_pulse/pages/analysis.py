import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_stock_info, fetch_stock_history
from utils.indicators import calculate_technical_indicators

# Set page config
st.set_page_config(
    page_title="Stock Analysis - MarketPulse",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page Title
st.markdown(f"<h1 style='color: #FFFFFF; font-weight: 700;'>Stock Analysis: <span style='color: #00ff88;'>{active_stock}</span></h1>", unsafe_allow_html=True)

# Helper function to format large numbers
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

def format_volume(num):
    if num is None or pd.isna(num) or num == 0:
        return "N/A"
    if num >= 1e9:
        return f"{num / 1e9:.2f}B"
    elif num >= 1e6:
        return f"{num / 1e6:.2f}M"
    elif num >= 1e3:
        return f"{num / 1e3:.2f}K"
    else:
        return f"{num:,.0f}"

# Fetch stock data
try:
    with st.spinner(f"Loading data for {active_stock}..."):
        info = fetch_stock_info(active_stock)
        df_raw = fetch_stock_history(active_stock, period=active_period)
        
        # Calculate technical indicators
        df = calculate_technical_indicators(df_raw)
        
    # 1. KPI CARDS SECTION
    st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 5px; margin-bottom: 20px;'>", unsafe_allow_html=True)
    
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    
    price = info["price"]
    chg_val = info["change_val"]
    chg_pct = info["change_pct"]
    sign = "+" if chg_val >= 0 else ""
    color_class = "gain-text" if chg_val >= 0 else "loss-text"
    
    with c1:
        st.metric(label="CURRENT PRICE", value=f"${price:,.2f}", delta=f"{sign}${chg_val:,.2f} ({sign}{chg_pct:.2f}%)")
    with c2:
        low_52 = info["fiftyTwoWeekLow"]
        high_52 = info["fiftyTwoWeekHigh"]
        st.metric(label="52 WEEK RANGE", value=f"${low_52:,.2f} - ${high_52:,.2f}")
    with c3:
        st.metric(label="MARKET CAP", value=format_large_number(info["marketCap"]))
    with c4:
        pe = info["peRatio"]
        pe_str = f"{pe:.2f}" if pe and not pd.isna(pe) else "N/A"
        st.metric(label="P/E RATIO", value=pe_str)
    with c5:
        vol = info["volume"]
        st.metric(label="VOLUME", value=format_volume(vol))
    with c6:
        avg_vol = info["averageVolume"]
        ratio = (vol / avg_vol) * 100 if vol and avg_vol else 0
        ratio_str = f"{ratio:.1f}%" if ratio else "N/A"
        st.metric(label="VOLUME VS AVG (30D)", value=format_volume(avg_vol), delta=f"{ratio_str} of Avg", delta_color="off" if ratio < 100 else "normal")

    # 2. CHARTS SECTION
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Toggle technical indicators
    st.markdown("<p style='font-size: 0.9rem; font-weight: 600; color: #FFFFFF;'>CHART OVERLAYS</p>", unsafe_allow_html=True)
    chk_cols = st.columns(5)
    with chk_cols[0]:
        show_sma20 = st.checkbox("SMA 20", value=True)
    with chk_cols[1]:
        show_sma50 = st.checkbox("SMA 50", value=False)
    with chk_cols[2]:
        show_sma200 = st.checkbox("SMA 200", value=False)
    with chk_cols[3]:
        show_ema20 = st.checkbox("EMA 20", value=False)
    with chk_cols[4]:
        show_bb = st.checkbox("Bollinger Bands", value=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Creating Subplots: Row 1 = Candlestick, Row 2 = Volume
    fig = make_subplots(
        rows=2, cols=1, 
        shared_xaxes=True, 
        row_heights=[0.75, 0.25], 
        vertical_spacing=0.03
    )
    
    # Trace 1: Candlestick (OHLC)
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price',
        increasing_line_color='#00ff88',
        decreasing_line_color='#ff4466',
        increasing_fillcolor='rgba(0,255,136,0.3)',
        decreasing_fillcolor='rgba(255,68,102,0.3)'
    ), row=1, col=1)
    
    # Overlay Bollinger Bands (add first so they reside in background)
    if show_bb and 'BB_Upper' in df.columns and not df['BB_Upper'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['BB_Upper'],
            line=dict(color='rgba(255, 255, 255, 0.15)', width=1),
            name='BB Upper',
            showlegend=True
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df['BB_Lower'],
            line=dict(color='rgba(255, 255, 255, 0.15)', width=1),
            fill='tonexty',
            fillcolor='rgba(255, 255, 255, 0.02)',
            name='BB Lower',
            showlegend=True
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df['BB_Middle'],
            line=dict(color='rgba(255, 170, 0, 0.4)', width=1.2, dash='dash'),
            name='BB Mid',
            showlegend=True
        ), row=1, col=1)
        
    # Overlay MAs
    if show_sma20 and 'SMA_20' in df.columns and not df['SMA_20'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['SMA_20'],
            line=dict(color='#ffaa00', width=1.5),
            name='SMA 20'
        ), row=1, col=1)
        
    if show_sma50 and 'SMA_50' in df.columns and not df['SMA_50'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['SMA_50'],
            line=dict(color='#3399ff', width=1.5),
            name='SMA 50'
        ), row=1, col=1)
        
    if show_sma200 and 'SMA_200' in df.columns and not df['SMA_200'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['SMA_200'],
            line=dict(color='#ff33cc', width=1.5),
            name='SMA 200'
        ), row=1, col=1)
        
    if show_ema20 and 'EMA_20' in df.columns and not df['EMA_20'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['EMA_20'],
            line=dict(color='#00ffcc', width=1.5, dash='dot'),
            name='EMA 20'
        ), row=1, col=1)

    # Trace 2: Volume Bars
    fig.add_trace(go.Bar(
        x=df.index,
        y=df['Volume'],
        marker_color=df['Volume_Color'],
        name='Volume',
        opacity=0.85
    ), row=2, col=1)
    
    # Styling and custom Bloomberg colors
    fig.update_layout(
        height=550,
        margin=dict(l=50, r=30, t=10, b=10),
        xaxis2=dict(
            title="Date",
            gridcolor='#1E2330',
            tickfont=dict(color='#787B86'),
            titlefont=dict(color='#FFFFFF')
        ),
        xaxis=dict(
            gridcolor='#1E2330',
            rangeslider_visible=False  # Hide rangeslider to reduce clutter
        ),
        yaxis=dict(
            title="Price ($)",
            gridcolor='#1E2330',
            tickfont=dict(color='#787B86'),
            titlefont=dict(color='#FFFFFF'),
            side="left"
        ),
        yaxis2=dict(
            title="Volume",
            gridcolor='#1E2330',
            tickfont=dict(color='#787B86'),
            titlefont=dict(color='#FFFFFF'),
            side="left"
        ),
        paper_bgcolor='#0B0E14',
        plot_bgcolor='#131722',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#D1D4DC', size=10)
        ),
        hovermode="x unified"
    )
    
    st.plotly_chart(fig, use_container_width=True)

    # 3. COMPANY SUMMARY & NEWS SENTIMENT SECTION
    st.markdown("<br><hr style='border-top: 1px solid #2A2E39; margin-top: 10px; margin-bottom: 25px;'>", unsafe_allow_html=True)
    
    left_col, right_col = st.columns([1, 1])
    
    with left_col:
        st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>COMPANY PROFILE</h3>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class='terminal-card' style='height: 380px; overflow-y: auto;'>
                <div style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 5px;'>{info['name']}</div>
                <div style='font-size: 0.85rem; color: #787B86; margin-bottom: 15px;'>
                    Sector: <b style='color:#FFFFFF'>{info['sector']}</b> &nbsp;|&nbsp; 
                    Industry: <b style='color:#FFFFFF'>{info['industry']}</b>
                </div>
                <p style='color: #D1D4DC; font-size: 0.9rem; line-height: 1.6;'>
                    {info['summary']}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with right_col:
        st.markdown("<h3 style='color: #FFFFFF; font-weight: 600; letter-spacing: 0.5px;'>NEWS SENTIMENT (MOCK)</h3>", unsafe_allow_html=True)
        
        # Fake news feeds tailored to the active ticker
        mock_news = [
            {
                "title": f"{active_stock} Reports Strong Q1 Earnings, Beats Wall Street Expectations",
                "source": "Bloomberg News",
                "time": "2 hours ago",
                "sentiment": "positive",
                "sentiment_text": "BULLISH",
                "summary": f"Analysts cite increased margin efficiency and strong consumer demand for {active_stock}'s core products as the main growth drivers."
            },
            {
                "title": "Regulatory Headwinds Loom for Major Tech Sector Holdings",
                "source": "Reuters",
                "time": "6 hours ago",
                "sentiment": "negative",
                "sentiment_text": "BEARISH",
                "summary": "Proposed anti-trust oversight may impact acquisitions and vertical integration strategies in the medium-term."
            },
            {
                "title": f"Institutional Holdings in {active_stock} Remain Stable Amid Market Volatility",
                "source": "MarketWatch",
                "time": "1 day ago",
                "sentiment": "neutral",
                "sentiment_text": "NEUTRAL",
                "summary": "Form 13F filings show hedge fund positioning has remained largely unchanged during the recent macroeconomic consolidation phase."
            }
        ]
        
        st.markdown("<div style='height: 380px; overflow-y: auto;'>", unsafe_allow_html=True)
        for article in mock_news:
            sent_class = f"sentiment-{article['sentiment']}"
            badge_color = "#00ff88" if article['sentiment'] == "positive" else "#ff4466" if article['sentiment'] == "negative" else "#ffaa00"
            st.markdown(
                f"""
                <div class='news-card {sent_class}'>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;'>
                        <span style='font-size: 0.75rem; color: #787B86; font-weight: 600;'>{article['source']} &bull; {article['time']}</span>
                        <span style='font-size: 0.75rem; font-weight: 700; color: {badge_color}; border: 1px solid {badge_color}; padding: 1px 6px; border-radius: 2px;'>{article['sentiment_text']}</span>
                    </div>
                    <div style='font-size: 0.95rem; font-weight: 700; color: #FFFFFF; margin-bottom: 6px; line-height: 1.3;'>
                        {article['title']}
                    </div>
                    <div style='font-size: 0.85rem; color: #D1D4DC; line-height: 1.4;'>
                        {article['summary']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

except Exception as e:
    st.markdown(
        f"""
        <div class='terminal-card' style='border: 1px solid #ff4466; margin-top: 30px;'>
            <h3 style='color: #ff4466; margin-top:0;'>Data Fetching Error</h3>
            <p style='color: #D1D4DC;'>
                Could not load stock data for ticker <b>{active_stock}</b>. This might be due to:
            </p>
            <ul style='color: #D1D4DC; line-height: 1.6;'>
                <li>An invalid or mistyped stock symbol (e.g. use AAPL instead of APPLE).</li>
                <li>Temporary network connectivity issues with the yfinance API.</li>
                <li>The ticker being delisted or not available in the public database.</li>
            </ul>
            <p style='color: #787B86; margin-bottom: 0;'>
                Details: {str(e)}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
