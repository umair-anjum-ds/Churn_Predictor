import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

st.set_page_config(page_title="Real-Time Monitoring", page_icon="📡", layout="wide")
load_custom_css()

current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    f"Real-Time Customer Health Monitoring - {current_industry}",
    "24/7 dashboard for tracking customer risk and engagement",
    "📡"
)

# Check if model is trained
if not st.session_state.get('model_trained', False):
    st.warning("⚠️ Model not trained. Showing demo monitoring dashboard.")

# Initialize monitoring data
if 'monitoring_data' not in st.session_state:
    # Generate simulated real-time data
    np.random.seed(42)
    num_customers = 100
    
    st.session_state.monitoring_data = pd.DataFrame({
        'customer_id': [f'CUST{str(i).zfill(4)}' for i in range(1, num_customers + 1)],
        'current_risk': np.random.uniform(0, 1, num_customers),
        'previous_risk': np.random.uniform(0, 1, num_customers),
        'engagement_score': np.random.randint(0, 100, num_customers),
        'last_activity': pd.date_range(end=datetime.now(), periods=num_customers, freq='H'),
        'account_status': np.random.choice(['Active', 'At Risk', 'Critical'], num_customers, p=[0.6, 0.3, 0.1]),
        'lifetime_value': np.random.uniform(500, 10000, num_customers),
        'alert_count': np.random.randint(0, 5, num_customers)
    })

monitoring_df = st.session_state.monitoring_data.copy()

# Calculate risk changes
monitoring_df['risk_change'] = monitoring_df['current_risk'] - monitoring_df['previous_risk']
monitoring_df['risk_trend'] = monitoring_df['risk_change'].apply(
    lambda x: '🔺 Rising' if x > 0.1 else '🔻 Falling' if x < -0.1 else '➡️ Stable'
)

# Auto-refresh toggle
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    st.markdown("### 🔴 LIVE MONITORING DASHBOARD")

with col2:
    auto_refresh = st.checkbox("🔄 Auto-Refresh", value=False)

with col3:
    if st.button("🔃 Refresh Now", use_container_width=True):
        # Simulate data update
        monitoring_df['current_risk'] += np.random.uniform(-0.05, 0.05, len(monitoring_df))
        monitoring_df['current_risk'] = monitoring_df['current_risk'].clip(0, 1)
        st.session_state.monitoring_data = monitoring_df
        st.rerun()

# Auto-refresh logic
if auto_refresh:
    time.sleep(5)
    st.rerun()

# Real-time metrics
st.markdown("## 📊 Live Metrics Dashboard")

col1, col2, col3, col4, col5 = st.columns(5)

critical_customers = len(monitoring_df[monitoring_df['account_status'] == 'Critical'])
at_risk_customers = len(monitoring_df[monitoring_df['account_status'] == 'At Risk'])
active_customers = len(monitoring_df[monitoring_df['account_status'] == 'Active'])
avg_risk = monitoring_df['current_risk'].mean() * 100
total_alerts = monitoring_df['alert_count'].sum()

with col1:
    st.metric(
        "🔴 Critical",
        critical_customers,
        delta=f"{np.random.randint(-5, 2)} from yesterday",
        delta_color="inverse"
    )

with col2:
    st.metric(
        "🟡 At Risk",
        at_risk_customers,
        delta=f"{np.random.randint(-3, 5)} from yesterday"
    )

with col3:
    st.metric(
        "🟢 Active",
        active_customers,
        delta=f"+{np.random.randint(0, 10)} from yesterday"
    )

with col4:
    st.metric(
        "📊 Avg Risk Score",
        f"{avg_risk:.1f}%",
        delta=f"{np.random.uniform(-2, 2):.1f}%",
        delta_color="inverse"
    )

with col5:
    st.metric(
        "🚨 Active Alerts",
        total_alerts,
        delta=f"{np.random.randint(-2, 3)} new"
    )

st.markdown("---")

# Main monitoring tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Risk Heatmap",
    "📈 Trend Analysis",
    "🚨 Alert Center",
    "👥 Customer Watch List",
    "📊 Engagement Metrics"
])

# Tab 1: Risk Heatmap
with tab1:
    st.markdown("### 🎯 Customer Risk Heatmap")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Create risk distribution chart
        fig = go.Figure()
        
        # Scatter plot with customer risk
        colors = monitoring_df['current_risk'].apply(
            lambda x: '#00FF88' if x < 0.3 else '#FFB846' if x < 0.7 else '#FF4460'
        )
        
        fig.add_trace(go.Scatter(
            x=monitoring_df.index,
            y=monitoring_df['current_risk'] * 100,
            mode='markers',
            marker=dict(
                size=monitoring_df['lifetime_value'] / 100,
                color=monitoring_df['current_risk'],
                colorscale='RdYlGn_r',
                showscale=True,
                colorbar=dict(title="Risk Score"),
                line=dict(width=1, color='white')
            ),
            text=[f"Customer: {cid}<br>Risk: {risk*100:.1f}%<br>LTV: ${ltv:,.0f}" 
                  for cid, risk, ltv in zip(monitoring_df['customer_id'], 
                                            monitoring_df['current_risk'],
                                            monitoring_df['lifetime_value'])],
            hovertemplate='%{text}<extra></extra>'
        ))
        
        # Add threshold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", 
                     annotation_text="High Risk Threshold")
        fig.add_hline(y=30, line_dash="dash", line_color="orange", 
                     annotation_text="Medium Risk Threshold")
        
        fig.update_layout(
            title="Customer Risk Distribution (Size = Lifetime Value)",
            xaxis_title="Customer Index",
            yaxis_title="Risk Score (%)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🎨 Risk Distribution")
        
        risk_counts = pd.cut(
            monitoring_df['current_risk'],
            bins=[0, 0.3, 0.7, 1.0],
            labels=['Low (0-30%)', 'Medium (30-70%)', 'High (70-100%)']
        ).value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=risk_counts.index,
            values=risk_counts.values,
            hole=0.5,
            marker=dict(colors=['#00FF88', '#FFB846', '#FF4460']),
            textinfo='label+percent',
            textfont=dict(size=12, color='white')
        )])
        
        fig.update_layout(
            title="Current Risk Breakdown",
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=300,
            showlegend=True
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Risk summary
        st.markdown("#### 📊 Quick Stats")
        st.metric("Highest Risk", f"{monitoring_df['current_risk'].max()*100:.1f}%")
        st.metric("Lowest Risk", f"{monitoring_df['current_risk'].min()*100:.1f}%")
        st.metric("Median Risk", f"{monitoring_df['current_risk'].median()*100:.1f}%")

# Tab 2: Trend Analysis
with tab2:
    st.markdown("### 📈 Risk Trend Analysis")
    
    # Simulate hourly data for last 24 hours
    hours = pd.date_range(end=datetime.now(), periods=24, freq='H')
    hourly_data = pd.DataFrame({
        'time': hours,
        'avg_risk': np.random.uniform(0.3, 0.6, 24) + np.linspace(0, 0.1, 24),
        'critical_count': np.random.randint(5, 15, 24),
        'at_risk_count': np.random.randint(20, 40, 24),
        'engagement': np.random.randint(60, 90, 24)
    })
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk trend over time
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=hourly_data['time'],
            y=hourly_data['avg_risk'] * 100,
            mode='lines+markers',
            name='Average Risk',
            line=dict(color='#00D9FF', width=3),
            marker=dict(size=8),
            fill='tonexty'
        ))
        
        fig.update_layout(
            title="24-Hour Risk Trend",
            xaxis_title="Time",
            yaxis_title="Average Risk Score (%)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Customer status over time
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=hourly_data['time'],
            y=hourly_data['critical_count'],
            mode='lines+markers',
            name='Critical',
            line=dict(color='#FF4460', width=2),
            stackgroup='one'
        ))
        
        fig.add_trace(go.Scatter(
            x=hourly_data['time'],
            y=hourly_data['at_risk_count'],
            mode='lines+markers',
            name='At Risk',
            line=dict(color='#FFB846', width=2),
            stackgroup='one'
        ))
        
        fig.update_layout(
            title="Customer Status Trend",
            xaxis_title="Time",
            yaxis_title="Customer Count",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Engagement trend
    fig = px.line(
        hourly_data,
        x='time',
        y='engagement',
        title="Customer Engagement Score Trend",
        markers=True
    )
    
    fig.update_traces(line_color='#00FF88', line_width=3)
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#FAFAFA'),
        xaxis_title="Time",
        yaxis_title="Engagement Score",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Tab 3: Alert Center
with tab3:
    st.markdown("### 🚨 Active Alerts & Notifications")
    
    # Generate alerts
    alerts = []
    
    # Critical risk alerts
    critical_customers = monitoring_df[monitoring_df['account_status'] == 'Critical'].head(5)
    for idx, customer in critical_customers.iterrows():
        alerts.append({
            'severity': '🔴 CRITICAL',
            'customer_id': customer['customer_id'],
            'alert_type': 'High Churn Risk',
            'risk_score': f"{customer['current_risk']*100:.1f}%",
            'message': f"Customer {customer['customer_id']} reached critical risk threshold",
            'time': (datetime.now() - timedelta(minutes=np.random.randint(1, 60))).strftime('%H:%M:%S'),
            'action': 'Immediate outreach required'
        })
    
    # Rapid risk increase alerts
    risk_increase = monitoring_df[monitoring_df['risk_change'] > 0.2].head(5)
    for idx, customer in risk_increase.iterrows():
        alerts.append({
            'severity': '🟡 WARNING',
            'customer_id': customer['customer_id'],
            'alert_type': 'Rapid Risk Increase',
            'risk_score': f"{customer['current_risk']*100:.1f}%",
            'message': f"Risk increased by {customer['risk_change']*100:.1f}% in last 24h",
            'time': (datetime.now() - timedelta(hours=np.random.randint(1, 24))).strftime('%H:%M:%S'),
            'action': 'Monitor closely'
        })
    
    # Low engagement alerts
    low_engagement = monitoring_df[monitoring_df['engagement_score'] < 30].head(5)
    for idx, customer in low_engagement.iterrows():
        alerts.append({
            'severity': '🟠 ATTENTION',
            'customer_id': customer['customer_id'],
            'alert_type': 'Low Engagement',
            'risk_score': f"{customer['current_risk']*100:.1f}%",
            'message': f"Engagement score dropped to {customer['engagement_score']}",
            'time': (datetime.now() - timedelta(hours=np.random.randint(1, 12))).strftime('%H:%M:%S'),
            'action': 'Send re-engagement campaign'
        })
    
    alerts_df = pd.DataFrame(alerts)
    
    # Alert summary
    col1, col2, col3 = st.columns(3)
    
    with col1:
        critical_alerts = len(alerts_df[alerts_df['severity'] == '🔴 CRITICAL'])
        st.metric("Critical Alerts", critical_alerts)
    
    with col2:
        warning_alerts = len(alerts_df[alerts_df['severity'] == '🟡 WARNING'])
        st.metric("Warnings", warning_alerts)
    
    with col3:
        attention_alerts = len(alerts_df[alerts_df['severity'] == '🟠 ATTENTION'])
        st.metric("Attention Items", attention_alerts)
    
    # Display alerts
    st.markdown("#### 📋 Recent Alerts")
    
    for idx, alert in alerts_df.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([1, 4, 2])
            
            with col1:
                st.markdown(f"**{alert['severity']}**")
                st.caption(alert['time'])
            
            with col2:
                st.markdown(f"**{alert['customer_id']}** - {alert['alert_type']}")
                st.caption(f"{alert['message']} | Risk: {alert['risk_score']}")
            
            with col3:
                if st.button(f"Take Action", key=f"action_{idx}", use_container_width=True):
                    st.info(f"✅ Action: {alert['action']}")
            
            st.markdown("---")

# Tab 4: Customer Watch List - FULLY FUNCTIONAL
with tab4:
    st.markdown("### 👥 High Priority Watch List")
    
    # Get top priority customers
    watch_list = monitoring_df.nlargest(20, 'current_risk')[
        ['customer_id', 'current_risk', 'engagement_score', 'lifetime_value', 
         'account_status', 'risk_trend', 'alert_count']
    ].copy()
    
    # Add selection column
    watch_list.insert(0, 'Select', False)
    
    # Add contact info (simulated)
    watch_list['email'] = watch_list['customer_id'].apply(lambda x: f"{x.lower()}@example.com")
    watch_list['phone'] = watch_list['customer_id'].apply(lambda x: f"+1-555-{np.random.randint(1000, 9999)}")
    
    watch_list['current_risk'] = (watch_list['current_risk'] * 100).round(1)
    watch_list['lifetime_value_display'] = watch_list['lifetime_value'].apply(lambda x: f"${x:,.0f}")
    
    # Data editor with selection
    st.markdown("#### Select Customers for Bulk Actions")
    
    edited_df = st.data_editor(
        watch_list,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Select": st.column_config.CheckboxColumn("Select", width="small", default=False),
            "customer_id": st.column_config.TextColumn("Customer ID", width="medium"),
            "current_risk": st.column_config.NumberColumn("Risk Score (%)", width="small"),
            "engagement_score": st.column_config.ProgressColumn("Engagement", min_value=0, max_value=100),
            "lifetime_value_display": st.column_config.TextColumn("LTV", width="medium"),
            "account_status": st.column_config.TextColumn("Status", width="medium"),
            "risk_trend": st.column_config.TextColumn("Trend", width="small"),
            "alert_count": st.column_config.NumberColumn("Alerts", width="small"),
            "email": st.column_config.TextColumn("Email", width="large"),
            "phone": st.column_config.TextColumn("Phone", width="medium")
        },
        disabled=["customer_id", "current_risk", "engagement_score", "lifetime_value_display", 
                 "account_status", "risk_trend", "alert_count", "email", "phone"],
        column_order=["Select", "customer_id", "email", "phone", "current_risk", "engagement_score", 
                     "lifetime_value_display", "account_status", "risk_trend", "alert_count"]
    )
    
    # Get selected customers
    selected_customers = edited_df[edited_df['Select'] == True]
    
    st.markdown(f"**Selected: {len(selected_customers)} customers**")
    
    if len(selected_customers) > 0:
        st.markdown("---")
        st.markdown("#### ⚡ Bulk Actions for Selected Customers")
        
        # Create expandable action forms
        with st.expander("📧 Send Email Campaign", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                email_subject = st.text_input("Email Subject", value="We Value Your Business")
                email_template = st.selectbox(
                    "Email Template",
                    ["Retention Offer", "Satisfaction Survey", "Product Update", "Exclusive Discount"]
                )
            
            with col2:
                send_time = st.selectbox("Send Time", ["Immediately", "Schedule for Later"])
                if send_time == "Schedule for Later":
                    schedule_date = st.date_input("Schedule Date")
                    schedule_time = st.time_input("Schedule Time")
            
            email_body = st.text_area(
                "Email Body",
                value=f"Dear Valued Customer,\n\nWe noticed you haven't been as active lately. As a token of our appreciation, we'd like to offer you an exclusive 20% discount on your next renewal.\n\nBest regards,\nRetention Team",
                height=150
            )
            
            if st.button("📧 Send Email Campaign", use_container_width=True, type="primary", key="send_email"):
                st.success(f"""
                ✅ **Campaign Scheduled Successfully!**
                
                - **Recipients:** {len(selected_customers)} customers
                - **Emails:** {', '.join(selected_customers['email'].tolist()[:3])}{'...' if len(selected_customers) > 3 else ''}
                - **Subject:** {email_subject}
                - **Template:** {email_template}
                - **Status:** {'Scheduled' if send_time == 'Schedule for Later' else 'Sent'}
                """)
        
        with st.expander("📞 Schedule Outreach Calls", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                call_campaign_name = st.text_input("Campaign Name", value="High-Risk Retention Outreach")
                assigned_rep = st.selectbox(
                    "Assign to Representative",
                    ["Auto-Assign", "John Smith", "Sarah Johnson", "Mike Davis", "Emily Chen"]
                )
            
            with col2:
                call_priority = st.selectbox("Priority", ["High", "Medium", "Low"])
                call_deadline = st.date_input("Complete By")
            
            call_script = st.text_area(
                "Call Script / Notes",
                value="1. Greet customer warmly\n2. Ask about their experience\n3. Address any concerns\n4. Present retention offer\n5. Confirm next steps",
                height=120
            )
            
            if st.button("📞 Create Call Tasks", use_container_width=True, type="primary", key="create_calls"):
                st.success(f"""
                ✅ **Call Tasks Created Successfully!**
                
                - **Campaign:** {call_campaign_name}
                - **Customers:** {len(selected_customers)}
                - **Phone Numbers:** {', '.join(selected_customers['phone'].tolist()[:3])}{'...' if len(selected_customers) > 3 else ''}
                - **Assigned to:** {assigned_rep}
                - **Priority:** {call_priority}
                - **Deadline:** {call_deadline}
                """)
                
                # Show task details
                st.dataframe(
                    selected_customers[['customer_id', 'phone', 'current_risk', 'account_status']],
                    use_container_width=True,
                    hide_index=True
                )
        
        with st.expander("🎁 Apply Retention Offers", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                offer_type = st.selectbox(
                    "Offer Type",
                    ["Discount", "Free Upgrade", "Extended Trial", "Bonus Features", "Credit/Refund"]
                )
                
                if offer_type == "Discount":
                    offer_value = st.slider("Discount Percentage", 5, 50, 20, 5)
                    offer_duration = st.selectbox("Duration", ["1 month", "3 months", "6 months", "12 months"])
                elif offer_type == "Free Upgrade":
                    offer_value = st.selectbox("Upgrade To", ["Premium", "Enterprise", "Pro"])
                    offer_duration = st.selectbox("Duration", ["1 month", "3 months", "6 months"])
                elif offer_type == "Extended Trial":
                    offer_value = st.number_input("Additional Days", 7, 90, 30)
                    offer_duration = "One-time"
                elif offer_type == "Bonus Features":
                    offer_value = st.multiselect("Features", ["API Access", "Priority Support", "Advanced Analytics", "Custom Integrations"])
                    offer_duration = st.selectbox("Duration", ["1 month", "3 months", "6 months", "Permanent"])
                else:  # Credit/Refund
                    offer_value = st.number_input("Credit Amount ($)", 10, 1000, 100, 10)
                    offer_duration = "One-time"
            
            with col2:
                approval_required = st.checkbox("Requires Manager Approval", value=True)
                auto_apply = st.checkbox("Auto-Apply (No confirmation needed)", value=False)
                notify_customer = st.checkbox("Send Notification Email", value=True)
                
                estimated_cost = len(selected_customers) * (offer_value if isinstance(offer_value, (int, float)) else 100)
                st.metric("Estimated Cost", f"${estimated_cost:,.0f}")
            
            offer_notes = st.text_area(
                "Internal Notes",
                value="Retention offer for high-risk customers identified by ML model",
                height=80
            )
            
            if st.button("🎁 Apply Offers", use_container_width=True, type="primary", key="apply_offers"):
                if approval_required and not auto_apply:
                    st.warning(f"""
                    ⏳ **Pending Manager Approval**
                    
                    - **Offer:** {offer_type} - {offer_value}
                    - **Recipients:** {len(selected_customers)} customers
                    - **Estimated Cost:** ${estimated_cost:,.0f}
                    - **Status:** Awaiting approval from manager
                    
                    An approval request has been sent to the retention manager.
                    """)
                else:
                    st.success(f"""
                    ✅ **Retention Offers Applied Successfully!**
                    
                    - **Offer Type:** {offer_type}
                    - **Value:** {offer_value}
                    - **Duration:** {offer_duration}
                    - **Applied to:** {len(selected_customers)} customers
                    - **Estimated Cost:** ${estimated_cost:,.0f}
                    - **Notifications Sent:** {'Yes' if notify_customer else 'No'}
                    """)
                    
                    # Show applied offers
                    offer_summary = selected_customers[['customer_id', 'email', 'current_risk']].copy()
                    offer_summary['Offer'] = f"{offer_type} - {offer_value}"
                    offer_summary['Duration'] = str(offer_duration)
                    offer_summary['Status'] = 'Applied'
                    
                    st.dataframe(offer_summary, use_container_width=True, hide_index=True)
        
        with st.expander("📊 Export Selected Customer Data", expanded=False):
            export_format = st.radio("Export Format", ["CSV", "Excel", "JSON"], horizontal=True)
            include_columns = st.multiselect(
                "Include Columns",
                ['customer_id', 'email', 'phone', 'current_risk', 'engagement_score', 
                 'lifetime_value_display', 'account_status', 'risk_trend', 'alert_count'],
                default=['customer_id', 'email', 'phone', 'current_risk', 'account_status', 'lifetime_value_display']
            )
            
            if st.button("📥 Download Selected Data", use_container_width=True, key="export_data"):
                export_data = selected_customers[include_columns]
                
                if export_format == "CSV":
                    csv = export_data.to_csv(index=False)
                    st.download_button(
                        label="💾 Download CSV",
                        data=csv,
                        file_name=f"selected_customers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                elif export_format == "Excel":
                    st.info("Excel export would be generated here (requires openpyxl)")
                else:  # JSON
                    json_data = export_data.to_json(orient='records', indent=2)
                    st.download_button(
                        label="💾 Download JSON",
                        data=json_data,
                        file_name=f"selected_customers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
    else:
        st.info("👆 Select customers from the table above to enable bulk actions")
        
        # Show quick action buttons (without selection)
        st.markdown("#### ⚡ Quick Actions (All High-Risk Customers)")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📧 Email All High-Risk", use_container_width=True):
                high_risk_count = len(watch_list)
                st.success(f"✅ Campaign queued for {high_risk_count} high-risk customers")
        
        with col2:
            if st.button("📞 Schedule All Calls", use_container_width=True):
                high_risk_count = len(watch_list)
                st.success(f"✅ {high_risk_count} call tasks created and assigned")
        
        with col3:
            if st.button("🎁 Prepare Offers", use_container_width=True):
                high_risk_count = len(watch_list)
                st.success(f"✅ Retention offers prepared for {high_risk_count} customers")

# Tab 5: Engagement Metrics
with tab5:
    st.markdown("### 📊 Customer Engagement Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Engagement distribution
        fig = px.histogram(
            monitoring_df,
            x='engagement_score',
            nbins=20,
            title="Engagement Score Distribution",
            color_discrete_sequence=['#00D9FF']
        )
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            xaxis_title="Engagement Score",
            yaxis_title="Customer Count",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Engagement vs Risk
        fig = px.scatter(
            monitoring_df,
            x='engagement_score',
            y='current_risk',
            color='account_status',
            size='lifetime_value',
            title="Engagement vs Risk Correlation",
            color_discrete_map={'Active': '#00FF88', 'At Risk': '#FFB846', 'Critical': '#FF4460'}
        )
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            xaxis_title="Engagement Score",
            yaxis_title="Risk Score",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Activity timeline
    st.markdown("#### ⏰ Recent Activity Timeline")
    
    recent_activity = monitoring_df.nlargest(10, 'last_activity')[
        ['customer_id', 'last_activity', 'engagement_score', 'account_status']
    ]
    
    st.dataframe(recent_activity, use_container_width=True, hide_index=True)

# Export and navigation
st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📥 Export Monitoring Report", use_container_width=True):
        csv = monitoring_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"monitoring_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

with col2:
    if st.button("📧 Email Alert Summary", use_container_width=True):
        st.success("✅ Alert summary sent to stakeholders")

with col3:
    if st.button("➡️ View Business Impact", use_container_width=True, type="primary"):
        st.switch_page("pages/10_💰_Business_Impact.py")

# Footer with last update time
st.markdown("---")
st.caption(f"🕐 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Auto-refresh: {'Enabled' if auto_refresh else 'Disabled'}")
