import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

st.set_page_config(page_title="EDA Dashboard", page_icon="📈", layout="wide")
load_custom_css()

# Check if data is loaded
if not st.session_state.get('data_loaded', False):
    st.error("⚠️ No data loaded! Please load data first.")
    if st.button("Go to Data Setup", type="primary"):
        st.switch_page("pages/02_📊_Data_Setup.py")
    st.stop()

df = st.session_state.df
current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    f"Exploratory Data Analysis - {current_industry}",
    "Deep dive into customer behavior patterns and churn insights",
    "📈"
)

# Industry color
COLORS = {
    'Telecom': '#00D9FF',
    'SaaS': '#00FF88',
    'Banking': '#FFB846'
}
primary_color = COLORS.get(current_industry, '#00D9FF')

# Summary Statistics
st.markdown("## 📊 Dataset Overview")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Customers", f"{len(df):,}")

with col2:
    st.metric("Total Features", len(df.columns))

with col3:
    if 'churn' in df.columns:
        churn_rate = (df['churn'].sum() / len(df)) * 100
        st.metric("Churn Rate", f"{churn_rate:.1f}%")
    else:
        st.metric("Churn Rate", "N/A")

with col4:
    missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
    st.metric("Missing Data", f"{missing_pct:.1f}%")

with col5:
    duplicate_pct = (df.duplicated().sum() / len(df)) * 100
    st.metric("Duplicates", f"{duplicate_pct:.1f}%")

st.markdown("---")

# Create tabs for different analyses
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Churn Analysis",
    "👥 Demographics",
    "💰 Revenue Insights",
    "📉 Correlations",
    "🔍 Distribution Analysis"
])

# Tab 1: Churn Analysis
with tab1:
    st.markdown("## 🎯 Churn Distribution & Patterns")
    
    if 'churn' not in df.columns:
        st.warning("⚠️ No 'churn' column found in dataset")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            # Churn Distribution Pie Chart
            churn_counts = df['churn'].value_counts()
            fig = go.Figure(data=[go.Pie(
                labels=['Retained', 'Churned'],
                values=churn_counts.values,
                hole=0.4,
                marker=dict(colors=['#00FF88', '#FF4460']),
                textinfo='label+percent',
                textfont=dict(size=14, color='white')
            )])
            fig.update_layout(
                title="Customer Churn Distribution",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                showlegend=True,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Churn by Contract Type (if exists)
            if 'contract_type' in df.columns:
                churn_by_contract = df.groupby('contract_type')['churn'].agg(['sum', 'count'])
                churn_by_contract['rate'] = (churn_by_contract['sum'] / churn_by_contract['count']) * 100
                
                fig = go.Figure(data=[
                    go.Bar(
                        x=churn_by_contract.index,
                        y=churn_by_contract['rate'],
                        marker=dict(
                            color=churn_by_contract['rate'],
                            colorscale='Reds',
                            showscale=True
                        ),
                        text=[f"{val:.1f}%" for val in churn_by_contract['rate']],
                        textposition='outside'
                    )
                ])
                fig.update_layout(
                    title="Churn Rate by Contract Type",
                    xaxis_title="Contract Type",
                    yaxis_title="Churn Rate (%)",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            elif 'subscription_tier' in df.columns:
                churn_by_tier = df.groupby('subscription_tier')['churn'].agg(['sum', 'count'])
                churn_by_tier['rate'] = (churn_by_tier['sum'] / churn_by_tier['count']) * 100
                
                fig = go.Figure(data=[
                    go.Bar(
                        x=churn_by_tier.index,
                        y=churn_by_tier['rate'],
                        marker=dict(
                            color=churn_by_tier['rate'],
                            colorscale='Reds',
                            showscale=True
                        ),
                        text=[f"{val:.1f}%" for val in churn_by_tier['rate']],
                        textposition='outside'
                    )
                ])
                fig.update_layout(
                    title="Churn Rate by Subscription Tier",
                    xaxis_title="Subscription Tier",
                    yaxis_title="Churn Rate (%)",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Tenure vs Churn
        st.markdown("### 📅 Tenure Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            if 'tenure_months' in df.columns:
                fig = px.histogram(
                    df,
                    x='tenure_months',
                    color='churn',
                    nbins=30,
                    title="Customer Tenure Distribution by Churn Status",
                    labels={'tenure_months': 'Tenure (Months)', 'churn': 'Churned'},
                    color_discrete_map={0: '#00FF88', 1: '#FF4460'},
                    barmode='overlay'
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            elif 'tenure_years' in df.columns:
                fig = px.histogram(
                    df,
                    x='tenure_years',
                    color='churn',
                    nbins=20,
                    title="Customer Tenure Distribution by Churn Status",
                    labels={'tenure_years': 'Tenure (Years)', 'churn': 'Churned'},
                    color_discrete_map={0: '#00FF88', 1: '#FF4460'},
                    barmode='overlay'
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Churn by tenure buckets
            if 'tenure_months' in df.columns:
                df['tenure_bucket'] = pd.cut(df['tenure_months'], bins=[0, 12, 24, 36, 48, 72], 
                                             labels=['0-12', '12-24', '24-36', '36-48', '48+'])
                churn_by_tenure = df.groupby('tenure_bucket')['churn'].agg(['sum', 'count'])
                churn_by_tenure['rate'] = (churn_by_tenure['sum'] / churn_by_tenure['count']) * 100
                
                fig = go.Figure(data=[
                    go.Scatter(
                        x=churn_by_tenure.index.astype(str),
                        y=churn_by_tenure['rate'],
                        mode='lines+markers',
                        line=dict(color=primary_color, width=3),
                        marker=dict(size=12, color=primary_color),
                        text=[f"{val:.1f}%" for val in churn_by_tenure['rate']],
                        textposition='top center'
                    )
                ])
                fig.update_layout(
                    title="Churn Rate Trend by Tenure",
                    xaxis_title="Tenure (Months)",
                    yaxis_title="Churn Rate (%)",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

# Tab 2: Demographics
with tab2:
    st.markdown("## 👥 Customer Demographics Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Age Distribution
        if 'age' in df.columns:
            fig = px.histogram(
                df,
                x='age',
                nbins=30,
                title="Age Distribution",
                color_discrete_sequence=[primary_color]
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                xaxis_title="Age",
                yaxis_title="Count",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Gender Distribution
        if 'gender' in df.columns:
            gender_counts = df['gender'].value_counts()
            fig = go.Figure(data=[go.Bar(
                x=gender_counts.index,
                y=gender_counts.values,
                marker=dict(color=[primary_color, '#FF4460']),
                text=gender_counts.values,
                textposition='outside'
            )])
            fig.update_layout(
                title="Gender Distribution",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                xaxis_title="Gender",
                yaxis_title="Count",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Gender vs Churn
        if 'gender' in df.columns and 'churn' in df.columns:
            churn_by_gender = df.groupby('gender')['churn'].agg(['sum', 'count'])
            churn_by_gender['rate'] = (churn_by_gender['sum'] / churn_by_gender['count']) * 100
            
            fig = go.Figure(data=[
                go.Bar(
                    x=churn_by_gender.index,
                    y=churn_by_gender['rate'],
                    marker=dict(color=[primary_color, '#00FF88']),
                    text=[f"{val:.1f}%" for val in churn_by_gender['rate']],
                    textposition='outside'
                )
            ])
            fig.update_layout(
                title="Churn Rate by Gender",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                xaxis_title="Gender",
                yaxis_title="Churn Rate (%)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Age vs Churn
        if 'age' in df.columns and 'churn' in df.columns:
            df['age_bucket'] = pd.cut(df['age'], bins=[0, 25, 35, 45, 55, 100], 
                                      labels=['18-25', '26-35', '36-45', '46-55', '56+'])
            churn_by_age = df.groupby('age_bucket')['churn'].agg(['sum', 'count'])
            churn_by_age['rate'] = (churn_by_age['sum'] / churn_by_age['count']) * 100
            
            fig = go.Figure(data=[
                go.Bar(
                    x=churn_by_age.index.astype(str),
                    y=churn_by_age['rate'],
                    marker=dict(
                        color=churn_by_age['rate'],
                        colorscale='Viridis',
                        showscale=True
                    ),
                    text=[f"{val:.1f}%" for val in churn_by_age['rate']],
                    textposition='outside'
                )
            ])
            fig.update_layout(
                title="Churn Rate by Age Group",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                xaxis_title="Age Group",
                yaxis_title="Churn Rate (%)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

# Tab 3: Revenue Insights
with tab3:
    st.markdown("## 💰 Revenue & Financial Analysis")
    
    revenue_col = None
    if 'monthly_charges' in df.columns:
        revenue_col = 'monthly_charges'
    elif 'monthly_mrr' in df.columns:
        revenue_col = 'monthly_mrr'
    elif 'account_balance' in df.columns:
        revenue_col = 'account_balance'
    
    if revenue_col:
        col1, col2 = st.columns(2)
        
        with col1:
            # Revenue Distribution
            fig = px.histogram(
                df,
                x=revenue_col,
                nbins=40,
                title=f"{revenue_col.replace('_', ' ').title()} Distribution",
                color_discrete_sequence=[primary_color]
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Revenue by Churn
            if 'churn' in df.columns:
                fig = px.box(
                    df,
                    x='churn',
                    y=revenue_col,
                    title=f"{revenue_col.replace('_', ' ').title()} by Churn Status",
                    color='churn',
                    color_discrete_map={0: '#00FF88', 1: '#FF4460'},
                    labels={'churn': 'Churned'}
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#FAFAFA'),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Revenue Summary
        st.markdown("### 💵 Revenue Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_revenue = df[revenue_col].mean()
            st.metric("Average Revenue", f"${avg_revenue:.2f}")
        
        with col2:
            median_revenue = df[revenue_col].median()
            st.metric("Median Revenue", f"${median_revenue:.2f}")
        
        with col3:
            if 'churn' in df.columns:
                churned_revenue = df[df['churn'] == 1][revenue_col].sum()
                st.metric("Revenue at Risk", f"${churned_revenue:,.0f}")
        
        with col4:
            if 'churn' in df.columns:
                retained_revenue = df[df['churn'] == 0][revenue_col].sum()
                st.metric("Retained Revenue", f"${retained_revenue:,.0f}")

# Tab 4: Correlations
with tab4:
    st.markdown("## 📉 Feature Correlations")
    
    # Select only numeric columns
    numeric_df = df.select_dtypes(include=[np.number])
    
    if len(numeric_df.columns) > 1:
        # Correlation heatmap
        corr_matrix = numeric_df.corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values.round(2),
            texttemplate='%{text}',
            textfont={"size": 10},
            colorbar=dict(title="Correlation")
        ))
        
        fig.update_layout(
            title="Feature Correlation Heatmap",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=600,
            xaxis=dict(tickangle=-45)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Top correlations with churn
        if 'churn' in numeric_df.columns:
            st.markdown("### 🎯 Top Features Correlated with Churn")
            churn_corr = numeric_df.corr()['churn'].drop('churn').sort_values(ascending=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Positive Correlations** (Higher = More Churn)")
                top_positive = churn_corr.head(5)
                for feature, corr in top_positive.items():
                    st.markdown(f"- **{feature}**: {corr:.3f}")
            
            with col2:
                st.markdown("**Negative Correlations** (Higher = Less Churn)")
                top_negative = churn_corr.tail(5)
                for feature, corr in top_negative.items():
                    st.markdown(f"- **{feature}**: {corr:.3f}")
    else:
        st.warning("Not enough numeric columns for correlation analysis")

# Tab 5: Distribution Analysis
with tab5:
    st.markdown("## 🔍 Feature Distribution Analysis")
    
    # Select a feature to analyze
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_cols:
        selected_feature = st.selectbox("Select Feature to Analyze", numeric_cols)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribution plot
            fig = px.histogram(
                df,
                x=selected_feature,
                nbins=50,
                title=f"Distribution of {selected_feature}",
                color_discrete_sequence=[primary_color],
                marginal="box"
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Statistics
            st.markdown(f"### 📊 Statistics for {selected_feature}")
            stats = df[selected_feature].describe()
            
            stats_df = pd.DataFrame({
                'Statistic': ['Count', 'Mean', 'Std Dev', 'Min', '25%', 'Median', '75%', 'Max'],
                'Value': [
                    f"{stats['count']:.0f}",
                    f"{stats['mean']:.2f}",
                    f"{stats['std']:.2f}",
                    f"{stats['min']:.2f}",
                    f"{stats['25%']:.2f}",
                    f"{stats['50%']:.2f}",
                    f"{stats['75%']:.2f}",
                    f"{stats['max']:.2f}"
                ]
            })
            st.dataframe(stats_df, use_container_width=True, hide_index=True)

# Action Buttons
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("➡️ Proceed to Feature Engineering", use_container_width=True, type="primary"):
        st.switch_page("pages/04_🔧_Feature_Engineering.py")
