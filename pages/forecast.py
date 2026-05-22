import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils.forecaster import generate_forecast
from utils.data_loader import render_kpi_card

def run():
    if "sales_data" not in st.session_state:
        st.warning("No data found in session state. Please check the sidebar load status.")
        return

    df = st.session_state["sales_data"]

    # Page Header
    st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="font-size: 32px; font-weight: 700; color: #f8fafc; margin-bottom: 5px;">
            Predictive Forecasting
        </h1>
        <p style="color: #94a3b8; font-size: 16px; margin: 0;">
            Project future sales revenue using machine learning models built on historical trends and seasonality.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Injected page-specific CSS for card highlights
    st.markdown("""
    <style>
        #forecast-positive {
            border-left: 4px solid #6366f1;
        }
    </style>
    """, unsafe_allow_html=True)

    # 1. Forecasting Parameters (Sidebar or page top. Let's make it a nice row at the top)
    st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc; margin-bottom: 15px;'>Model Parameters</h3>", unsafe_allow_html=True)
    
    col_prod, col_horizon = st.columns([1.5, 1])
    
    with col_prod:
        products = ["Total Sales"] + list(df['product'].unique())
        selected_product = st.selectbox(
            "Target Segment",
            options=products,
            help="Select the product line or total sales aggregate to forecast."
        )
        
    with col_horizon:
        horizon = st.radio(
            "Forecast Horizon",
            options=[30, 60, 90],
            format_func=lambda x: f"{x} Days",
            horizontal=True,
            help="Choose the projection time frame."
        )

    # Run Forecasting
    with st.spinner("Training Prophet model and generating projections..."):
        try:
            forecast, historical = generate_forecast(df, selected_product, horizon)
            # Store in session state for export page
            st.session_state["last_forecast"] = forecast
            st.session_state["last_forecast_product"] = selected_product
            st.session_state["last_forecast_horizon"] = horizon
        except Exception as e:
            st.error(f"Error during forecasting: {str(e)}")
            st.info("Ensure the historical data has enough date coverage and is properly formatted.")
            return

    # Split forecast into historical fit and future projection
    max_hist_date = historical['ds'].max()
    forecast_hist = forecast[forecast['ds'] <= max_hist_date]
    forecast_future = forecast[forecast['ds'] > max_hist_date]

    # 2. Render Forecast Insights
    st.markdown("<br><h3 style='font-size: 18px; font-weight:600; color:#f8fafc; margin-bottom: 15px;'>Forecast Insights</h3>", unsafe_allow_html=True)
    
    # Calculate Insights
    total_proj_revenue = forecast_future['yhat'].sum()
    avg_daily_revenue = forecast_future['yhat'].mean()
    
    # Peak date
    peak_row = forecast_future.loc[forecast_future['yhat'].idxmax()]
    peak_date = peak_row['ds'].strftime("%b %d, %Y")
    peak_value = peak_row['yhat']
    
    # Growth project: Avg of future vs Avg of last 30 historical days
    last_30_hist = historical.sort_values(by='ds').tail(30)['y'].mean()
    if last_30_hist > 0:
        proj_growth = ((avg_daily_revenue - last_30_hist) / last_30_hist) * 100
        proj_growth_str = f"{proj_growth:+.1f}% vs last 30d"
    else:
        proj_growth_str = "N/A"

    col_i1, col_i2, col_i3, col_i4 = st.columns(4)
    with col_i1:
        render_kpi_card("Projected Revenue", f"${total_proj_revenue:,.2f}", f"Cumulative for next {horizon} days", "forecast-positive")
    with col_i2:
        render_kpi_card("Avg Daily Revenue", f"${avg_daily_revenue:,.2f}", "Projected daily mean", "forecast-positive")
    with col_i3:
        render_kpi_card("Projected Peak", f"${peak_value:,.2f}", f"Expected on {peak_date}", "forecast-positive")
    with col_i4:
        render_kpi_card("Model Trend Shift", proj_growth_str, "Comparison to recent history", "forecast-positive")

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Create the Beautiful Plotly Chart
    st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc; margin-bottom: 10px;'>Forecast Chart & Confidence Intervals</h3>", unsafe_allow_html=True)
    
    fig = go.Figure()

    # A. Historical Actuals (Scatter points + thin line in gray)
    fig.add_trace(go.Scatter(
        x=historical['ds'],
        y=historical['y'],
        name='Actual Sales',
        mode='lines+markers',
        line=dict(color='#64748b', width=1),
        marker=dict(size=4, color='#475569'),
        hovertemplate="<b>Date:</b> %{x|%b %d, %Y}<br><b>Actual:</b> $%{y:,.2f}<extra></extra>"
    ))

    # B. Confidence Interval Shaded Band (Future only)
    fig.add_trace(go.Scatter(
        x=forecast_future['ds'],
        y=forecast_future['yhat_lower'],
        mode='lines',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast_future['ds'],
        y=forecast_future['yhat_upper'],
        fill='tonexty',
        fillcolor='rgba(99, 102, 241, 0.15)',
        mode='lines',
        line=dict(width=0),
        name='95% Confidence Band',
        showlegend=True,
        hoverinfo='skip'
    ))

    # C. Historical Fit (Dashed Indigo)
    fig.add_trace(go.Scatter(
        x=forecast_hist['ds'],
        y=forecast_hist['yhat'],
        name='Historical Fit',
        mode='lines',
        line=dict(color='#818cf8', width=2, dash='dot'),
        hovertemplate="<b>Date:</b> %{x|%b %d, %Y}<br><b>Model Fit:</b> $%{y:,.2f}<extra></extra>"
    ))

    # D. Future Forecast (Solid Bright Indigo)
    fig.add_trace(go.Scatter(
        x=forecast_future['ds'],
        y=forecast_future['yhat'],
        name='Future Forecast',
        mode='lines',
        line=dict(color='#6366f1', width=3),
        hovertemplate="<b>Date:</b> %{x|%b %d, %Y}<br><b>Forecast:</b> $%{y:,.2f}<br>Range: $%{customdata[0]:,.2f} - $%{customdata[1]:,.2f}<extra></extra>",
        customdata=forecast_future[['yhat_lower', 'yhat_upper']].values
    ))

    # Layout modifications
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.05)',
            tickfont=dict(color='#94a3b8'),
            title_text=""
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.05)',
            tickfont=dict(color='#94a3b8'),
            title_text="Revenue ($)"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#94a3b8')
        ),
        hovermode='x unified',
        margin=dict(l=0, r=0, t=10, b=0),
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

# Run the page
run()
