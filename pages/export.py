import streamlit as st
import pandas as pd

def run():
    # Header
    st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="font-size: 32px; font-weight: 700; color: #f8fafc; margin-bottom: 5px;">
            Export Projections
        </h1>
        <p style="color: #94a3b8; font-size: 16px; margin: 0;">
            Review tabular forecast data, customize output settings, and export results for offline reporting.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Check if forecast data is in session state
    if "last_forecast" not in st.session_state:
        st.markdown("""
        <div style="background-color: rgba(30, 41, 59, 0.45); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 12px; padding: 30px; text-align: center; margin-top: 20px;">
            <h3 style="color: #f8fafc; font-size: 20px; margin-bottom: 10px;">No Active Forecast Found</h3>
            <p style="color: #94a3b8; font-size: 14px; margin-bottom: 20px;">
                You must select a segment and generate a forecast first before you can export results.
            </p>
        </div>
        """, unsafe_allow_html=True)
        return

    # Retrieve from session state
    forecast = st.session_state["last_forecast"]
    product = st.session_state["last_forecast_product"]
    horizon = st.session_state["last_forecast_horizon"]
    df_raw = st.session_state["sales_data"]

    # Calculate split point to separate future from history
    max_hist_date = pd.to_datetime(df_raw['date']).max()
    forecast['ds'] = pd.to_datetime(forecast['ds'])

    # Let the user configure the scope of the export
    st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc; margin-bottom: 15px;'>Export Configurations</h3>", unsafe_allow_html=True)
    
    col_scope, col_btn = st.columns([2, 1])
    
    with col_scope:
        scope = st.radio(
            "Export Scope",
            options=["Future Projections Only", "Combined (Historical Fit + Future Projections)"],
            help="Choose whether to export only the forecasted days or include the historical model fit."
        )

    # Filter based on scope
    if scope == "Future Projections Only":
        export_df = forecast[forecast['ds'] > max_hist_date].copy()
        file_suffix = f"forecast_only_{horizon}d"
    else:
        export_df = forecast.copy()
        file_suffix = f"combined_{horizon}d"

    # Rename columns for client readability
    export_df = export_df.rename(columns={
        'ds': 'Date',
        'yhat': 'Forecasted_Revenue',
        'yhat_lower': 'Lower_Bound_Confidence',
        'yhat_upper': 'Upper_Bound_Confidence',
        'trend': 'Underlying_Trend'
    })

    # Select columns to export
    cols_to_export = ['Date', 'Forecasted_Revenue', 'Lower_Bound_Confidence', 'Upper_Bound_Confidence', 'Underlying_Trend']
    export_df = export_df[cols_to_export]
    
    # Sort by date
    export_df = export_df.sort_values(by='Date')

    # Convert Date column to string date format YYYY-MM-DD
    export_df['Date'] = export_df['Date'].dt.strftime('%Y-%m-%d')

    # Prepare download data
    csv_data = export_df.to_csv(index=False).encode('utf-8')
    filename = f"sales_forecast_{product.lower().replace(' ', '_')}_{file_suffix}.csv"

    with col_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True) # spacing
        st.download_button(
            label="📥 Download CSV Dataset",
            data=csv_data,
            file_name=filename,
            mime='text/csv',
            help="Click to save the generated forecast table as a CSV file on your local machine."
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Render Preview
    st.markdown(f"<h3 style='font-size: 18px; font-weight:600; color:#f8fafc; margin-bottom: 10px;'>Dataset Preview ({len(export_df)} rows)</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='color: #94a3b8; font-size: 14px; margin-bottom: 15px;'>Active forecast segment: <b>{product}</b> | Horizon: <b>{horizon} Days</b></p>", unsafe_allow_html=True)

    st.dataframe(
        export_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.TextColumn("Date", help="Calendar date of sales"),
            "Forecasted_Revenue": st.column_config.NumberColumn(
                "Forecasted Revenue ($)",
                format="$%,.2f",
                help="Point prediction of sales revenue"
            ),
            "Lower_Bound_Confidence": st.column_config.NumberColumn(
                "Lower Bound ($)",
                format="$%,.2f",
                help="95% probability lower boundary"
            ),
            "Upper_Bound_Confidence": st.column_config.NumberColumn(
                "Upper Bound ($)",
                format="$%,.2f",
                help="95% probability upper boundary"
            ),
            "Underlying_Trend": st.column_config.NumberColumn(
                "Trend ($)",
                format="$%,.2f",
                help="De-seasonalized underlying growth trend line"
            )
        }
    )

# Run the page
run()
