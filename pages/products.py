import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def run():
    if "sales_data" not in st.session_state:
        st.warning("No data found in session state. Please check the sidebar load status.")
        return

    df = st.session_state["sales_data"]

    # Header
    st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="font-size: 32px; font-weight: 700; color: #f8fafc; margin-bottom: 5px;">
            Product Performance Analysis
        </h1>
        <p style="color: #94a3b8; font-size: 16px; margin: 0;">
            Examine individual product line performance, growth trends, and sales volume.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # 1. Product Filter Selection
    all_products = list(df['product'].unique())
    selected_products = st.multiselect(
        "Filter Products",
        options=all_products,
        default=all_products,
        help="Select one or more products to view their detailed comparison."
    )

    if not selected_products:
        st.warning("Please select at least one product to display analysis.")
        return

    # Filter dataframe
    df_filtered = df[df['product'].isin(selected_products)]

    # 2. Charts Section
    col_donut, col_trend = st.columns([1, 1.3])

    # Beautiful Custom Theme Colors
    color_palette = ['#6366f1', '#ec4899', '#14b8a6', '#f59e0b', '#8b5cf6', '#3b82f6', '#10b981']

    with col_donut:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Revenue Contribution Share</h3>", unsafe_allow_html=True)
        # Aggregate revenue by product
        prod_share = df_filtered.groupby('product')['revenue'].sum().reset_index()
        
        fig_donut = px.pie(
            prod_share, 
            values='revenue', 
            names='product',
            hole=0.55,
            color_discrete_sequence=color_palette
        )
        
        fig_donut.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5,
                font=dict(color='#94a3b8', size=11)
            ),
            margin=dict(l=10, r=10, t=10, b=40),
            height=380
        )
        
        fig_donut.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.2f}<br>Share: %{percent}<extra></extra>"
        )
        
        st.plotly_chart(fig_donut, use_container_width=True)

    with col_trend:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Product Revenue Trends (Monthly)</h3>", unsafe_allow_html=True)
        # Aggregate monthly revenue per product
        prod_trend = df_filtered.groupby([pd.Grouper(key='date', freq='MS'), 'product'])['revenue'].sum().reset_index()
        
        fig_line = px.line(
            prod_trend,
            x='date',
            y='revenue',
            color='product',
            color_discrete_sequence=color_palette,
            labels={'date': 'Timeline', 'revenue': 'Revenue ($)', 'product': 'Product'}
        )
        
        fig_line.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8'), title_text=""),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8'), title_text=""),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5,
                font=dict(color='#94a3b8', size=11)
            ),
            hovermode='x unified',
            margin=dict(l=0, r=0, t=10, b=40),
            height=380
        )
        
        fig_line.update_traces(
            width=2.5,
            line=dict(shape='spline'),
            hovertemplate="<b>%{customdata[0]}</b>: $%{y:,.2f}<extra></extra>",
            customdata=prod_trend[['product']].values
        )
        
        st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Product Performance Breakdown Table & Bar Chart
    col_bar, col_table = st.columns([1.1, 1.2])
    
    # Pre-calculate totals for summary
    prod_metrics = df_filtered.groupby('product').agg(
        total_revenue=('revenue', 'sum'),
        total_units=('units_sold', 'sum')
    ).reset_index()
    
    prod_metrics['avg_unit_price'] = (prod_metrics['total_revenue'] / prod_metrics['total_units']).round(2)
    grand_total_revenue = prod_metrics['total_revenue'].sum()
    prod_metrics['revenue_share'] = ((prod_metrics['total_revenue'] / grand_total_revenue) * 100).round(2)
    
    prod_metrics = prod_metrics.sort_values(by='total_revenue', ascending=False)

    with col_bar:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Revenue vs. Units Sold</h3>", unsafe_allow_html=True)
        
        # Double Y-axis or dual trace chart
        fig_bar = go.Figure()
        
        # Primary axis: Revenue (bar)
        fig_bar.add_trace(go.Bar(
            x=prod_metrics['product'],
            y=prod_metrics['total_revenue'],
            name='Revenue ($)',
            marker_color='rgba(99, 102, 241, 0.85)',
            yaxis='y1',
            hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>"
        ))
        
        # Secondary axis: Units Sold (line)
        fig_bar.add_trace(go.Scatter(
            x=prod_metrics['product'],
            y=prod_metrics['total_units'],
            name='Units Sold',
            mode='lines+markers',
            line=dict(color='#ec4899', width=3),
            marker=dict(size=8, color='#ec4899'),
            yaxis='y2',
            hovertemplate="<b>%{x}</b><br>Units Sold: %{y:,}<extra></extra>"
        ))
        
        fig_bar.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(tickfont=dict(color='#94a3b8')),
            yaxis=dict(
                title=dict(text='Total Revenue ($)', font=dict(color='rgba(99, 102, 241, 1)')),
                tickfont=dict(color='#94a3b8'),
                gridcolor='rgba(255,255,255,0.05)'
            ),
            yaxis2=dict(
                title=dict(text='Units Sold', font=dict(color='#ec4899')),
                tickfont=dict(color='#94a3b8'),
                overlaying='y',
                side='right'
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.05,
                xanchor="right",
                x=1,
                font=dict(color='#94a3b8')
            ),
            margin=dict(l=0, r=0, t=10, b=0),
            height=360
        )
        
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_table:
        st.markdown("<h3 style='font-size: 18px; font-weight:600; color:#f8fafc;'>Product Statistics</h3>", unsafe_allow_html=True)
        
        st.dataframe(
            prod_metrics,
            use_container_width=True,
            hide_index=True,
            column_config={
                "product": st.column_config.TextColumn("Product Line", help="Product classification name"),
                "total_revenue": st.column_config.NumberColumn(
                    "Total Revenue",
                    format="$%,.2f",
                    help="Aggregate historical sales revenue"
                ),
                "total_units": st.column_config.NumberColumn(
                    "Units Sold",
                    format="%,d",
                    help="Aggregate volume sold"
                ),
                "avg_unit_price": st.column_config.NumberColumn(
                    "Avg Unit Price",
                    format="$%,.2f",
                    help="Average revenue generated per unit sold"
                ),
                "revenue_share": st.column_config.ProgressColumn(
                    "Revenue Share (%)",
                    format="%.1f%%",
                    min_value=0.0,
                    max_value=100.0,
                    help="Percentage contribution to total filtered revenue"
                )
            },
            height=300
        )

# Run the page
run()
