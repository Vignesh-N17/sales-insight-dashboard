import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.stock_fetcher import apply_bloomberg_theme, render_sidebar, fetch_stock_info, fetch_stock_history
from utils.indicators import calculate_technical_indicators

# Set page config
st.set_page_config(
    page_title="Technical Indicators - MarketPulse",
    layout="wide",
    page_icon="📈"
)

# Apply Bloomberg theme styling
apply_bloomberg_theme()

# Render unified sidebar
active_stock, active_period = render_sidebar()

# Page Title
st.markdown(f"<h1 style='color: #FFFFFF; font-weight: 700;'>Technical Indicators: <span style='color: #00ff88;'>{active_stock}</span></h1>", unsafe_allow_html=True)
st.markdown("<hr style='border-top: 1px solid #2A2E39; margin-top: 5px; margin-bottom: 25px;'>", unsafe_allow_html=True)

try:
    with st.spinner(f"Calculating technical indicators for {active_stock}..."):
        df_raw = fetch_stock_history(active_stock, period=active_period)
        df = calculate_technical_indicators(df_raw)
        info = fetch_stock_info(active_stock)
        
    c1, c2 = st.columns([3, 1])
    
    with c1:
        # Check if we have enough data to display indicators
        if len(df) < 26:
            st.warning("⚠️ Insufficient historical data to calculate indicator signals. Try selecting a longer timeframe in the sidebar.")
        else:
            # Create a 3-row subplot (Price/BB, RSI, MACD)
            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                row_heights=[0.5, 0.25, 0.25],
                vertical_spacing=0.03,
                subplot_titles=(
                    f"<b>{active_stock} CLOSE PRICE & BOLLINGER BANDS</b>",
                    "<b>RELATIVE STRENGTH INDEX (RSI 14)</b>",
                    "<b>MACD (12, 26, 9)</b>"
                )
            )
            
            # --- SUBPLOT 1: PRICE & BOLLINGER BANDS ---
            # 1. Close Price Line
            fig.add_trace(go.Scatter(
                x=df.index, y=df['Close'],
                mode='lines',
                line=dict(color='#FFFFFF', width=2),
                name='Close Price',
                hovertemplate="Price: $%{{y:,.2f}}<extra></extra>"
            ), row=1, col=1)
            
            # 2. Bollinger Bands
            if 'BB_Upper' in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['BB_Upper'],
                    line=dict(color='rgba(0, 255, 136, 0.25)', width=1),
                    name='BB Upper',
                    showlegend=True
                ), row=1, col=1)
                
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['BB_Lower'],
                    line=dict(color='rgba(0, 255, 136, 0.25)', width=1),
                    fill='tonexty',
                    fillcolor='rgba(0, 255, 136, 0.02)',
                    name='BB Lower',
                    showlegend=True
                ), row=1, col=1)
                
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['BB_Middle'],
                    line=dict(color='#ffaa00', width=1, dash='dash'),
                    name='BB Mid (SMA 20)',
                    showlegend=True
                ), row=1, col=1)
                
            # --- SUBPLOT 2: RSI 14 ---
            if 'RSI_14' in df.columns:
                # RSI line
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['RSI_14'],
                    mode='lines',
                    line=dict(color='#3399ff', width=2),
                    name='RSI',
                    hovertemplate="RSI: %{{y:.2f}}<extra></extra>"
                ), row=2, col=1)
                
                # Overbought threshold (70)
                fig.add_trace(go.Scatter(
                    x=[df.index[0], df.index[-1]], y=[70, 70],
                    mode='lines',
                    line=dict(color='#ff4466', width=1, dash='dot'),
                    name='Overbought (70)',
                    showlegend=False
                ), row=2, col=1)
                
                # Oversold threshold (30)
                fig.add_trace(go.Scatter(
                    x=[df.index[0], df.index[-1]], y=[30, 30],
                    mode='lines',
                    line=dict(color='#00ff88', width=1, dash='dot'),
                    name='Oversold (30)',
                    showlegend=False
                ), row=2, col=1)
                
            # --- SUBPLOT 3: MACD ---
            if 'MACD' in df.columns:
                # MACD Line
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['MACD'],
                    mode='lines',
                    line=dict(color='#ff33cc', width=1.5),
                    name='MACD'
                ), row=3, col=1)
                
                # Signal Line
                fig.add_trace(go.Scatter(
                    x=df.index, y=df['MACD_Signal'],
                    mode='lines',
                    line=dict(color='#00ffcc', width=1.5, dash='dash'),
                    name='Signal'
                ), row=3, col=1)
                
                # Histogram (colors)
                hist_colors = np.where(df['MACD_Hist'] >= 0, '#00ff88', '#ff4466')
                fig.add_trace(go.Bar(
                    x=df.index, y=df['MACD_Hist'],
                    marker_color=hist_colors,
                    name='Histogram',
                    opacity=0.75
                ), row=3, col=1)

            # Styling subplots layout
            fig.update_layout(
                height=700,
                margin=dict(l=50, r=30, t=30, b=10),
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
            
            # Update axis stylings
            for r in [1, 2, 3]:
                fig.update_yaxes(gridcolor='#1E2330', tickfont=dict(color='#787B86'), titlefont=dict(color='#FFFFFF'), row=r, col=1)
            
            fig.update_xaxes(gridcolor='#1E2330', tickfont=dict(color='#787B86'), row=3, col=1)
            
            # Force y-axis labels
            fig.update_yaxes(title_text="Price ($)", row=1, col=1)
            fig.update_yaxes(title_text="RSI Value", row=2, col=1, range=[10, 90])
            fig.update_yaxes(title_text="MACD", row=3, col=1)
            
            # Hide intermediate x-axes ticks to look clean
            fig.update_xaxes(showticklabels=False, row=1, col=1)
            fig.update_xaxes(showticklabels=False, row=2, col=1)
            
            # Customize titles font in subplots
            for annotation in fig['layout']['annotations']:
                annotation['font'] = dict(size=11, color='#D1D4DC', family='Inter')
                
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown(
            f"""
            <div class='terminal-card' style='height: 700px; overflow-y: auto;'>
                <div class='terminal-header'>SIGNAL ANALYSIS</div>
                
                <h4 style='color: #00ff88; margin-bottom: 5px; font-size: 0.95rem;'>RSI STATUS</h4>
                <div style='font-size: 0.85rem; line-height: 1.6; margin-bottom: 20px;'>
                    RSI stands at <b>{df['RSI_14'].iloc[-1]:.2f}</b>.
                    <br>
                    {'🔴 <span class="loss-text">OVERBOUGHT</span>: Potential correction alert (RSI > 70).' if df['RSI_14'].iloc[-1] > 70 else '🟢 <span class="gain-text">OVERSOLD</span>: Potential bottom or rebound alert (RSI < 30).' if df['RSI_14'].iloc[-1] < 30 else '🟡 <b>NEUTRAL</b>: Momentum is in a consolidation phase (30-70).'}
                </div>
                
                <hr style='border-top: 1px solid #2A2E39;'>
                
                <h4 style='color: #ffaa00; margin-bottom: 5px; font-size: 0.95rem;'>BOLLINGER BANDS</h4>
                <div style='font-size: 0.85rem; line-height: 1.6; margin-bottom: 20px;'>
                    <b>Upper Band</b>: ${df['BB_Upper'].iloc[-1]:,.2f}<br>
                    <b>Middle Band</b>: ${df['BB_Middle'].iloc[-1]:,.2f}<br>
                    <b>Lower Band</b>: ${df['BB_Lower'].iloc[-1]:,.2f}<br>
                    <br>
                    <i>Interpretation:</i> Price is currently at <b>{((df['Close'].iloc[-1] - df['BB_Lower'].iloc[-1]) / (df['BB_Upper'].iloc[-1] - df['BB_Lower'].iloc[-1]) * 100):.1f}%</b> of its volatility width. Prices crossing the outer bands often mark pivot areas.
                </div>
                
                <hr style='border-top: 1px solid #2A2E39;'>
                
                <h4 style='color: #ff33cc; margin-bottom: 5px; font-size: 0.95rem;'>MACD SIGNALS</h4>
                <div style='font-size: 0.85rem; line-height: 1.6; margin-bottom: 20px;'>
                    <b>MACD Line</b>: {df['MACD'].iloc[-1]:.4f}<br>
                    <b>Signal Line</b>: {df['MACD_Signal'].iloc[-1]:.4f}<br>
                    <b>Hist Diff</b>: {df['MACD_Hist'].iloc[-1]:.4f}<br>
                    <br>
                    {'🟢 <b>BULLISH MOMENTUM</b>: The MACD line sits above the Signal line, indicating an upward trend acceleration.' if df['MACD_Hist'].iloc[-1] >= 0 else '🔴 <b>BEARISH MOMENTUM</b>: The MACD line resides below the Signal line, showing downward momentum speed.'}
                </div>
                
                <hr style='border-top: 1px solid #2A2E39;'>
                
                <div style='font-size: 0.8rem; color: #787B86; line-height: 1.5;'>
                    💡 <b>Terminal Tips</b>:<br>
                    1. <b>Convergence</b>: Look for moments where RSI and MACD agree (e.g. oversold RSI + MACD bullish crossover).<br>
                    2. <b>Squeeze</b>: BB contraction suggests a significant breakout is imminent.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

except Exception as e:
    st.markdown(
        f"""
        <div class='terminal-card' style='border: 1px solid #ff4466; margin-top: 30px;'>
            <h3 style='color: #ff4466; margin-top:0;'>Indicator Calculation Error</h3>
            <p style='color: #D1D4DC;'>
                Could not compute indicator charts for <b>{active_stock}</b>. Details:
            </p>
            <p style='color: #787B86; margin-bottom: 0;'>
                {str(e)}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
