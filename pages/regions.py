import streamlit as st
import pandas as pd
import plotly.express as px

def run():
    if "sales_data" not in st.session_state:
        st.warning("No data found in session state. Please check the sidebar load status.")
        return

    df = st.session_state["sales_data"]

    # Header
    st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="font-size: 32px; font-weight: 700; color: #f8fafc; margin-bottom: 5px;">
            Regional Performance Analysis
        </h1>
        <p style="color: #94a3b8; font-size: 16px; margin: 0;">
            Understand sales distribution, product affinity, and revenue performance across geographical markets.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # 1. Row 1: Regional Revenue overview and Sunburst hierarchy
    col_bar, col_sun = st.columns([1.1, 1.2])

    with col_bar:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Total Revenue by Region</h3>", unsafe_allow_html=True)
        # Aggregate by region
        region_totals = df.groupby('region')['revenue'].sum().reset_index().sort_values(by='revenue', ascending=True)
        
        fig_bar = px.bar(
            region_totals,
            y='region',
            x='revenue',
            orientation='h',
            color='revenue',
            color_continuous_scale=px.colors.sequential.Plasma,
            labels={'region': 'Region', 'revenue': 'Revenue ($)'}
        )
        
        fig_bar.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8')),
            yaxis=dict(tickfont=dict(color='#94a3b8'), title_text=""),
            coloraxis_showscale=False,
            margin=dict(l=0, r=0, t=10, b=0),
            height=380
        )
        
        fig_bar.update_traces(
            hovertemplate="<b>Region:</b> %{y}<br><b>Revenue:</b> $%{x:,.2f}<extra></extra>",
            marker_line_color='rgba(0,0,0,0)',
            marker_line_width=0
        )
        
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_sun:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Market Structure (Region &rarr; Product)</h3>", unsafe_allow_html=True)
        
        # Sunburst Chart showing hierarchical breakdown of Region -> Product
        fig_sun = px.sunburst(
            df,
            path=['region', 'product'],
            values='revenue',
            color='revenue',
            color_continuous_scale='Sunset'
        )
        
        fig_sun.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            coloraxis_showscale=False,
            margin=dict(l=0, r=0, t=10, b=0),
            height=380
        )
        
        fig_sun.update_traces(
            hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.2f}<extra></extra>"
        )
        
        st.plotly_chart(fig_sun, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Row 2: Product Breakdown within Regions & Stats Table
    col_breakdown, col_table = st.columns([1.2, 1.1])

    with col_breakdown:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Product Revenue Split by Region</h3>", unsafe_allow_html=True)
        
        # Grouped bar chart: Region (X), Revenue (Y), Product (Color)
        reg_prod_rev = df.groupby(['region', 'product'])['revenue'].sum().reset_index()
        
        color_palette = ['#6366f1', '#ec4899', '#14b8a6', '#f59e0b', '#8b5cf6', '#3b82f6', '#10b981']
        
        fig_group = px.bar(
            reg_prod_rev,
            x='region',
            y='revenue',
            color='product',
            barmode='group',
            color_discrete_sequence=color_palette,
            labels={'region': 'Region', 'revenue': 'Revenue ($)', 'product': 'Product'}
        )
        
        fig_group.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(tickfont=dict(color='#94a3b8'), title_text=""),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8'), title_text=""),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.2,
                xanchor="center",
                x=0.5,
                font=dict(color='#94a3b8', size=11)
            ),
            margin=dict(l=0, r=0, t=10, b=30),
            height=380
        )
        
        fig_group.update_traces(
            hovertemplate="<b>Region:</b> %{x}<br><b>%{customdata[0]}:</b> $%{y:,.2f}<extra></extra>",
            customdata=reg_prod_rev[['product']].values
        )
        
        st.plotly_chart(fig_group, use_container_width=True)

    with col_table:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Regional KPI Dashboard</h3>", unsafe_allow_html=True)
        
        # Aggregate metrics per region
        region_metrics = df.groupby('region').agg(
            total_revenue=('revenue', 'sum'),
            total_units=('units_sold', 'sum')
        ).reset_index()
        
        region_metrics['avg_rev_per_unit'] = (region_metrics['total_revenue'] / region_metrics['total_units']).round(2)
        total_market_rev = region_metrics['total_revenue'].sum()
        region_metrics['market_share'] = ((region_metrics['total_revenue'] / total_market_rev) * 100).round(2)
        
        region_metrics = region_metrics.sort_values(by='total_revenue', ascending=False)
        
        st.dataframe(
            region_metrics,
            use_container_width=True,
            hide_index=True,
            column_config={
                "region": st.column_config.TextColumn("Region", help="Geographical market"),
                "total_revenue": st.column_config.NumberColumn(
                    "Total Revenue",
                    format="$%,.2f",
                    help="Aggregate regional revenue"
                ),
                "total_units": st.column_config.NumberColumn(
                    "Units Sold",
                    format="%,d",
                    help="Aggregate regional volume"
                ),
                "avg_rev_per_unit": st.column_config.NumberColumn(
                    "Avg Unit Value",
                    format="$%,.2f",
                    help="Average sales revenue generated per unit sold"
                ),
                "market_share": st.column_config.ProgressColumn(
                    "Market Share (%)",
                    format="%.1f%%",
                    min_value=0.0,
                    max_value=100.0,
                    help="Regional contribution to total enterprise sales"
                )
            },
            height=300
        )

# Run the page
run()
