import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates technical indicators for a given stock history DataFrame.
    Adds new columns to the DataFrame and returns it.
    Required columns: 'Close', 'High', 'Low', 'Open', 'Volume'.
    """
    # Create a copy to avoid modifying the original data
    df = df.copy()
    
    # Ensure there is enough data for calculations
    if len(df) < 5:
        # Not enough data for indicators
        return df

    close = df['Close']
    
    # 1. Simple Moving Averages (SMA) 20, 50, 200
    if len(df) >= 20:
        df['SMA_20'] = SMAIndicator(close=close, window=20).sma_indicator()
    else:
        df['SMA_20'] = np.nan
        
    if len(df) >= 50:
        df['SMA_50'] = SMAIndicator(close=close, window=50).sma_indicator()
    else:
        df['SMA_50'] = np.nan
        
    if len(df) >= 200:
        df['SMA_200'] = SMAIndicator(close=close, window=200).sma_indicator()
    else:
        df['SMA_200'] = np.nan

    # 2. Exponential Moving Averages (EMA) 20
    if len(df) >= 20:
        df['EMA_20'] = EMAIndicator(close=close, window=20).ema_indicator()
    else:
        df['EMA_20'] = np.nan

    # 3. Relative Strength Index (RSI) 14
    if len(df) >= 14:
        df['RSI_14'] = RSIIndicator(close=close, window=14).rsi()
    else:
        df['RSI_14'] = np.nan

    # 4. Moving Average Convergence Divergence (MACD) 12, 26, 9
    if len(df) >= 26:
        macd_indicator = MACD(close=close, window_slow=26, window_fast=12, window_sign=9)
        df['MACD'] = macd_indicator.macd()
        df['MACD_Signal'] = macd_indicator.macd_signal()
        df['MACD_Hist'] = macd_indicator.macd_diff()
    else:
        df['MACD'] = np.nan
        df['MACD_Signal'] = np.nan
        df['MACD_Hist'] = np.nan

    # 5. Bollinger Bands (20 period, 2 std deviations)
    if len(df) >= 20:
        bb = BollingerBands(close=close, window=20, window_dev=2)
        df['BB_Upper'] = bb.bollinger_hband()
        df['BB_Middle'] = bb.bollinger_mavg()
        df['BB_Lower'] = bb.bollinger_lband()
    else:
        df['BB_Upper'] = np.nan
        df['BB_Middle'] = np.nan
        df['BB_Lower'] = np.nan

    # 6. Volume bars color code
    # Green (up day) if Close >= Open, otherwise Red (down day)
    # yfinance history includes 'Open' and 'Close'
    df['Volume_Color'] = np.where(df['Close'] >= df['Open'], '#00ff88', '#ff4466')

    return df
