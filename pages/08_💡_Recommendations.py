import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Recommendations", page_icon="💡", layout="wide")
load_custom_css()

current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    f"AI-Powered Retention Recommendations - {current_industry}",
    "Personalized retention strategies based on ML insights",
    "💡"
)

# Check if predictions exist
if not st.session_state.get('model_trained', False):
    st.error("⚠️ No predictions available. Please train a model first.")
    if st.button("Go to Model Training", type="primary"):
        st.switch_page("pages/05_🤖_Model_Training.py")
    st.stop()

# Get prediction data
best_model_name = st.session_state.get('best_model')
best_model_data = st.session_state.trained_models[best_model_name]
y_pred_proba = best_model_data['predictions_proba']
y_test = st.session_state.y_test

# Create recommendations dataframe
recommendations_df = pd.DataFrame({
    'Customer_Index': range(len(y_pred_proba)),
    'Churn_Probability': y_pred_proba,
    'Risk_Level': pd.cut(y_pred_proba, bins=[0, 0.3, 0.7, 1.0], labels=['Low', 'Medium', 'High'])
})

# Industry-specific recommendation engine
def generate_recommendations(risk_level, industry, customer_data=None):
    """Generate industry-specific recommendations based on risk level"""
    
    recommendations = {
        'Telecom': {
            'High': {
                'priority': '🔴 URGENT',
                'actions': [
                    '📞 **Immediate Personal Outreach**: Call within 24 hours with retention specialist',
                    '💰 **Premium Retention Offer**: 30% discount for 6 months + free premium features',
                    '🎁 **Loyalty Reward**: Free device upgrade or $200 credit',
                    '🔧 **Technical Review**: Free network optimization and support package',
                    '📋 **Contract Restructure**: Flexible contract terms with no penalty'
                ],
                'timeline': 'Within 24-48 hours',
                'estimated_cost': '$200-500',
                'success_rate': '60-75%'
            },
            'Medium': {
                'priority': '🟡 MONITOR',
                'actions': [
                    '📧 **Engagement Campaign**: Personalized email highlighting unused features',
                    '🎯 **Value Demonstration**: Share usage analytics and savings report',
                    '💳 **Incentive Offer**: 15% discount or bonus data for 3 months',
                    '🤝 **Check-in Call**: Proactive satisfaction survey with support offer',
                    '📱 **Feature Activation**: Assisted setup of premium features'
                ],
                'timeline': 'Within 1 week',
                'estimated_cost': '$50-150',
                'success_rate': '70-80%'
            },
            'Low': {
                'priority': '🟢 MAINTAIN',
                'actions': [
                    '⭐ **Satisfaction Survey**: Request feedback and testimonial',
                    '🎖️ **Loyalty Recognition**: Thank you message + loyalty points',
                    '📈 **Upsell Opportunity**: Introduce premium features or family plans',
                    '👥 **Referral Program**: Incentivize referrals with credits',
                    '📰 **Newsletter**: Keep engaged with product updates'
                ],
                'timeline': 'Ongoing monthly',
                'estimated_cost': '$10-30',
                'success_rate': '90-95%'
            }
        },
        'SaaS': {
            'High': {
                'priority': '🔴 URGENT',
                'actions': [
                    '🎓 **Executive Business Review**: C-level meeting to align on ROI',
                    '💎 **Free Tier Upgrade**: 3-month complimentary premium tier',
                    '👨‍💼 **Dedicated Success Manager**: Assign CSM for onboarding & optimization',
                    '🛠️ **Custom Integration**: Free API integration or custom feature',
                    '📊 **ROI Workshop**: Demonstrate value with data-driven insights'
                ],
                'timeline': 'Within 24 hours',
                'estimated_cost': '$500-2000',
                'success_rate': '55-70%'
            },
            'Medium': {
                'priority': '🟡 MONITOR',
                'actions': [
                    '🎯 **Feature Adoption Campaign**: Guided tours of unused features',
                    '📚 **Training Session**: Free personalized training webinar',
                    '🤖 **Automation Setup**: Help configure automation workflows',
                    '💬 **Engagement Check**: Bi-weekly usage reports with tips',
                    '🎁 **Bonus Credits**: Add-on features or API calls for free'
                ],
                'timeline': 'Within 3-5 days',
                'estimated_cost': '$100-300',
                'success_rate': '75-85%'
            },
            'Low': {
                'priority': '🟢 MAINTAIN',
                'actions': [
                    '🌟 **Power User Recognition**: Feature as success story',
                    '🚀 **Early Access**: Beta features and product roadmap input',
                    '💼 **Account Expansion**: Identify upsell opportunities',
                    '🤝 **Community Involvement**: Invite to user advisory board',
                    '📣 **Advocacy Program**: Referral rewards and case study opportunity'
                ],
                'timeline': 'Quarterly',
                'estimated_cost': '$20-50',
                'success_rate': '92-97%'
            }
        },
        'Banking': {
            'High': {
                'priority': '🔴 URGENT',
                'actions': [
                    '🏦 **Branch Manager Meeting**: In-person relationship review',
                    '💰 **Rate Improvement**: Better interest rates or fee waivers',
                    '🎁 **Welcome Back Bonus**: $500 retention bonus or cashback',
                    '📈 **Financial Planning**: Free wealth management consultation',
                    '💳 **Product Bundle**: Exclusive multi-product package with benefits'
                ],
                'timeline': 'Within 48 hours',
                'estimated_cost': '$300-1000',
                'success_rate': '50-65%'
            },
            'Medium': {
                'priority': '🟡 MONITOR',
                'actions': [
                    '📞 **Relationship Call**: Check satisfaction and address concerns',
                    '🎯 **Digital Banking Promotion**: Highlight mobile app benefits',
                    '💎 **Loyalty Rewards**: Bonus points or cashback promotion',
                    '🏠 **Cross-sell Opportunity**: Home loan pre-approval or credit card upgrade',
                    '📊 **Financial Health Review**: Complimentary financial checkup'
                ],
                'timeline': 'Within 1 week',
                'estimated_cost': '$100-250',
                'success_rate': '70-82%'
            },
            'Low': {
                'priority': '🟢 MAINTAIN',
                'actions': [
                    '🌟 **VIP Status**: Upgrade to preferred customer tier',
                    '📱 **Digital Engagement**: Promote new digital features',
                    '💼 **Wealth Management**: Introduce investment products',
                    '👨‍👩‍👧 **Family Banking**: Offer family banking packages',
                    '🎖️ **Anniversary Recognition**: Special rates on account anniversary'
                ],
                'timeline': 'Ongoing',
                'estimated_cost': '$30-75',
                'success_rate': '88-94%'
            }
        }
    }
    
    return recommendations.get(industry, recommendations['Telecom']).get(risk_level, recommendations['Telecom']['Low'])

# Summary metrics
st.markdown("## 📊 Recommendations Overview")

col1, col2, col3, col4 = st.columns(4)

high_risk_count = len(recommendations_df[recommendations_df['Risk_Level'] == 'High'])
medium_risk_count = len(recommendations_df[recommendations_df['Risk_Level'] == 'Medium'])
low_risk_count = len(recommendations_df[recommendations_df['Risk_Level'] == 'Low'])

with col1:
    st.metric("🔴 High Risk Actions", high_risk_count, help="Urgent intervention required")

with col2:
    st.metric("🟡 Medium Risk Actions", medium_risk_count, help="Proactive monitoring needed")

with col3:
    st.metric("🟢 Low Risk Actions", low_risk_count, help="Maintenance activities")

with col4:
    total_actions = high_risk_count * 5 + medium_risk_count * 5 + low_risk_count * 5
    st.metric("Total Action Items", total_actions)

st.markdown("---")

# Tabbed interface
tab1, tab2, tab3 = st.tabs([
    "🎯 Risk-Based Strategies",
    "👤 Individual Recommendations",
    "📋 Action Plan"
])

# Tab 1: Risk-Based Strategies
with tab1:
    st.markdown("## 🎯 Retention Strategies by Risk Level")
    
    risk_levels = ['High', 'Medium', 'Low']
    
    for risk_level in risk_levels:
        recommendations = generate_recommendations(risk_level, current_industry)
        customer_count = len(recommendations_df[recommendations_df['Risk_Level'] == risk_level])
        
        with st.expander(f"{recommendations['priority']} Risk - {customer_count} Customers", expanded=(risk_level=='High')):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"### Recommended Actions")
                for action in recommendations['actions']:
                    st.markdown(action)
            
            with col2:
                st.markdown("### 📈 Strategy Metrics")
                st.metric("Timeline", recommendations['timeline'])
                st.metric("Est. Cost/Customer", recommendations['estimated_cost'])
                st.metric("Success Rate", recommendations['success_rate'])
                
                # Calculate total potential impact
                if customer_count > 0:
                    cost_range = recommendations['estimated_cost'].replace('$', '').split('-')
                    avg_cost = (int(cost_range[0]) + int(cost_range[1])) / 2
                    total_cost = avg_cost * customer_count
                    st.metric("Total Investment", f"${total_cost:,.0f}")

# Tab 2: Individual Recommendations
with tab2:
    st.markdown("## 👤 Personalized Customer Recommendations")
    
    # Customer selector
    customer_idx = st.selectbox(
        "Select Customer",
        range(len(recommendations_df)),
        format_func=lambda x: f"Customer #{x+1} - {recommendations_df.iloc[x]['Risk_Level']} Risk ({recommendations_df.iloc[x]['Churn_Probability']*100:.1f}%)"
    )
    
    customer = recommendations_df.iloc[customer_idx]
    risk_level = customer['Risk_Level']
    churn_prob = customer['Churn_Probability']
    
    # Display customer risk
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Churn Probability", f"{churn_prob*100:.1f}%")
    with col2:
        risk_emoji = {'Low': '🟢', 'Medium': '🟡', 'High': '🔴'}
        st.metric("Risk Level", f"{risk_emoji[risk_level]} {risk_level}")
    with col3:
        priority = {'Low': 'Standard', 'Medium': 'Elevated', 'High': 'URGENT'}
        st.metric("Priority", priority[risk_level])
    
    # Get recommendations
    recommendations = generate_recommendations(risk_level, current_industry)
    
    # Display recommendations
    st.markdown("### 💡 Recommended Actions")
    
    for idx, action in enumerate(recommendations['actions'], 1):
        st.markdown(f"**{idx}.** {action}")
    
    # Implementation timeline
    st.markdown("### ⏱️ Implementation Plan")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"""
        **Timeframe:** {recommendations['timeline']}
        
        **Estimated Cost:** {recommendations['estimated_cost']}
        
        **Expected Success Rate:** {recommendations['success_rate']}
        """)
    
    with col2:
        st.success(f"""
        **Next Steps:**
        
        1. Assign to retention specialist
        2. Prepare offer/materials
        3. Schedule outreach
        4. Track response
        5. Measure outcome
        """)

# Tab 3: Action Plan
with tab3:
    st.markdown("## 📋 Comprehensive Action Plan")
    
    # Generate action plan
    action_plan = []
    
    for idx, row in recommendations_df.iterrows():
        risk_level = row['Risk_Level']
        recommendations = generate_recommendations(risk_level, current_industry)
        
        action_plan.append({
            'Customer_ID': f"Customer #{idx+1}",
            'Risk_Level': risk_level,
            'Churn_Probability': f"{row['Churn_Probability']*100:.1f}%",
            'Priority': recommendations['priority'],
            'Primary_Action': recommendations['actions'][0][:50] + '...',
            'Timeline': recommendations['timeline'],
            'Est_Cost': recommendations['estimated_cost']
        })
    
    action_df = pd.DataFrame(action_plan)
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        risk_filter = st.multiselect(
            "Filter by Risk Level",
            ['Low', 'Medium', 'High'],
            default=['High', 'Medium']
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ['Risk Level', 'Churn Probability', 'Timeline']
        )
    
    # Apply filters
    filtered_df = action_df[action_df['Risk_Level'].isin(risk_filter)]
    
    if sort_by == 'Risk Level':
        filtered_df = filtered_df.sort_values('Risk_Level', ascending=False)
    elif sort_by == 'Churn Probability':
        filtered_df = filtered_df.sort_values('Churn_Probability', ascending=False)
    
    # Display action plan
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    
    # Export action plan
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Export Action Plan", use_container_width=True):
            csv = action_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"retention_action_plan_{current_industry}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("➡️ Real-Time Monitoring", use_container_width=True, type="primary"):
            st.switch_page("pages/09_📡_Real_Time_Monitoring.py")
