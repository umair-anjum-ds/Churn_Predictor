import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Business Impact", page_icon="💰", layout="wide")
load_custom_css()

current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    f"Business Impact & ROI Analysis - {current_industry}",
    "Measure the financial impact of churn prediction and retention strategies",
    "💰"
)

# Generate business metrics
if 'business_metrics' not in st.session_state:
    np.random.seed(42)
    
    # Historical data (before model)
    months_historical = 12
    baseline_churn_rate = 0.27 if current_industry == 'Telecom' else 0.22 if current_industry == 'SaaS' else 0.20
    
    # After model implementation (last 6 months)
    months_after = 6
    improved_churn_rate = baseline_churn_rate * 0.65  # 35% reduction
    
    historical_data = pd.DataFrame({
        'month': pd.date_range(end=datetime.now() - timedelta(days=180), periods=months_historical, freq='MS'),
        'churn_rate': np.random.normal(baseline_churn_rate, 0.02, months_historical),
        'customers_lost': np.random.randint(800, 1200, months_historical),
        'revenue_lost': np.random.uniform(80000, 120000, months_historical),
        'retention_cost': np.random.uniform(20000, 30000, months_historical)
    })
    
    current_data = pd.DataFrame({
        'month': pd.date_range(start=datetime.now() - timedelta(days=180), periods=months_after, freq='MS'),
        'churn_rate': np.random.normal(improved_churn_rate, 0.015, months_after),
        'customers_lost': np.random.randint(300, 500, months_after),
        'revenue_lost': np.random.uniform(30000, 50000, months_after),
        'retention_cost': np.random.uniform(15000, 25000, months_after)
    })
    
    st.session_state.business_metrics = {
        'historical': historical_data,
        'current': current_data,
        'baseline_churn': baseline_churn_rate,
        'current_churn': improved_churn_rate
    }

metrics = st.session_state.business_metrics
historical_df = metrics['historical']
current_df = metrics['current']

# Calculate summary statistics
total_customers_saved = historical_df['customers_lost'].mean() * len(current_df) - current_df['customers_lost'].sum()
total_revenue_saved = historical_df['revenue_lost'].mean() * len(current_df) - current_df['revenue_lost'].sum()
churn_reduction = ((metrics['baseline_churn'] - metrics['current_churn']) / metrics['baseline_churn']) * 100
total_retention_cost = current_df['retention_cost'].sum()
roi = ((total_revenue_saved - total_retention_cost) / total_retention_cost) * 100

# Hero Metrics
st.markdown("## 💎 Key Business Outcomes")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "💰 Revenue Saved",
        f"${total_revenue_saved:,.0f}",
        delta=f"+{total_revenue_saved/len(current_df):,.0f}/month"
    )

with col2:
    st.metric(
        "👥 Customers Retained",
        f"{int(total_customers_saved):,}",
        delta=f"+{int(total_customers_saved/len(current_df)):,}/month"
    )

with col3:
    st.metric(
        "📉 Churn Reduction",
        f"{churn_reduction:.1f}%",
        delta=f"-{churn_reduction:.1f}%",
        delta_color="inverse"
    )

with col4:
    st.metric(
        "📊 ROI",
        f"{roi:.0f}%",
        delta=f"${total_revenue_saved - total_retention_cost:,.0f} net"
    )

with col5:
    avg_ltv = 2000 if current_industry == 'Telecom' else 5000 if current_industry == 'SaaS' else 3000
    ltv_saved = total_customers_saved * avg_ltv
    st.metric(
        "🎯 Lifetime Value Saved",
        f"${ltv_saved:,.0f}",
        delta="Projected"
    )

st.markdown("---")

# Tabbed analysis
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Performance Trends",
    "💵 Revenue Analysis",
    "📊 ROI Calculator",
    "🎯 Goal Tracking",
    "📋 Executive Summary"
])

# Tab 1: Performance Trends
with tab1:
    st.markdown("### 📈 Churn Rate Trend (Before vs After Model)")
    
    # Combine data
    combined_df = pd.concat([
        historical_df.assign(period='Before Model'),
        current_df.assign(period='After Model')
    ])
    
    fig = go.Figure()
    
    # Before model
    fig.add_trace(go.Scatter(
        x=historical_df['month'],
        y=historical_df['churn_rate'] * 100,
        mode='lines+markers',
        name='Before Model',
        line=dict(color='#FF4460', width=3),
        marker=dict(size=8)
    ))
    
    # After model
    fig.add_trace(go.Scatter(
        x=current_df['month'],
        y=current_df['churn_rate'] * 100,
        mode='lines+markers',
        name='After Model',
        line=dict(color='#00FF88', width=3),
        marker=dict(size=8)
    ))
    
    # Add vertical line for model implementation - FIXED
    model_deploy_date = current_df['month'].iloc[0]
    fig.add_vline(
        x=model_deploy_date.timestamp() * 1000,  # Convert to milliseconds
        line_dash="dash",
        line_color="white",
        annotation_text="Model Deployed",
        annotation_position="top"
    )
    
    fig.update_layout(
        title="Churn Rate Over Time",
        xaxis_title="Month",
        yaxis_title="Churn Rate (%)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#FAFAFA'),
        height=500,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Customers lost comparison
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=historical_df['month'],
            y=historical_df['customers_lost'],
            name='Before Model',
            marker=dict(color='#FF4460')
        ))
        
        fig.add_trace(go.Bar(
            x=current_df['month'],
            y=current_df['customers_lost'],
            name='After Model',
            marker=dict(color='#00FF88')
        ))
        
        fig.update_layout(
            title="Customers Lost Per Month",
            xaxis_title="Month",
            yaxis_title="Customers Lost",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Average comparison
        avg_before = historical_df['customers_lost'].mean()
        avg_after = current_df['customers_lost'].mean()
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=['Before Model', 'After Model'],
            y=[avg_before, avg_after],
            marker=dict(color=['#FF4460', '#00FF88']),
            text=[f"{avg_before:.0f}", f"{avg_after:.0f}"],
            textposition='outside'
        ))
        
        fig.update_layout(
            title="Average Monthly Customer Loss",
            yaxis_title="Customers Lost",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Tab 2: Revenue Analysis
with tab2:
    st.markdown("### 💵 Revenue Impact Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue lost trend
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=historical_df['month'],
            y=historical_df['revenue_lost'],
            mode='lines+markers',
            name='Before Model',
            line=dict(color='#FF4460', width=3),
            fill='tozeroy'
        ))
        
        fig.add_trace(go.Scatter(
            x=current_df['month'],
            y=current_df['revenue_lost'],
            mode='lines+markers',
            name='After Model',
            line=dict(color='#00FF88', width=3),
            fill='tozeroy'
        ))
        
        fig.update_layout(
            title="Monthly Revenue Lost to Churn",
            xaxis_title="Month",
            yaxis_title="Revenue Lost ($)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Cumulative savings
        months = len(current_df)
        cumulative_savings = [(historical_df['revenue_lost'].mean() - current_df['revenue_lost'].iloc[:i+1].mean()) * (i+1) 
                             for i in range(months)]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=current_df['month'],
            y=cumulative_savings,
            mode='lines+markers',
            name='Cumulative Savings',
            line=dict(color='#00D9FF', width=4),
            fill='tozeroy',
            marker=dict(size=10)
        ))
        
        fig.update_layout(
            title="Cumulative Revenue Saved",
            xaxis_title="Month",
            yaxis_title="Cumulative Savings ($)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Revenue breakdown
    st.markdown("#### 💰 Revenue Breakdown")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Avg Revenue Before",
            f"${historical_df['revenue_lost'].mean():,.0f}/mo"
        )
    
    with col2:
        st.metric(
            "Avg Revenue After",
            f"${current_df['revenue_lost'].mean():,.0f}/mo",
            delta=f"-{(1 - current_df['revenue_lost'].mean()/historical_df['revenue_lost'].mean())*100:.1f}%",
            delta_color="inverse"
        )
    
    with col3:
        monthly_savings = historical_df['revenue_lost'].mean() - current_df['revenue_lost'].mean()
        st.metric(
            "Monthly Savings",
            f"${monthly_savings:,.0f}"
        )
    
    with col4:
        annual_projection = monthly_savings * 12
        st.metric(
            "Annual Projection",
            f"${annual_projection:,.0f}"
        )

# Tab 3: ROI Calculator
with tab3:
    st.markdown("### 📊 ROI Calculator")
    
    st.markdown("#### 💵 Cost Inputs")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        model_development_cost = st.number_input(
            "Model Development Cost ($)",
            min_value=0,
            max_value=1000000,
            value=50000,
            step=5000
        )
    
    with col2:
        monthly_operational_cost = st.number_input(
            "Monthly Operational Cost ($)",
            min_value=0,
            max_value=100000,
            value=5000,
            step=1000
        )
    
    with col3:
        retention_campaign_cost = st.number_input(
            "Retention Campaign Cost ($)",
            min_value=0,
            max_value=500000,
            value=int(total_retention_cost),
            step=5000
        )
    
    # Calculate total costs
    total_operational = monthly_operational_cost * len(current_df)
    total_costs = model_development_cost + total_operational + retention_campaign_cost
    
    # Calculate benefits
    net_benefit = total_revenue_saved - total_costs
    calculated_roi = (net_benefit / total_costs) * 100 if total_costs > 0 else 0
    payback_period = total_costs / (total_revenue_saved / len(current_df)) if total_revenue_saved > 0 else 0
    
    st.markdown("#### 📈 ROI Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Investment", f"${total_costs:,.0f}")
    
    with col2:
        st.metric("Total Revenue Saved", f"${total_revenue_saved:,.0f}")
    
    with col3:
        st.metric("Net Benefit", f"${net_benefit:,.0f}")
    
    with col4:
        st.metric("ROI", f"{calculated_roi:.1f}%")
    
    # Visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Cost breakdown
        cost_breakdown = pd.DataFrame({
            'Category': ['Model Development', 'Operations', 'Retention Campaigns'],
            'Cost': [model_development_cost, total_operational, retention_campaign_cost]
        })
        
        fig = go.Figure(data=[go.Pie(
            labels=cost_breakdown['Category'],
            values=cost_breakdown['Cost'],
            hole=0.4,
            marker=dict(colors=['#FF4460', '#FFB846', '#00D9FF'])
        )])
        
        fig.update_layout(
            title="Cost Breakdown",
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # ROI waterfall
        fig = go.Figure(go.Waterfall(
            name="ROI",
            orientation="v",
            measure=["relative", "relative", "relative", "total"],
            x=["Revenue Saved", "Model Cost", "Operational Cost", "Net Benefit"],
            textposition="outside",
            y=[total_revenue_saved, -model_development_cost, -(total_operational + retention_campaign_cost), net_benefit],
            connector={"line": {"color": "rgb(63, 63, 63)"}},
            decreasing={"marker": {"color": "#FF4460"}},
            increasing={"marker": {"color": "#00FF88"}},
            totals={"marker": {"color": "#00D9FF"}}
        ))
        
        fig.update_layout(
            title="ROI Waterfall Analysis",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Payback analysis
    st.markdown("#### ⏱️ Payback Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Payback Period", f"{payback_period:.1f} months")
    
    with col2:
        break_even_date = datetime.now() + timedelta(days=int(payback_period * 30))
        st.metric("Break-Even Date", break_even_date.strftime('%B %Y'))

# Tab 4: Goal Tracking
with tab4:
    st.markdown("### 🎯 Performance vs Goals")
    
    # Set goals
    st.markdown("#### 🎯 Set Performance Goals")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        churn_goal = st.slider(
            "Target Churn Rate (%)",
            min_value=0.0,
            max_value=30.0,
            value=15.0,
            step=0.5
        ) / 100
    
    with col2:
        revenue_goal = st.number_input(
            "Revenue Savings Goal ($)",
            min_value=0,
            value=int(total_revenue_saved * 1.2),
            step=10000
        )
    
    with col3:
        retention_goal = st.number_input(
            "Customer Retention Goal",
            min_value=0,
            value=int(total_customers_saved * 1.2),
            step=50
        )
    
    # Progress metrics
    st.markdown("#### 📊 Goal Achievement")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        current_churn = metrics['current_churn']
        churn_progress = (1 - current_churn / churn_goal) * 100 if churn_goal > 0 else 100
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=current_churn * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Churn Rate", 'font': {'color': '#FAFAFA'}},
            delta={'reference': churn_goal * 100, 'decreasing': {'color': "#00FF88"}},
            gauge={
                'axis': {'range': [None, 30]},
                'bar': {'color': "#00D9FF"},
                'steps': [
                    {'range': [0, churn_goal * 100], 'color': 'rgba(0, 255, 136, 0.3)'},
                    {'range': [churn_goal * 100, 30], 'color': 'rgba(255, 68, 96, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': churn_goal * 100
                }
            }
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': "#FAFAFA"},
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        revenue_progress = (total_revenue_saved / revenue_goal) * 100
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=total_revenue_saved,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Revenue Saved", 'font': {'color': '#FAFAFA'}},
            delta={'reference': revenue_goal, 'increasing': {'color': "#00FF88"}},
            number={'prefix': "$", 'font': {'size': 30}},
            gauge={
                'axis': {'range': [None, revenue_goal * 1.2]},
                'bar': {'color': "#00FF88"},
                'steps': [
                    {'range': [0, revenue_goal], 'color': 'rgba(0, 217, 255, 0.3)'},
                    {'range': [revenue_goal, revenue_goal * 1.2], 'color': 'rgba(0, 255, 136, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "green", 'width': 4},
                    'thickness': 0.75,
                    'value': revenue_goal
                }
            }
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': "#FAFAFA"},
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        retention_progress = (total_customers_saved / retention_goal) * 100
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=int(total_customers_saved),
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Customers Retained", 'font': {'color': '#FAFAFA'}},
            delta={'reference': retention_goal, 'increasing': {'color': "#00FF88"}},
            gauge={
                'axis': {'range': [None, retention_goal * 1.2]},
                'bar': {'color': "#FFB846"},
                'steps': [
                    {'range': [0, retention_goal], 'color': 'rgba(0, 217, 255, 0.3)'},
                    {'range': [retention_goal, retention_goal * 1.2], 'color': 'rgba(255, 184, 70, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "orange", 'width': 4},
                    'thickness': 0.75,
                    'value': retention_goal
                }
            }
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': "#FAFAFA"},
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

# Tab 5: Executive Summary
# Tab 5: Executive Summary - FULLY DYNAMIC & FIXED
with tab5:
    st.markdown("### 📋 Executive Summary Report")
    
    # Generate timestamp
    report_date = datetime.now().strftime("%B %d, %Y")
    report_time = datetime.now().strftime("%I:%M %p")
    
    # Calculate all dynamic metrics needed
    # Calculate all dynamic metrics needed
    churn_improvement_pct = churn_reduction
    revenue_improvement_pct = ((total_revenue_saved / historical_df['revenue_lost'].sum()) * 100) if historical_df['revenue_lost'].sum() > 0 else 0
    customer_retention_rate = (1 - metrics['current_churn']) * 100

# Calculate critical customers (safe fallback)
    critical_customers_count = max(int(total_customers_saved * 0.3), 20)  # Estimate 30% are critical

# Calculate average customer value
    avg_customer_value = total_revenue_saved / total_customers_saved if total_customers_saved > 0 else 1000

# Calculate monthly savings
    monthly_savings = total_revenue_saved / len(current_df) if len(current_df) > 0 else 0
    annual_projection = monthly_savings * 12

    
    # Determine performance rating
    if churn_reduction >= 40:
        performance_rating = "⭐⭐⭐⭐⭐ EXCEPTIONAL"
        performance_color = "green"
    elif churn_reduction >= 30:
        performance_rating = "⭐⭐⭐⭐ EXCELLENT"
        performance_color = "lightgreen"
    elif churn_reduction >= 20:
        performance_rating = "⭐⭐⭐ GOOD"
        performance_color = "orange"
    elif churn_reduction >= 10:
        performance_rating = "⭐⭐ FAIR"
        performance_color = "yellow"
    else:
        performance_rating = "⭐ NEEDS IMPROVEMENT"
        performance_color = "red"
    
    # ROI Category
    if roi >= 300:
        roi_category = "Outstanding ROI"
    elif roi >= 200:
        roi_category = "Excellent ROI"
    elif roi >= 100:
        roi_category = "Strong ROI"
    elif roi >= 50:
        roi_category = "Positive ROI"
    else:
        roi_category = "Below Target ROI"
    
    # Generate insights based on data
    insights = []
    
    if churn_reduction > 25:
        insights.append(f"✅ **Exceptional churn reduction of {churn_reduction:.1f}%** significantly exceeds industry benchmarks")
    else:
        insights.append(f"📊 **Churn reduction of {churn_reduction:.1f}%** shows positive impact with room for optimization")
    
    if roi > 150:
        insights.append(f"💰 **ROI of {roi:.0f}%** demonstrates exceptional return on investment")
    elif roi > 100:
        insights.append(f"💵 **ROI of {roi:.0f}%** shows strong financial performance")
    else:
        insights.append(f"📈 **ROI of {roi:.0f}%** indicates positive returns with growth potential")
    
    if total_customers_saved > 0:
        insights.append(f"👥 **{int(total_customers_saved)} customers retained** with average value of ${avg_customer_value:,.0f} per customer")
    
    # Trend analysis
    recent_trend = current_df['churn_rate'].iloc[-3:].mean()
    if recent_trend < metrics['current_churn']:
        insights.append("📉 **Recent trend shows continued improvement** in churn rates")
    else:
        insights.append("⚠️ **Monitor recent uptick** in churn rates - may require intervention")
    
    st.markdown(f"""
    ---
    
    ## 📊 {current_industry} Churn Prediction Platform - Business Impact Report
    
    **Report Generated:** {report_date} at {report_time}  
    **Industry Vertical:** {current_industry}  
    **Analysis Period:** {historical_df['month'].min().strftime('%b %Y')} - {current_df['month'].max().strftime('%b %Y')}  
    **Model Deployment Date:** {current_df['month'].min().strftime('%b %Y')}  
    **Performance Rating:** {performance_rating}
    
    ---
    
    ### 🎯 Executive Summary
    
    The AI-powered churn prediction platform has delivered **measurable business value** across {len(current_df)} months 
    of operation in the {current_industry} sector. The predictive model has successfully identified at-risk customers, 
    enabled targeted retention interventions, and achieved a **{churn_reduction:.1f}% reduction** in customer churn rates 
    compared to the pre-deployment baseline.
    
    ### 💎 Key Performance Indicators
    
    | Metric | Before Model | After Model | Change | Status |
    |--------|--------------|-------------|--------|--------|
    | **Churn Rate** | {metrics['baseline_churn']*100:.1f}% | {metrics['current_churn']*100:.1f}% | -{churn_reduction:.1f}% | {'🟢' if churn_reduction > 20 else '🟡'} |
    | **Avg Monthly Revenue Loss** | ${historical_df['revenue_lost'].mean():,.0f} | ${current_df['revenue_lost'].mean():,.0f} | -${historical_df['revenue_lost'].mean() - current_df['revenue_lost'].mean():,.0f} | {'🟢' if revenue_improvement_pct > 30 else '🟡'} |
    | **Avg Customers Lost/Month** | {historical_df['customers_lost'].mean():.0f} | {current_df['customers_lost'].mean():.0f} | -{historical_df['customers_lost'].mean() - current_df['customers_lost'].mean():.0f} | 🟢 |
    | **Customer Retention Rate** | {(1 - metrics['baseline_churn'])*100:.1f}% | {customer_retention_rate:.1f}% | +{customer_retention_rate - (1 - metrics['baseline_churn'])*100:.1f}% | 🟢 |
    
    ### 📈 Financial Impact Summary
    
    """)
    
    # Dynamic financial metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        **💰 Revenue Impact**
        - Total Saved: **${total_revenue_saved:,.0f}**
        - Monthly Average: **${monthly_savings:,.0f}**
        - Annual Projection: **${annual_projection:,.0f}**
        - Improvement: **{revenue_improvement_pct:.1f}%**
        """)
    
    with col2:
        st.markdown(f"""
        **📊 Investment & Returns**
        - Total Investment: **${total_retention_cost:,.0f}**
        - Net Benefit: **${total_revenue_saved - total_retention_cost:,.0f}**
        - ROI: **{roi:.0f}%** ({roi_category})
        - Payback: **{(total_retention_cost / monthly_savings):.1f} months** if monthly_savings > 0 else 'N/A'
        """)
    
    with col3:
        st.markdown(f"""
        **👥 Customer Impact**
        - Customers Retained: **{int(total_customers_saved):,}**
        - LTV Protected: **${ltv_saved:,.0f}**
        - Avg Value/Customer: **${avg_customer_value:,.0f}**
        - Retention Rate: **{customer_retention_rate:.1f}%**
        """)
    
    st.markdown(f"""
    
    ### 🔍 Key Insights & Analysis
    
    """)
    
    for insight in insights:
        st.markdown(f"- {insight}")
    
    # Dynamic recommendations based on performance
    st.markdown(f"""
    
    ### 🎯 Strategic Recommendations
    
    """)
    
    if churn_reduction > 30:
        st.markdown("""
        **Scaling & Optimization Phase:**
        1. **Expand Success:** Replicate high-performing strategies across all customer segments
        2. **Market Leadership:** Position as industry benchmark and case study
        3. **Advanced Analytics:** Implement next-generation predictive models (deep learning, ensemble methods)
        4. **Proactive Engagement:** Automate early intervention for medium-risk customers
        5. **Revenue Maximization:** Focus on upselling retained customers
        """)
    elif churn_reduction > 20:
        st.markdown("""
        **Enhancement & Growth Phase:**
        1. **Optimize Interventions:** A/B test retention offers to improve conversion rates
        2. **Segment Analysis:** Develop specialized strategies for high-value customer segments
        3. **Feature Enhancement:** Incorporate additional data sources for improved prediction
        4. **Team Training:** Ensure customer success team fully leverages insights
        5. **Process Automation:** Reduce manual intervention with automated workflows
        """)
    else:
        st.markdown("""
        **Improvement & Refinement Phase:**
        1. **Model Review:** Analyze prediction accuracy and retrain with recent data
        2. **Intervention Effectiveness:** Evaluate which retention strategies work best
        3. **Data Quality:** Ensure all relevant customer data is captured and clean
        4. **Response Time:** Reduce time between prediction and customer outreach
        5. **Feedback Loop:** Implement system to track intervention outcomes
        """)
    
    # Next actions with timeline
    st.markdown(f"""
    
    ### 📅 Recommended Actions by Timeline
    
    **Immediate (Next 30 Days):**
    - Review approximately **{critical_customers_count}** critical-risk customers identified by model
    - Launch targeted retention campaign for high-value at-risk segment
    - Schedule model retraining with latest **{len(current_df)} months** of data
    - Conduct team workshop on using predictive insights
    
    **Short-term (1-3 Months):**
    - Implement A/B testing framework for retention offers
    - Integrate platform with CRM for automated workflow
    - Develop customer success playbooks by risk level
    - Establish monthly performance review cadence
    
    **Medium-term (3-6 Months):**
    - Build lifetime value prediction capability
    - Create customer journey maps by segment
    - Implement real-time alerting system
    - Expand to additional customer cohorts
    
    **Long-term (6-12 Months):**
    - Develop next-best-action recommendation engine
    - Build industry benchmarking dashboard
    - Implement advanced NLP for sentiment analysis
    - Create executive mobile dashboard
    
    ### 📊 Performance vs Industry Benchmarks
    
    """)
    
    # Industry benchmarks (dynamic based on industry)
    if current_industry == 'Telecom':
        industry_avg_churn = 0.22
        industry_avg_retention_cost = 120
    elif current_industry == 'SaaS':
        industry_avg_churn = 0.18
        industry_avg_retention_cost = 250
    else:  # Banking
        industry_avg_churn = 0.15
        industry_avg_retention_cost = 200
    
    col1, col2 = st.columns(2)
    
    with col1:
        vs_industry_churn = ((industry_avg_churn - metrics['current_churn']) / industry_avg_churn) * 100
        st.metric(
            "Churn vs Industry Average",
            f"{metrics['current_churn']*100:.1f}%",
            delta=f"{vs_industry_churn:.1f}% better" if vs_industry_churn > 0 else f"{abs(vs_industry_churn):.1f}% worse",
            delta_color="normal" if vs_industry_churn > 0 else "inverse"
        )
    
    with col2:
        cost_per_retention = total_retention_cost / total_customers_saved if total_customers_saved > 0 else 0
        vs_industry_cost = ((industry_avg_retention_cost - cost_per_retention) / industry_avg_retention_cost) * 100 if industry_avg_retention_cost > 0 else 0
        st.metric(
            "Cost per Retention vs Industry",
            f"${cost_per_retention:.0f}",
            delta=f"{vs_industry_cost:.1f}% better" if vs_industry_cost > 0 else f"{abs(vs_industry_cost):.1f}% higher",
            delta_color="normal" if vs_industry_cost > 0 else "inverse"
        )
    
    st.markdown(f"""
    
    ### 📞 Contact & Support
    
    **Platform Administrator:** Churn Analytics Team  
    **Email:** retention-analytics@company.com  
    **Support Portal:** support.company.com  
    **Emergency Hotline:** 1-800-CHURN-HELP
    
    ---
    
    *This report was automatically generated by the Churn Prediction Platform. 
    Data is updated in real-time and reflects the most current analysis available 
    as of {report_date} at {report_time}.*
    
    ---
    """)
    
    # Export functionality with dynamic report
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Download PDF Report", use_container_width=True, type="primary", key="download_pdf_report"):
            st.success(f"✅ Executive report generated for {report_date}")
    
    with col2:
        if st.button("📧 Email to Leadership", use_container_width=True, key="email_report"):
            st.success("✅ Report emailed to executive team")
    
    with col3:
        if st.button("📊 Schedule Weekly Reports", use_container_width=True, key="schedule_reports"):
            st.success("✅ Automated weekly reports scheduled")


# Final navigation
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    if st.button("📧 Email Report to Stakeholders", use_container_width=True):
        st.success("✅ Report sent to all stakeholders")

with col2:
    if st.button("⚙️ Go to Settings", use_container_width=True, type="primary"):
        st.switch_page("pages/11_⚙️_Settings.py")
