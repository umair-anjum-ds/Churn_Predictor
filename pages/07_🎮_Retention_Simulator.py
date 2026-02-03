import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from copy import deepcopy

st.set_page_config(page_title="Retention Simulator", page_icon="🎮", layout="wide")
load_custom_css()

# Check if model is trained
if not st.session_state.get('model_trained', False):
    st.error("⚠️ No trained model found! Please train a model first.")
    if st.button("Go to Model Training", type="primary"):
        st.switch_page("pages/05_🤖_Model_Training.py")
    st.stop()

current_industry = st.session_state.get('industry', 'Telecom')
best_model_name = st.session_state.get('best_model')
best_model = st.session_state.trained_models[best_model_name]['model']

page_header(
    f"Retention Strategy Simulator - {current_industry}",
    "Test retention strategies and predict their impact before implementation",
    "🎮"
)

# Initialize session state for scenarios
if 'scenarios' not in st.session_state:
    st.session_state.scenarios = {}
if 'baseline_scenario' not in st.session_state:
    st.session_state.baseline_scenario = None

st.markdown("## 🎯 Scenario Builder")

# Get a sample customer for simulation
df = st.session_state.df.copy()
feature_names = st.session_state.feature_names

# Select customer
col1, col2 = st.columns([2, 1])

with col1:
    customer_selector = st.selectbox(
        "Select Customer to Simulate",
        range(min(100, len(df))),
        format_func=lambda x: f"Customer #{x+1}"
    )

with col2:
    if st.button("🎲 Random Customer", use_container_width=True):
        st.session_state.random_customer = np.random.randint(0, min(100, len(df)))
        st.rerun()

if 'random_customer' in st.session_state:
    customer_selector = st.session_state.random_customer

# Get customer data
customer_data = df.iloc[customer_selector][feature_names].to_dict()

# Create baseline
if st.session_state.baseline_scenario is None:
    st.session_state.baseline_scenario = customer_data.copy()

baseline = st.session_state.baseline_scenario

# Calculate baseline prediction
baseline_features = np.array([baseline[f] for f in feature_names]).reshape(1, -1)
if st.session_state.scaler:
    baseline_features = st.session_state.scaler.transform(baseline_features)

baseline_prob = best_model.predict_proba(baseline_features)[0][1]

# Display baseline
st.markdown("### 📊 Baseline Customer Profile")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Current Churn Risk", f"{baseline_prob*100:.1f}%")
with col2:
    risk_level = "🔴 High" if baseline_prob >= 0.7 else "🟡 Medium" if baseline_prob >= 0.3 else "🟢 Low"
    st.metric("Risk Level", risk_level)
with col3:
    retention_prob = (1 - baseline_prob) * 100
    st.metric("Retention Probability", f"{retention_prob:.1f}%")
with col4:
    # Calculate potential revenue impact
    if 'monthly_charges' in customer_data:
        revenue = customer_data['monthly_charges'] * 12
    elif 'monthly_mrr' in customer_data:
        revenue = customer_data['monthly_mrr'] * 12
    elif 'account_balance' in customer_data:
        revenue = customer_data['account_balance'] * 0.02
    else:
        revenue = 1000
    st.metric("Annual Revenue Value", f"${revenue:,.0f}")

st.markdown("---")

# Scenario Tabs
tab1, tab2, tab3 = st.tabs([
    "🎨 Create Scenarios",
    "📊 Compare Results",
    "💰 ROI Analysis"
])

# Tab 1: Create Scenarios
with tab1:
    st.markdown("### 🛠️ Build Retention Scenarios")
    
    scenario_name = st.text_input("Scenario Name", value="Retention Strategy 1")
    
    st.markdown("#### Adjust Customer Features")
    
    # Industry-specific intervention options
    if current_industry == "Telecom":
        interventions = {
            "Discount Package": {"monthly_charges": -0.2, "description": "20% discount on monthly charges"},
            "Contract Upgrade": {"contract_type": 1, "description": "Upgrade to yearly contract"},
            "Add Premium Support": {"tech_support": 1, "description": "Include premium tech support"},
            "Data Plan Upgrade": {"data_usage_gb": 1.5, "description": "50% more data allowance"},
            "Reduce Support Tickets": {"support_tickets": -0.5, "description": "Improve service quality"}
        }
    elif current_industry == "SaaS":
        interventions = {
            "Feature Training": {"feature_adoption_rate": 1.3, "description": "Increase feature adoption by 30%"},
            "Tier Upgrade": {"subscription_tier": 1, "description": "Free tier upgrade for 3 months"},
            "Increase Engagement": {"login_frequency": 1.5, "description": "50% more logins via gamification"},
            "Add Support": {"support_tickets": -0.3, "description": "Proactive support outreach"},
            "Seat Expansion": {"active_users": 1.2, "description": "20% more active users"}
        }
    else:  # Banking
        interventions = {
            "Interest Rate Boost": {"account_balance": 1.1, "description": "10% higher balance (better rates)"},
            "Product Bundle": {"num_products": 1, "description": "Add one more product"},
            "Digital Adoption": {"digital_banking_usage": 1.4, "description": "40% more digital usage"},
            "Relationship Manager": {"branch_visits_year": 1.3, "description": "30% more personal touchpoints"},
            "Loyalty Rewards": {"credit_score": 20, "description": "Credit improvement program"}
        }
    
    st.markdown("#### 🎯 Quick Intervention Strategies")
    
    selected_interventions = []
    
    cols = st.columns(3)
    for idx, (intervention_name, intervention_data) in enumerate(interventions.items()):
        with cols[idx % 3]:
            if st.checkbox(intervention_name, key=f"intervention_{idx}"):
                selected_interventions.append((intervention_name, intervention_data))
                st.caption(intervention_data['description'])
    
    # Manual adjustments
    st.markdown("#### 🔧 Manual Feature Adjustments")
    
    modified_data = baseline.copy()
    
    # Create columns for feature adjustment
    num_cols = 3
    features_per_col = len(feature_names) // num_cols + 1
    cols = st.columns(num_cols)
    
    for idx, feature in enumerate(feature_names):
        col_idx = idx // features_per_col
        with cols[col_idx]:
            current_value = baseline[feature]
            
            # Determine if feature should be slider or number input
            if isinstance(current_value, (int, float)):
                min_val = current_value * 0.5 if current_value > 0 else -100
                max_val = current_value * 1.5 if current_value > 0 else 100
                
                new_value = st.number_input(
                    feature,
                    value=float(current_value),
                    min_value=float(min_val),
                    max_value=float(max_val),
                    step=float(abs(current_value) * 0.1) if current_value != 0 else 1.0,
                    key=f"feature_{feature}"
                )
                modified_data[feature] = new_value
    
    # Apply selected interventions
    for intervention_name, intervention_data in selected_interventions:
        for feature, change in intervention_data.items():
            if feature != 'description' and feature in modified_data:
                if isinstance(change, (int, float)):
                    if change < 1 and change > -1:  # Percentage change
                        modified_data[feature] = modified_data[feature] * (1 + change)
                    else:  # Absolute change
                        modified_data[feature] = modified_data[feature] + change
    
    # Calculate new prediction
    modified_features = np.array([modified_data[f] for f in feature_names]).reshape(1, -1)
    if st.session_state.scaler:
        modified_features = st.session_state.scaler.transform(modified_features)
    
    new_prob = best_model.predict_proba(modified_features)[0][1]
    
    # Show impact
    st.markdown("### 📈 Predicted Impact")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        prob_change = (new_prob - baseline_prob) * 100
        st.metric(
            "New Churn Risk",
            f"{new_prob*100:.1f}%",
            delta=f"{prob_change:.1f}%",
            delta_color="inverse"
        )
    
    with col2:
        retention_improvement = (baseline_prob - new_prob) * 100
        st.metric(
            "Risk Reduction",
            f"{abs(retention_improvement):.1f}%",
            delta="Improved" if retention_improvement > 0 else "Worsened"
        )
    
    with col3:
        success_prob = (1 - new_prob) * 100
        st.metric("Retention Probability", f"{success_prob:.1f}%")
    
    with col4:
        revenue_saved = revenue * (baseline_prob - new_prob)
        st.metric(
            "Potential Revenue Saved",
            f"${revenue_saved:,.0f}",
            delta=f"${abs(revenue_saved):,.0f}"
        )
    
    # Save scenario
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Save Scenario", use_container_width=True, type="primary"):
            st.session_state.scenarios[scenario_name] = {
                'data': modified_data.copy(),
                'baseline_prob': baseline_prob,
                'new_prob': new_prob,
                'interventions': [name for name, _ in selected_interventions],
                'revenue': revenue,
                'revenue_saved': revenue_saved
            }
            st.success(f"✅ Scenario '{scenario_name}' saved!")
    
    with col2:
        if st.button("🔄 Reset to Baseline", use_container_width=True):
            st.rerun()

# Tab 2: Compare Results
with tab2:
    st.markdown("### 📊 Scenario Comparison")
    
    if len(st.session_state.scenarios) == 0:
        st.info("💡 Create and save scenarios in the 'Create Scenarios' tab to compare them here.")
    else:
        # Comparison table
        comparison_data = {
            'Scenario': ['Baseline'],
            'Churn Risk': [f"{baseline_prob*100:.1f}%"],
            'Risk Reduction': ['0.0%'],
            'Retention Probability': [f"{(1-baseline_prob)*100:.1f}%"],
            'Revenue at Risk': [f"${revenue * baseline_prob:,.0f}"],
            'Potential Savings': ['$0']
        }
        
        for name, scenario in st.session_state.scenarios.items():
            comparison_data['Scenario'].append(name)
            comparison_data['Churn Risk'].append(f"{scenario['new_prob']*100:.1f}%")
            risk_reduction = (scenario['baseline_prob'] - scenario['new_prob']) * 100
            comparison_data['Risk Reduction'].append(f"{risk_reduction:.1f}%")
            comparison_data['Retention Probability'].append(f"{(1-scenario['new_prob'])*100:.1f}%")
            comparison_data['Revenue at Risk'].append(f"${scenario['revenue'] * scenario['new_prob']:,.0f}")
            comparison_data['Potential Savings'].append(f"${scenario['revenue_saved']:,.0f}")
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)
        
        # Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # Churn risk comparison
            scenarios_list = ['Baseline'] + list(st.session_state.scenarios.keys())
            risk_values = [baseline_prob * 100]
            for scenario in st.session_state.scenarios.values():
                risk_values.append(scenario['new_prob'] * 100)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=scenarios_list,
                    y=risk_values,
                    marker=dict(
                        color=risk_values,
                        colorscale='RdYlGn_r',
                        showscale=True,
                        colorbar=dict(title="Risk %")
                    ),
                    text=[f"{val:.1f}%" for val in risk_values],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title="Churn Risk Comparison",
                xaxis_title="Scenario",
                yaxis_title="Churn Risk (%)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Revenue savings comparison
            savings = [0]
            for scenario in st.session_state.scenarios.values():
                savings.append(scenario['revenue_saved'])
            
            fig = go.Figure(data=[
                go.Bar(
                    x=scenarios_list,
                    y=savings,
                    marker=dict(color='#00FF88'),
                    text=[f"${val:,.0f}" for val in savings],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title="Potential Revenue Savings",
                xaxis_title="Scenario",
                yaxis_title="Revenue Saved ($)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Best scenario recommendation
        if len(st.session_state.scenarios) > 0:
            best_scenario = max(st.session_state.scenarios.items(), 
                              key=lambda x: x[1]['revenue_saved'])
            
            st.success(f"""
            ### 🏆 Recommended Strategy: {best_scenario[0]}
            
            - **Risk Reduction:** {(best_scenario[1]['baseline_prob'] - best_scenario[1]['new_prob'])*100:.1f}%
            - **Revenue Saved:** ${best_scenario[1]['revenue_saved']:,.0f}
            - **Interventions:** {', '.join(best_scenario[1]['interventions'])}
            """)

# Tab 3: ROI Analysis
with tab3:
    st.markdown("### 💰 Return on Investment Analysis")
    
    if len(st.session_state.scenarios) == 0:
        st.info("💡 Create scenarios to analyze ROI")
    else:
        st.markdown("#### 💵 Define Intervention Costs")
        
        # Cost inputs
        col1, col2, col3 = st.columns(3)
        
        with col1:
            discount_cost = st.number_input("Discount/Promotion Cost ($)", 0, 10000, 500, 100)
        with col2:
            support_cost = st.number_input("Support/Service Cost ($)", 0, 5000, 200, 50)
        with col3:
            upgrade_cost = st.number_input("Upgrade/Feature Cost ($)", 0, 3000, 100, 50)
        
        # Calculate ROI for each scenario
        roi_data = []
        
        for name, scenario in st.session_state.scenarios.items():
            # Estimate total cost based on interventions
            total_cost = 0
            for intervention in scenario['interventions']:
                if 'Discount' in intervention or 'Rate' in intervention:
                    total_cost += discount_cost
                elif 'Support' in intervention or 'Service' in intervention:
                    total_cost += support_cost
                else:
                    total_cost += upgrade_cost
            
            revenue_saved = scenario['revenue_saved']
            net_benefit = revenue_saved - total_cost
            roi = (net_benefit / total_cost * 100) if total_cost > 0 else 0
            
            roi_data.append({
                'Scenario': name,
                'Total Cost': total_cost,
                'Revenue Saved': revenue_saved,
                'Net Benefit': net_benefit,
                'ROI (%)': roi,
                'Payback Period (months)': (total_cost / (revenue_saved/12)) if revenue_saved > 0 else 0
            })
        
        roi_df = pd.DataFrame(roi_data)
        
        # Display ROI table
        st.dataframe(
            roi_df.style.format({
                'Total Cost': '${:,.0f}',
                'Revenue Saved': '${:,.0f}',
                'Net Benefit': '${:,.0f}',
                'ROI (%)': '{:.1f}%',
                'Payback Period (months)': '{:.1f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # ROI Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # ROI comparison
            fig = go.Figure(data=[
                go.Bar(
                    x=roi_df['Scenario'],
                    y=roi_df['ROI (%)'],
                    marker=dict(
                        color=roi_df['ROI (%)'],
                        colorscale='Viridis',
                        showscale=True
                    ),
                    text=[f"{val:.0f}%" for val in roi_df['ROI (%)']],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title="Return on Investment by Scenario",
                xaxis_title="Scenario",
                yaxis_title="ROI (%)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Net benefit
            fig = go.Figure(data=[
                go.Waterfall(
                    x=roi_df['Scenario'],
                    y=roi_df['Net Benefit'],
                    text=[f"${val:,.0f}" for val in roi_df['Net Benefit']],
                    textposition='outside',
                    connector={"line": {"color": "rgb(63, 63, 63)"}},
                    decreasing={"marker": {"color": "#FF4460"}},
                    increasing={"marker": {"color": "#00FF88"}},
                    totals={"marker": {"color": "#00D9FF"}}
                )
            ])
            
            fig.update_layout(
                title="Net Benefit Analysis",
                xaxis_title="Scenario",
                yaxis_title="Net Benefit ($)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=400,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Best ROI scenario
        best_roi_scenario = roi_df.loc[roi_df['ROI (%)'].idxmax()]
        
        st.success(f"""
        ### 🎯 Best ROI Strategy: {best_roi_scenario['Scenario']}
        
        - **ROI:** {best_roi_scenario['ROI (%)']:.1f}%
        - **Investment:** ${best_roi_scenario['Total Cost']:,.0f}
        - **Expected Return:** ${best_roi_scenario['Revenue Saved']:,.0f}
        - **Net Benefit:** ${best_roi_scenario['Net Benefit']:,.0f}
        - **Payback Period:** {best_roi_scenario['Payback Period (months)']:.1f} months
        """)

# Export
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    if st.button("📥 Export Scenarios", use_container_width=True):
        if len(st.session_state.scenarios) > 0:
            export_data = []
            for name, scenario in st.session_state.scenarios.items():
                export_data.append({
                    'Scenario': name,
                    'Baseline_Risk': f"{scenario['baseline_prob']*100:.2f}%",
                    'New_Risk': f"{scenario['new_prob']*100:.2f}%",
                    'Risk_Reduction': f"{(scenario['baseline_prob']-scenario['new_prob'])*100:.2f}%",
                    'Revenue_Saved': scenario['revenue_saved'],
                    'Interventions': ', '.join(scenario['interventions'])
                })
            
            export_df = pd.DataFrame(export_data)
            csv = export_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"retention_scenarios_{current_industry}.csv",
                mime="text/csv"
            )

with col2:
    if st.button("➡️ View Recommendations", use_container_width=True, type="primary"):
        st.switch_page("pages/08_💡_Recommendations.py")
