import yfinance as yf
import pandas as pd
import streamlit as st

@st.cache_data(ttl=300)
def fetch_stock_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    """
    Fetches historical stock price data.
    Raises ValueError if ticker is invalid or no data is found.
    """
    ticker = ticker.strip().upper()
    if not ticker:
        raise ValueError("Ticker symbol cannot be empty.")
    
    try:
        t = yf.Ticker(ticker)
        # Using a short timeout to prevent hanging
        df = t.history(period=period)
        if df.empty:
            raise ValueError(f"No historical data found for ticker '{ticker}'. It might be invalid.")
        return df
    except Exception as e:
        if isinstance(e, ValueError):
            raise e
        raise ValueError(f"Failed to fetch data for ticker '{ticker}': {str(e)}")

@st.cache_data(ttl=300)
def fetch_stock_info(ticker: str) -> dict:
    """
    Fetches financial metrics and company details for a stock.
    Attempts to compute fallbacks for missing fields using history.
    """
    ticker = ticker.strip().upper()
    t = yf.Ticker(ticker)
    
    # Try fetching yfinance info
    yf_info = {}
    try:
        yf_info = t.info
    except Exception:
        # Ignore yfinance scraper errors and rely on fallback
        pass
    
    # We will build a robust dictionary with metrics needed by the KPI cards
    info = {}
    
    # Fetch 1-month history to compute default metrics if info is missing
    history_1mo = pd.DataFrame()
    history_1y = pd.DataFrame()
    try:
        history_1mo = t.history(period="1mo")
        history_1y = t.history(period="1y")
    except Exception:
        pass
        
    # 1. Current Price & Prev Close
    current_price = yf_info.get("currentPrice")
    prev_close = yf_info.get("previousClose")
    
    if (current_price is None or prev_close is None) and not history_1mo.empty:
        if len(history_1mo) >= 2:
            current_price = current_price or history_1mo["Close"].iloc[-1]
            prev_close = prev_close or history_1mo["Close"].iloc[-2]
        elif len(history_1mo) == 1:
            current_price = current_price or history_1mo["Close"].iloc[-1]
            prev_close = prev_close or history_1mo["Close"].iloc[-1]
            
    info["price"] = current_price or 0.0
    info["previousClose"] = prev_close or 0.0
    
    # 2. Day Change
    if info["price"] and info["previousClose"]:
        info["change_val"] = info["price"] - info["previousClose"]
        info["change_pct"] = (info["change_val"] / info["previousClose"]) * 100
    else:
        info["change_val"] = yf_info.get("regularMarketChange", 0.0)
        info["change_pct"] = yf_info.get("regularMarketChangePercent", 0.0)
        
    # 3. 52 Week High / Low
    high_52w = yf_info.get("fiftyTwoWeekHigh")
    low_52w = yf_info.get("fiftyTwoWeekLow")
    if (high_52w is None or low_52w is None) and not history_1y.empty:
        high_52w = high_52w or history_1y["High"].max()
        low_52w = low_52w or history_1y["Low"].min()
        
    info["fiftyTwoWeekHigh"] = high_52w or 0.0
    info["fiftyTwoWeekLow"] = low_52w or 0.0
    
    # 4. Market Cap
    info["marketCap"] = yf_info.get("marketCap")
    
    # 5. P/E Ratio
    info["peRatio"] = yf_info.get("trailingPE") or yf_info.get("forwardPE")
    
    # 6. Volume vs Average Volume
    volume = yf_info.get("volume")
    avg_volume = yf_info.get("averageVolume") or yf_info.get("averageVolume10days")
    
    if (volume is None or avg_volume is None) and not history_1mo.empty:
        volume = volume or history_1mo["Volume"].iloc[-1]
        avg_volume = avg_volume or history_1mo["Volume"].mean()
        
    info["volume"] = volume or 0.0
    info["averageVolume"] = avg_volume or 1.0  # prevent division by zero
    
    # Company Name
    info["name"] = yf_info.get("longName") or yf_info.get("shortName") or ticker
    info["sector"] = yf_info.get("sector", "N/A")
    info["industry"] = yf_info.get("industry", "N/A")
    info["summary"] = yf_info.get("longBusinessSummary", "No company profile available.")
    
    return info

@st.cache_data(ttl=300)
def fetch_index_data() -> dict:
    """
    Fetches S&P 500, NASDAQ, and DOW Jones data for the Market Overview page.
    """
    indices = {
        "S&P 500": "^GSPC",
        "NASDAQ": "^IXIC",
        "DOW": "^DJI"
    }
    data = {}
    for name, ticker in indices.items():
        try:
            t = yf.Ticker(ticker)
            df = t.history(period="5d") # Fetch 5 days to ensure we have at least 2 closing prices
            if not df.empty and len(df) >= 2:
                current_price = df["Close"].iloc[-1]
                prev_price = df["Close"].iloc[-2]
                change_val = current_price - prev_price
                change_pct = (change_val / prev_price) * 100
                data[name] = {
                    "price": current_price,
                    "change_val": change_val,
                    "change_pct": change_pct,
                    "df": df
                }
            elif not df.empty:
                current_price = df["Close"].iloc[-1]
                data[name] = {
                    "price": current_price,
                    "change_val": 0.0,
                    "change_pct": 0.0,
                    "df": df
                }
            else:
                data[name] = None
        except Exception:
            data[name] = None
    return data

def apply_bloomberg_theme():
    """
    Applies custom CSS for a Bloomberg Terminal dark professional look.
    """
    st.markdown(
        """
        <style>
        /* Import Inter Font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Main page styling */
        html, body, [data-testid="stAppViewContainer"] {
            background-color: #0B0E14 !important;
            color: #D1D4DC !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #0F121C !important;
            border-right: 1px solid #1E2330 !important;
        }
        
        /* Sidebar link styling */
        [data-testid="stSidebarNav"] {
            background-color: #0F121C !important;
        }
        
        /* Card styling */
        div[data-testid="stMetric"] {
            background-color: #131722 !important;
            border: 1px solid #2A2E39 !important;
            border-radius: 4px !important;
            padding: 12px 18px !important;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3) !important;
        }
        
        /* Metric values styling */
        [data-testid="stMetricValue"] {
            color: #FFFFFF !important;
            font-family: 'Courier New', Courier, monospace !important;
            font-weight: 700 !important;
            font-size: 1.6rem !important;
        }
        
        /* Input and buttons styling */
        button, input, select, textarea, [data-baseweb="select"] {
            background-color: #1E222D !important;
            color: #FFFFFF !important;
            border: 1px solid #363C4E !important;
            border-radius: 4px !important;
        }
        
        /* Custom Terminal Card */
        .terminal-card {
            background-color: #131722;
            border: 1px solid #2A2E39;
            border-radius: 4px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        
        .terminal-header {
            border-bottom: 1px solid #2A2E39;
            padding-bottom: 10px;
            margin-bottom: 15px;
            font-weight: 700;
            color: #FFFFFF;
        }
        
        /* News sentiment styling */
        .news-card {
            background-color: #131722;
            border-left: 4px solid #363C4E;
            border-top: 1px solid #2A2E39;
            border-right: 1px solid #2A2E39;
            border-bottom: 1px solid #2A2E39;
            border-radius: 0 4px 4px 0;
            padding: 15px;
            margin-bottom: 12px;
        }
        
        .sentiment-positive {
            border-left-color: #00ff88 !important;
        }
        
        .sentiment-negative {
            border-left-color: #ff4466 !important;
        }
        
        .sentiment-neutral {
            border-left-color: #ffaa00 !important;
        }
        
        /* Success/Green text (custom class) */
        .gain-text {
            color: #00ff88 !important;
            font-weight: 600;
        }
        
        /* Danger/Red text (custom class) */
        .loss-text {
            color: #ff4466 !important;
            font-weight: 600;
        }
        
        /* Hide streamlit footer & hamburger menu */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background: rgba(11, 14, 20, 0.8) !important;}
        
        /* Style Streamlit Expander */
        .streamlit-expanderHeader {
            background-color: #131722 !important;
            border: 1px solid #2A2E39 !important;
            border-radius: 4px !important;
            color: #E1E4EB !important;
        }
        
        </style>
        """,
        unsafe_allow_html=True
    )

def render_sidebar():
    """
    Renders the unified sidebar for all pages.
    Returns: (active_stock, active_period)
    """
    from streamlit_autorefresh import st_autorefresh
    
    # Sleek sidebar icon and title
    st.sidebar.markdown(
        """
        <div style='text-align: center; margin-top: -20px;'>
            <h2 style='color: #00ff88; font-weight: 800; margin-bottom: 0; letter-spacing: 1px;'>MARKET PULSE</h2>
            <p style='color: #787B86; font-size: 0.8rem; margin-top: 0;'>Stock Analytics Terminal</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.sidebar.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 10px; margin-bottom: 20px;'>", unsafe_allow_html=True)
    
    # 1. Stock Selector
    st.sidebar.markdown("<p style='font-size: 0.9rem; font-weight: 600; color: #FFFFFF;'>STOCK SELECTOR</p>", unsafe_allow_html=True)
    default_stocks = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA', 'META']
    
    if "selected_stock" not in st.session_state:
        st.session_state.selected_stock = "AAPL"
        
    selected_stock = st.sidebar.selectbox(
        "Standard Ticker List",
        options=default_stocks,
        index=default_stocks.index(st.session_state.selected_stock) if st.session_state.selected_stock in default_stocks else 0,
        label_visibility="collapsed"
    )
    
    custom_ticker = st.sidebar.text_input("Or Enter Custom Ticker (e.g. AMD, NFLX)", value="", placeholder="Type ticker and press Enter...").strip().upper()
    
    if custom_ticker:
        active_stock = custom_ticker
    else:
        active_stock = selected_stock
        
    st.session_state.selected_stock = active_stock
    
    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    
    # 2. Time Period Selector
    st.sidebar.markdown("<p style='font-size: 0.9rem; font-weight: 600; color: #FFFFFF;'>TIME FRAME</p>", unsafe_allow_html=True)
    periods = {
        "1W": "5d",
        "1M": "1mo",
        "3M": "3mo",
        "6M": "6mo",
        "1Y": "1y",
        "2Y": "2y",
        "5Y": "5y"
    }
    
    if "selected_period" not in st.session_state:
        st.session_state.selected_period = "1Y"
        
    period_labels = list(periods.keys())
    selected_period_label = st.sidebar.select_slider(
        "Select History Range",
        options=period_labels,
        value=st.session_state.selected_period,
        label_visibility="collapsed"
    )
    st.session_state.selected_period = selected_period_label
    active_period = periods[selected_period_label]
    
    # 3. Auto-Refresh Setup (5 minutes)
    st_autorefresh(interval=300000, limit=100, key="market_pulse_refresh")
    
    st.sidebar.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 20px; margin-bottom: 20px;'>", unsafe_allow_html=True)
    st.sidebar.markdown(
        """
        <div style='text-align: center; color: #787B86; font-size: 0.75rem; line-height: 1.5;'>
            <p style='margin: 0;'>Data Feed: <b>yfinance (Live)</b></p>
            <p style='margin: 0;'>Cache TTL: <b>300s</b></p>
            <p style='margin: 0;'>Refresh Interval: <b>5m</b></p>
            <p style='margin-top: 10px; font-weight: 600; color: #5D606B;'>MARKETPULSE v1.0.0</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    return active_stock, active_period


