import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Churn Prediction", page_icon="🎯", layout="wide")
load_custom_css()

# Check if model is trained
if not st.session_state.get('model_trained', False):
    st.error("⚠️ No trained model found! Please train a model first.")
    if st.button("Go to Model Training", type="primary"):
        st.switch_page("pages/05_🤖_Model_Training.py")
    st.stop()

df = st.session_state.df.copy()
current_industry = st.session_state.get('industry', 'Telecom')
best_model_name = st.session_state.get('best_model')
best_model_data = st.session_state.trained_models[best_model_name]

page_header(
    f"Churn Prediction Dashboard - {current_industry}",
    f"Identify at-risk customers using {best_model_name}",
    "🎯"
)

# Get predictions
X_test = st.session_state.X_test
y_test = st.session_state.y_test
y_pred = best_model_data['predictions']
y_pred_proba = best_model_data['predictions_proba']

# Create predictions dataframe
predictions_df = pd.DataFrame({
    'Actual_Churn': y_test.values,
    'Predicted_Churn': y_pred,
    'Churn_Probability': y_pred_proba
})

# Add risk categories
predictions_df['Risk_Level'] = pd.cut(
    predictions_df['Churn_Probability'],
    bins=[0, 0.3, 0.7, 1.0],
    labels=['Low Risk', 'Medium Risk', 'High Risk']
)

# Summary Metrics
st.markdown("## 📊 Prediction Summary")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_predictions = len(predictions_df)
    st.metric("Total Predictions", f"{total_predictions:,}")

with col2:
    high_risk = len(predictions_df[predictions_df['Risk_Level'] == 'High Risk'])
    st.metric("High Risk", f"{high_risk:,}", delta=f"{(high_risk/total_predictions*100):.1f}%")

with col3:
    medium_risk = len(predictions_df[predictions_df['Risk_Level'] == 'Medium Risk'])
    st.metric("Medium Risk", f"{medium_risk:,}", delta=f"{(medium_risk/total_predictions*100):.1f}%")

with col4:
    low_risk = len(predictions_df[predictions_df['Risk_Level'] == 'Low Risk'])
    st.metric("Low Risk", f"{low_risk:,}", delta=f"{(low_risk/total_predictions*100):.1f}%")

with col5:
    avg_risk = predictions_df['Churn_Probability'].mean() * 100
    st.metric("Avg Risk Score", f"{avg_risk:.1f}%")

st.markdown("---")

# Visualizations
tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Risk Distribution",
    "📊 Customer Segments",
    "🔍 Individual Analysis",
    "📈 Probability Analysis"
])

# Tab 1: Risk Distribution
with tab1:
    st.markdown("### 🎯 Risk Level Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk level pie chart
        risk_counts = predictions_df['Risk_Level'].value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=risk_counts.index,
            values=risk_counts.values,
            hole=0.4,
            marker=dict(colors=['#00FF88', '#FFB846', '#FF4460']),
            textinfo='label+percent+value',
            textfont=dict(size=14, color='white')
        )])
        
        fig.update_layout(
            title="Customer Distribution by Risk Level",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Risk level bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=risk_counts.index,
                y=risk_counts.values,
                marker=dict(color=['#00FF88', '#FFB846', '#FF4460']),
                text=risk_counts.values,
                textposition='outside',
                textfont=dict(size=16, color='#FAFAFA')
            )
        ])
        
        fig.update_layout(
            title="Customer Count by Risk Level",
            xaxis_title="Risk Level",
            yaxis_title="Number of Customers",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Probability distribution - COMPLETELY FIXED
    st.markdown("### 📊 Churn Probability Distribution")
    
    # Create separate traces for each risk level
    fig = go.Figure()
    
    # Get data for each risk level
    low_risk_data = predictions_df[predictions_df['Risk_Level'] == 'Low Risk']['Churn_Probability']
    medium_risk_data = predictions_df[predictions_df['Risk_Level'] == 'Medium Risk']['Churn_Probability']
    high_risk_data = predictions_df[predictions_df['Risk_Level'] == 'High Risk']['Churn_Probability']
    
    # Add histogram for each risk level
    if len(low_risk_data) > 0:
        fig.add_trace(go.Histogram(
            x=low_risk_data,
            name='Low Risk',
            marker=dict(color='#00FF88'),
            nbinsx=50,
            opacity=0.7
        ))
    
    if len(medium_risk_data) > 0:
        fig.add_trace(go.Histogram(
            x=medium_risk_data,
            name='Medium Risk',
            marker=dict(color='#FFB846'),
            nbinsx=50,
            opacity=0.7
        ))
    
    if len(high_risk_data) > 0:
        fig.add_trace(go.Histogram(
            x=high_risk_data,
            name='High Risk',
            marker=dict(color='#FF4460'),
            nbinsx=50,
            opacity=0.7
        ))
    
    fig.update_layout(
        title="Distribution of Churn Probabilities by Risk Level",
        xaxis_title="Churn Probability",
        yaxis_title="Count",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#FAFAFA'),
        height=400,
        barmode='overlay'
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Tab 2: Customer Segments
with tab2:
    st.markdown("### 📊 Customer Segmentation Analysis")
    
    # Add original customer data to predictions
    test_indices = y_test.index
    customer_data = df.loc[test_indices].copy()
    customer_data['Churn_Probability'] = y_pred_proba
    customer_data['Risk_Level'] = predictions_df['Risk_Level'].values
    customer_data['Predicted_Churn'] = y_pred
    
    # Segment analysis by various features
    col1, col2 = st.columns(2)
    
    with col1:
        # By contract type or subscription tier
        segment_col = None
        if 'contract_type' in customer_data.columns:
            segment_col = 'contract_type'
        elif 'subscription_tier' in customer_data.columns:
            segment_col = 'subscription_tier'
        elif 'account_type' in customer_data.columns:
            segment_col = 'account_type'
        
        if segment_col and customer_data[segment_col].nunique() > 0:
            risk_by_segment = customer_data.groupby([segment_col, 'Risk_Level']).size().unstack(fill_value=0)
            
            fig = go.Figure()
            colors = {'Low Risk': '#00FF88', 'Medium Risk': '#FFB846', 'High Risk': '#FF4460'}
            
            for risk_level in ['Low Risk', 'Medium Risk', 'High Risk']:
                if risk_level in risk_by_segment.columns:
                    fig.add_trace(go.Bar(
                        name=risk_level,
                        x=risk_by_segment.index.astype(str),
                        y=risk_by_segment[risk_level],
                        marker=dict(color=colors[risk_level])
                    ))
            
            fig.update_layout(
                title=f"Risk Distribution by {segment_col.replace('_', ' ').title()}",
                barmode='stack',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No categorical segment column found for analysis")
    
    with col2:
        # Average probability by segment
        if segment_col and customer_data[segment_col].nunique() > 0:
            avg_prob = customer_data.groupby(segment_col)['Churn_Probability'].mean().sort_values(ascending=False)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=avg_prob.index.astype(str),
                    y=avg_prob.values * 100,
                    marker=dict(
                        color=avg_prob.values,
                        colorscale='Reds',
                        showscale=True
                    ),
                    text=[f"{val*100:.1f}%" for val in avg_prob.values],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title=f"Average Churn Probability by {segment_col.replace('_', ' ').title()}",
                xaxis_title=segment_col.replace('_', ' ').title(),
                yaxis_title="Churn Probability (%)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No categorical segment column found for analysis")
    
    # Top high-risk customers table
    st.markdown("### 🚨 Top High-Risk Customers")
    
    high_risk_customers = customer_data[customer_data['Risk_Level'] == 'High Risk'].sort_values(
        'Churn_Probability', ascending=False
    ).head(20)
    
    if len(high_risk_customers) > 0:
        display_cols = ['Churn_Probability', 'Risk_Level']
        
        # Add relevant columns based on what exists
        for col in ['monthly_charges', 'tenure_months', 'monthly_mrr', 'account_balance', 'total_charges']:
            if col in high_risk_customers.columns:
                display_cols.append(col)
        
        display_df = high_risk_customers[display_cols].copy()
        display_df['Churn_Probability'] = (display_df['Churn_Probability'] * 100).round(2).astype(str) + '%'
        
        st.dataframe(display_df, use_container_width=True)
    else:
        st.success("✅ No high-risk customers found!")

# Tab 3: Individual Analysis
with tab3:
    st.markdown("### 🔍 Individual Customer Analysis")
    
    # Customer selector
    customer_index = st.selectbox(
        "Select Customer Index",
        range(len(predictions_df)),
        format_func=lambda x: f"Customer #{x+1}"
    )
    
    # Get customer data
    customer = predictions_df.iloc[customer_index]
    churn_prob = customer['Churn_Probability']
    risk_level = customer['Risk_Level']
    actual = customer['Actual_Churn']
    predicted = customer['Predicted_Churn']
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Churn Probability", f"{churn_prob*100:.1f}%")
    with col2:
        risk_color = {
            'Low Risk': '🟢',
            'Medium Risk': '🟡',
            'High Risk': '🔴'
        }
        st.metric("Risk Level", f"{risk_color.get(risk_level, '⚪')} {risk_level}")
    with col3:
        st.metric("Actual Status", "Churned" if actual == 1 else "Retained")
    with col4:
        st.metric("Prediction", "Churned" if predicted == 1 else "Retained")
    
    # Visual indicator
    col1, col2 = st.columns(2)
    
    with col1:
        # Gauge chart
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=churn_prob * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Churn Risk Score", 'font': {'color': '#FAFAFA', 'size': 24}},
            delta={'reference': 50, 'increasing': {'color': "red"}},
            gauge={
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#FAFAFA"},
                'bar': {'color': "#00D9FF"},
                'bgcolor': "rgba(255,255,255,0.1)",
                'borderwidth': 2,
                'bordercolor': "#FAFAFA",
                'steps': [
                    {'range': [0, 30], 'color': 'rgba(0, 255, 136, 0.3)'},
                    {'range': [30, 70], 'color': 'rgba(255, 184, 70, 0.3)'},
                    {'range': [70, 100], 'color': 'rgba(255, 68, 96, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 70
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
        st.markdown("#### 📋 Recommendation")
        
        if churn_prob >= 0.7:
            st.error("""
            **🚨 URGENT ACTION REQUIRED**
            - Immediate outreach by retention team
            - Offer personalized retention package
            - Schedule priority customer call
            - Apply loyalty discount
            """)
        elif churn_prob >= 0.3:
            st.warning("""
            **⚠️ PREVENTIVE ACTION**
            - Monitor engagement closely
            - Send satisfaction survey
            - Highlight unused features
            - Offer support session
            """)
        else:
            st.success("""
            **✅ LOW RISK - MAINTAIN**
            - Continue regular engagement
            - Opportunity for upsell
            - Request testimonial/referral
            - Standard customer care
            """)

# Tab 4: Probability Analysis
with tab4:
    st.markdown("### 📈 Probability Distribution Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Cumulative distribution
        sorted_probs = np.sort(predictions_df['Churn_Probability'])
        cumulative = np.arange(1, len(sorted_probs) + 1) / len(sorted_probs)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=sorted_probs,
            y=cumulative,
            mode='lines',
            line=dict(color='#00D9FF', width=3),
            fill='tozeroy',
            name='Cumulative Distribution'
        ))
        
        fig.update_layout(
            title="Cumulative Probability Distribution",
            xaxis_title="Churn Probability",
            yaxis_title="Cumulative Percentage",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Probability ranges
        bins = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        predictions_df['Prob_Range'] = pd.cut(predictions_df['Churn_Probability'], bins=bins)
        range_counts = predictions_df['Prob_Range'].value_counts().sort_index()
        
        fig = go.Figure(data=[
            go.Bar(
                x=[str(interval) for interval in range_counts.index],
                y=range_counts.values,
                marker=dict(
                    color=range_counts.values,
                    colorscale='Reds',
                    showscale=True
                ),
                text=range_counts.values,
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title="Customers by Probability Range",
            xaxis_title="Probability Range",
            yaxis_title="Customer Count",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400,
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)

# Export Section
st.markdown("---")
st.markdown("## 💾 Export Predictions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📥 Download All Predictions", use_container_width=True):
        csv = predictions_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"churn_predictions_{current_industry}.csv",
            mime="text/csv"
        )

with col2:
    if st.button("📥 Download High-Risk Only", use_container_width=True):
        high_risk_df = predictions_df[predictions_df['Risk_Level'] == 'High Risk']
        if len(high_risk_df) > 0:
            csv = high_risk_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"high_risk_customers_{current_industry}.csv",
                mime="text/csv"
            )
        else:
            st.info("No high-risk customers to export")

with col3:
    if st.button("➡️ Run Retention Simulator", use_container_width=True, type="primary"):
        st.switch_page("pages/07_🎮_Retention_Simulator.py")
