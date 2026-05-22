import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import render_kpi_card

def run():
    # Defensive check
    if "sales_data" not in st.session_state:
        st.warning("No data found in session state. Please check the sidebar load status.")
        return

    df = st.session_state["sales_data"]
    
    # Page Header
    st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="font-size: 32px; font-weight: 700; color: #f8fafc; margin-bottom: 5px;">
            Executive Overview
        </h1>
        <p style="color: #94a3b8; font-size: 16px; margin: 0;">
            Track key performance indicators, revenue health, and overall sales trends.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Injected page-specific CSS for card highlights
    st.markdown("""
    <style>
        #positive {
            border-left: 4px solid #10b981;
        }
        #negative {
            border-left: 4px solid #ef4444;
        }
        #neutral {
            border-left: 4px solid #6366f1;
        }
    </style>
    """, unsafe_allow_html=True)

    # 1. Calculate KPI Metrics
    total_revenue = df['revenue'].sum()
    
    # Best Product
    product_rev = df.groupby('product')['revenue'].sum().reset_index()
    best_product_row = product_rev.loc[product_rev['revenue'].idxmax()]
    best_product = best_product_row['product']
    best_product_rev = best_product_row['revenue']
    
    # Best Region
    region_rev = df.groupby('region')['revenue'].sum().reset_index()
    best_region_row = region_rev.loc[region_rev['revenue'].idxmax()]
    best_region = best_region_row['region']
    best_region_rev = best_region_row['revenue']
    
    # YoY / MoM Growth
    years = df['date'].dt.year.unique()
    years.sort()
    
    growth_val = 0.0
    growth_str = "N/A"
    
    if len(years) >= 2:
        y1_rev = df[df['date'].dt.year == years[-2]]['revenue'].sum()
        y2_rev = df[df['date'].dt.year == years[-1]]['revenue'].sum()
        if y1_rev > 0:
            growth_val = ((y2_rev - y1_rev) / y1_rev) * 100
            growth_str = f"{growth_val:+.1f}% (YoY)"
        else:
            growth_str = "N/A"
    else:
        # Fallback to MoM
        df_monthly = df.groupby(df['date'].dt.to_period('M'))['revenue'].sum().reset_index()
        df_monthly = df_monthly.sort_values('date')
        if len(df_monthly) >= 2:
            m1_rev = df_monthly.iloc[-2]['revenue']
            m2_rev = df_monthly.iloc[-1]['revenue']
            if m1_rev > 0:
                growth_val = ((m2_rev - m1_rev) / m1_rev) * 100
                growth_str = f"{growth_val:+.1f}% (MoM)"
            else:
                growth_str = "N/A"
        else:
            growth_str = "N/A"

    # Determine growth styling ID
    growth_card_id = "neutral"
    if growth_str != "N/A":
        growth_card_id = "positive" if growth_val >= 0 else "negative"

    # Render KPI Cards in columns
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Total Revenue", f"${total_revenue:,.2f}", "Cumulative sales revenue", "neutral")
    with col2:
        render_kpi_card("Top Product", best_product, f"${best_product_rev:,.2f} total revenue", "neutral")
    with col3:
        render_kpi_card("Top Region", best_region, f"${best_region_rev:,.2f} total revenue", "neutral")
    with col4:
        render_kpi_card("Growth Rate", growth_str, "Yearly or monthly trend", growth_card_id)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Main Sales Trend Chart with Aggregation Level
    col_chart_header, col_toggle = st.columns([2, 1])
    
    with col_chart_header:
        st.subheader("📈 Sales Revenue Trend")
    with col_toggle:
        time_agg = st.segmented_control(
            "Aggregation Level",
            options=["Monthly", "Weekly", "Daily"],
            default="Monthly"
        )
        # Fallback in case of old Streamlit version where segmented_control is not present or returns None
        if not time_agg:
            time_agg = "Monthly"

    # Aggregation logic
    if time_agg == "Daily":
        df_agg = df.groupby('date')['revenue'].sum().reset_index()
        title_suffix = "Daily"
    elif time_agg == "Weekly":
        df_agg = df.groupby(pd.Grouper(key='date', freq='W-MON'))['revenue'].sum().reset_index()
        title_suffix = "Weekly (Monday ending)"
    else:  # Monthly
        df_agg = df.groupby(pd.Grouper(key='date', freq='MS'))['revenue'].sum().reset_index()
        title_suffix = "Monthly"

    # Plotly Trend Area Chart
    fig = px.area(
        df_agg, 
        x='date', 
        y='revenue', 
        labels={'date': 'Timeline', 'revenue': 'Revenue ($)'},
        color_discrete_sequence=['#6366f1']
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',
            title_text="",
            tickfont=dict(color='#94a3b8')
        ),
        yaxis=dict(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',
            title=dict(text="Revenue ($)", font=dict(color='#94a3b8')),
            tickfont=dict(color='#94a3b8')
        ),
        hovermode='x unified',
        margin=dict(l=0, r=0, t=20, b=0),
        height=450,
        showlegend=False
    )
    
    fig.update_traces(
        fillcolor='rgba(99, 102, 241, 0.15)',
        line=dict(width=3, color='#6366f1', shape='spline'),
        hovertemplate="<b>Date:</b> %{x|%b %d, %Y}<br><b>Revenue:</b> $%{y:,.2f}<extra></extra>"
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Run the page
run()
