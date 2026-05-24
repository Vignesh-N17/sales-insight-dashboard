# MarketPulse - Stock Analytics Platform

A complete, high-performance Bloomberg-style financial analytics dashboard built with Python and Streamlit. This application tracks stock market metrics, computes technical indicators, overlays performance, and manages a mock transaction portfolio.

## Key Features

- **Market Overview**: Sparkline visualizations of global indices (S&P 500, NASDAQ, DOW Jones) and a horizontal summary grid of default watchlist assets with color-coded daily returns and 52-week price range indicators.
- **Stock Analysis**: In-depth individual asset evaluation showing critical fundamental ratios (P/E ratio, Market Cap, Volume vs Average Volume) combined with a dual-pane interactive Candlestick & Volume chart. Includes collapsible Bloomberg-style mock news feeds with positive, neutral, and negative sentiment badges.
- **Compare Stocks**: Side-by-side performance overlays displaying normalized percentage returns (comparing cumulative gains/losses starting from 0%) and custom tables comparing key financial ratios of 2 to 5 stocks.
- **Technical Indicators**: Stacked, synchronized Plotly charts highlighting price trends, Bollinger Bands, Relative Strength Index (RSI 14) with overbought/oversold levels, and Moving Average Convergence Divergence (MACD 12, 26, 9) histograms. Includes a live interpretation panel.
- **Portfolio Tracker**: Live transaction log where you can record buy shares and average prices. The tool fetches real-time prices to calculate total cost, current market value, and net portfolio profits/losses alongside asset allocation pie charts.
- **Auto-Refresh**: Live data refreshes automatically every 5 minutes using `streamlit-autorefresh` to keep metrics synchronized during trading hours.
- **Elegant Dark Theme**: Customized CSS overrides Streamlit's default components to mirror a premium financial terminal interface with high-contrast neon green for gains (`#00ff88`) and neon red for losses (`#ff4466`).

## File Structure

```text
market_pulse/
├── app.py
├── pages/
│   ├── overview.py
│   ├── analysis.py
│   ├── compare.py
│   ├── indicators.py
│   └── portfolio.py
├── utils/
│   ├── stock_fetcher.py
│   └── indicators.py
├── requirements.txt
└── README.md
```

## Setup & Installation

### Prerequisites

Ensure you have **Python 3.8 to 3.12** installed on your system.

### Step 1: Navigate to Project Directory

Open a terminal or command prompt and change directories to the `market_pulse` folder:

```bash
cd market_pulse
```

### Step 2: Create a Virtual Environment (Recommended)

Create and activate a virtual environment to manage dependencies:

**On Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

Install all the required Python libraries using `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Step 4: Launch the Dashboard

Run the Streamlit application:

```bash
streamlit run app.py
```

Streamlit will compile the application and open it in your default web browser (typically at `http://localhost:8501`).

---

*MarketPulse utilizes Yahoo Finance (`yfinance`) for data fetching, which is free and does not require an API key.*
