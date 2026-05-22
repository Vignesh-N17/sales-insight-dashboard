import pandas as pd
import numpy as np
import streamlit as st
from prophet import Prophet
import logging

# Set Prophet logging to warning to avoid polluting the terminal
logging.getLogger('prophet').setLevel(logging.WARNING)
logging.getLogger('cmdstanpy').setLevel(logging.WARNING)

@st.cache_data
def generate_forecast(df, product_selection="Total Sales", horizon_days=30):
    """
    Fits Facebook Prophet model on historical daily sales and projects future sales.
    
    Parameters:
    - df: The sales DataFrame
    - product_selection: "Total Sales" (all products) or a specific product name
    - horizon_days: Number of days to forecast into the future (30, 60, 90)
    
    Returns:
    - forecast: DataFrame containing ds, yhat, yhat_lower, yhat_upper
    - historical: DataFrame of aggregated historical sales (ds, y)
    """
    # 1. Filter and aggregate historical data
    if product_selection == "Total Sales":
        # Group by date and sum revenue across all products/regions
        historical = df.groupby('date')['revenue'].sum().reset_index()
    else:
        # Filter by product, group by date and sum revenue
        p_df = df[df['product'] == product_selection]
        historical = p_df.groupby('date')['revenue'].sum().reset_index()
        
    # 2. Prepare data for Prophet: columns must be 'ds' and 'y'
    historical_prophet = historical.rename(columns={'date': 'ds', 'revenue': 'y'})
    
    # Ensure ds is datetime
    historical_prophet['ds'] = pd.to_datetime(historical_prophet['ds'])
    
    # 3. Fit Prophet model
    # We enable weekly and yearly seasonality, disable daily as we have daily-level observations.
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        interval_width=0.95  # 95% confidence interval
    )
    
    model.fit(historical_prophet)
    
    # 4. Create future dataframe
    future = model.make_future_dataframe(periods=horizon_days, include_history=True)
    
    # 5. Predict
    forecast = model.predict(future)
    
    # Keep only relevant columns for simplicity
    keep_cols = ['ds', 'yhat', 'yhat_lower', 'yhat_upper', 'trend']
    forecast = forecast[keep_cols]
    
    # Return forecast and historical
    return forecast, historical_prophet
