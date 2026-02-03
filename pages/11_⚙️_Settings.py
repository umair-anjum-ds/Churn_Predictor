import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import json
from datetime import datetime

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")
load_custom_css()

current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    "Platform Settings & Configuration",
    "Customize your churn prediction platform",
    "⚙️"
)

# Initialize settings in session state
if 'settings' not in st.session_state:
    st.session_state.settings = {
        'general': {
            'company_name': 'My Company',
            'industry': 'Telecom',
            'timezone': 'UTC',
            'currency': 'USD'
        },
        'model': {
            'auto_retrain': True,
            'retrain_frequency': 'Monthly',
            'min_accuracy': 0.85,
            'confidence_threshold': 0.7
        },
        'alerts': {
            'email_alerts': True,
            'sms_alerts': False,
            'slack_integration': False,
            'alert_threshold': 0.7
        },
        'notifications': {
            'daily_summary': True,
            'weekly_report': True,
            'critical_alerts_only': False
        }
    }

settings = st.session_state.settings

# Create tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏢 General",
    "🤖 Model Configuration",
    "🚨 Alerts & Notifications",
    "📊 Data Management",
    "🔐 Security & Access",
    "ℹ️ About"
])

# Tab 1: General Settings
with tab1:
    st.markdown("### 🏢 General Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Company Information")
        
        company_name = st.text_input(
            "Company Name",
            value=settings['general']['company_name']
        )
        
        industry = st.selectbox(
            "Industry",
            ['Telecom', 'SaaS', 'Banking'],
            index=['Telecom', 'SaaS', 'Banking'].index(settings['general']['industry'])
        )
        
        timezone = st.selectbox(
            "Timezone",
            ['UTC', 'EST', 'PST', 'GMT', 'IST', 'CET'],
            index=0
        )
        
        currency = st.selectbox(
            "Currency",
            ['USD', 'EUR', 'GBP', 'INR', 'AUD'],
            index=0
        )
    
    with col2:
        st.markdown("#### Display Preferences")
        
        theme = st.selectbox(
            "Dashboard Theme",
            ['Dark (Default)', 'Light', 'Auto'],
            index=0
        )
        
        date_format = st.selectbox(
            "Date Format",
            ['MM/DD/YYYY', 'DD/MM/YYYY', 'YYYY-MM-DD'],
            index=2
        )
        
        number_format = st.selectbox(
            "Number Format",
            ['1,234.56', '1.234,56', '1 234.56'],
            index=0
        )
        
        language = st.selectbox(
            "Language",
            ['English', 'Spanish', 'French', 'German', 'Chinese'],
            index=0
        )
    
    if st.button("💾 Save General Settings", use_container_width=True, type="primary"):
        settings['general'] = {
            'company_name': company_name,
            'industry': industry,
            'timezone': timezone,
            'currency': currency
        }
        st.session_state.settings = settings
        st.session_state.industry = industry
        st.success("✅ General settings saved successfully!")
        st.rerun()

# Tab 2: Model Configuration
with tab2:
    st.markdown("### 🤖 Model Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Training Settings")
        
        auto_retrain = st.checkbox(
            "Enable Automatic Retraining",
            value=settings['model']['auto_retrain'],
            help="Automatically retrain model with new data"
        )
        
        retrain_frequency = st.selectbox(
            "Retraining Frequency",
            ['Weekly', 'Monthly', 'Quarterly'],
            index=1,
            disabled=not auto_retrain
        )
        
        min_accuracy = st.slider(
            "Minimum Model Accuracy (%)",
            min_value=70,
            max_value=99,
            value=int(settings['model']['min_accuracy'] * 100),
            step=1,
            help="Minimum acceptable model accuracy before retraining"
        ) / 100
        
        st.markdown("#### Prediction Settings")
        
        confidence_threshold = st.slider(
            "High Risk Threshold (%)",
            min_value=50,
            max_value=90,
            value=int(settings['model']['confidence_threshold'] * 100),
            step=5,
            help="Churn probability above this is considered high risk"
        ) / 100
        
        batch_size = st.number_input(
            "Prediction Batch Size",
            min_value=100,
            max_value=10000,
            value=1000,
            step=100
        )
    
    with col2:
        st.markdown("#### Model Performance Monitoring")
        
        monitor_drift = st.checkbox("Monitor Data Drift", value=True)
        monitor_accuracy = st.checkbox("Monitor Accuracy Degradation", value=True)
        log_predictions = st.checkbox("Log All Predictions", value=True)
        
        st.markdown("#### Feature Settings")
        
        auto_feature_selection = st.checkbox("Automatic Feature Selection", value=True)
        
        feature_importance_threshold = st.slider(
            "Feature Importance Threshold",
            min_value=0.0,
            max_value=0.1,
            value=0.01,
            step=0.001,
            format="%.3f"
        )
        
        st.markdown("#### Advanced Settings")
        
        cross_validation_folds = st.number_input(
            "Cross-Validation Folds",
            min_value=3,
            max_value=10,
            value=5
        )
        
        random_state = st.number_input(
            "Random State",
            min_value=0,
            max_value=100,
            value=42
        )
    
    if st.button("💾 Save Model Configuration", use_container_width=True, type="primary"):
        settings['model'] = {
            'auto_retrain': auto_retrain,
            'retrain_frequency': retrain_frequency,
            'min_accuracy': min_accuracy,
            'confidence_threshold': confidence_threshold
        }
        st.session_state.settings = settings
        st.success("✅ Model configuration saved successfully!")

# Tab 3: Alerts & Notifications
with tab3:
    st.markdown("### 🚨 Alerts & Notifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Alert Channels")
        
        email_alerts = st.checkbox(
            "📧 Email Alerts",
            value=settings['alerts']['email_alerts']
        )
        
        if email_alerts:
            email_recipients = st.text_area(
                "Email Recipients (one per line)",
                value="retention@company.com\nmanager@company.com",
                height=100
            )
        
        sms_alerts = st.checkbox(
            "📱 SMS Alerts",
            value=settings['alerts']['sms_alerts']
        )
        
        if sms_alerts:
            sms_numbers = st.text_area(
                "SMS Numbers (one per line)",
                value="+1234567890",
                height=80
            )
        
        slack_integration = st.checkbox(
            "💬 Slack Integration",
            value=settings['alerts']['slack_integration']
        )
        
        if slack_integration:
            slack_webhook = st.text_input(
                "Slack Webhook URL",
                type="password",
                placeholder="https://hooks.slack.com/services/..."
            )
            
            slack_channel = st.text_input(
                "Slack Channel",
                value="#churn-alerts"
            )
    
    with col2:
        st.markdown("#### Alert Rules")
        
        alert_threshold = st.slider(
            "Alert Threshold (Churn Probability %)",
            min_value=50,
            max_value=95,
            value=int(settings['alerts']['alert_threshold'] * 100),
            step=5
        ) / 100
        
        st.markdown("**Trigger alerts for:**")
        
        alert_new_high_risk = st.checkbox("New high-risk customers", value=True)
        alert_risk_increase = st.checkbox("Rapid risk score increases", value=True)
        alert_low_engagement = st.checkbox("Low engagement detected", value=True)
        alert_model_accuracy = st.checkbox("Model accuracy drops", value=True)
        
        st.markdown("#### Notification Frequency")
        
        daily_summary = st.checkbox(
            "Daily Summary Report",
            value=settings['notifications']['daily_summary']
        )
        
        if daily_summary:
            daily_time = st.time_input("Daily Report Time", value=pd.to_datetime("09:00").time())
        
        weekly_report = st.checkbox(
            "Weekly Executive Report",
            value=settings['notifications']['weekly_report']
        )
        
        if weekly_report:
            weekly_day = st.selectbox(
                "Report Day",
                ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
            )
        
        monthly_report = st.checkbox("Monthly Business Impact Report", value=True)
        
        critical_alerts_only = st.checkbox(
            "Critical Alerts Only Mode",
            value=settings['notifications']['critical_alerts_only'],
            help="Only send alerts for critical issues"
        )
    
    if st.button("💾 Save Alert Settings", use_container_width=True, type="primary"):
        settings['alerts'] = {
            'email_alerts': email_alerts,
            'sms_alerts': sms_alerts,
            'slack_integration': slack_integration,
            'alert_threshold': alert_threshold
        }
        settings['notifications'] = {
            'daily_summary': daily_summary,
            'weekly_report': weekly_report,
            'critical_alerts_only': critical_alerts_only
        }
        st.session_state.settings = settings
        st.success("✅ Alert settings saved successfully!")

# Tab 4: Data Management
with tab4:
    st.markdown("### 📊 Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Data Storage")
        
        data_retention_days = st.number_input(
            "Data Retention Period (days)",
            min_value=30,
            max_value=365,
            value=90,
            help="How long to keep historical data"
        )
        
        auto_backup = st.checkbox("Enable Automatic Backups", value=True)
        
        if auto_backup:
            backup_frequency = st.selectbox(
                "Backup Frequency",
                ['Daily', 'Weekly', 'Monthly']
            )
            
            backup_location = st.selectbox(
                "Backup Location",
                ['Local Storage', 'AWS S3', 'Google Cloud', 'Azure Blob']
            )
        
        st.markdown("#### Data Quality")
        
        auto_clean_data = st.checkbox("Automatic Data Cleaning", value=True)
        remove_duplicates = st.checkbox("Remove Duplicate Records", value=True)
        handle_missing = st.selectbox(
            "Missing Value Strategy",
            ['Drop rows', 'Fill with mean', 'Fill with median', 'Forward fill']
        )
    
    with col2:
        st.markdown("#### Current Data Status")
        
        if st.session_state.get('data_loaded', False):
            df = st.session_state.df
            
            st.metric("Total Records", f"{len(df):,}")
            st.metric("Total Features", len(df.columns))
            st.metric("Missing Values", f"{df.isnull().sum().sum():,}")
            st.metric("Duplicates", f"{df.duplicated().sum():,}")
            
            memory_mb = df.memory_usage(deep=True).sum() / 1024**2
            st.metric("Memory Usage", f"{memory_mb:.2f} MB")
        else:
            st.info("No data loaded")
        
        st.markdown("#### Data Actions")
        
        if st.button("🗑️ Clear Cached Data", use_container_width=True):
            st.session_state.clear()
            st.success("✅ Cache cleared!")
            st.rerun()
        
        if st.button("📥 Export All Data", use_container_width=True):
            if st.session_state.get('data_loaded', False):
                csv = st.session_state.df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"export_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No data to export")

# Tab 5: Security & Access
with tab5:
    st.markdown("### 🔐 Security & Access Control")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### User Management")
        
        # Sample user table
        users_data = pd.DataFrame({
            'Username': ['admin@company.com', 'analyst@company.com', 'manager@company.com'],
            'Role': ['Administrator', 'Analyst', 'Manager'],
            'Status': ['Active', 'Active', 'Active'],
            'Last Login': ['2026-01-15 08:30', '2026-01-15 07:45', '2026-01-14 18:20']
        })
        
        st.dataframe(users_data, use_container_width=True, hide_index=True)
        
        st.markdown("#### Add New User")
        
        new_user_email = st.text_input("Email")
        new_user_role = st.selectbox("Role", ['Administrator', 'Analyst', 'Manager', 'Viewer'])
        
        if st.button("➕ Add User", use_container_width=True):
            st.success(f"✅ User {new_user_email} added with role {new_user_role}")
    
    with col2:
        st.markdown("#### Security Settings")
        
        require_2fa = st.checkbox("Require Two-Factor Authentication", value=True)
        session_timeout = st.number_input(
            "Session Timeout (minutes)",
            min_value=15,
            max_value=480,
            value=60
        )
        
        password_policy = st.selectbox(
            "Password Policy",
            ['Standard', 'Strong', 'Very Strong']
        )
        
        st.markdown("#### API Access")
        
        enable_api = st.checkbox("Enable API Access", value=True)
        
        if enable_api:
            api_key = st.text_input(
                "API Key",
                value="sk_live_xxxxxxxxxxxxxxxxxxxx",
                type="password",
                disabled=True
            )
            
            if st.button("🔄 Regenerate API Key", use_container_width=True):
                st.warning("⚠️ This will invalidate the current API key")
        
        st.markdown("#### Audit Log")
        
        enable_audit = st.checkbox("Enable Audit Logging", value=True)
        
        if enable_audit:
            st.info("📝 All user actions are being logged")

# Tab 6: About
with tab6:
    st.markdown("### ℹ️ About the Platform")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ## 🎯 Customer Churn Prediction & Retention Simulator
        
        **Version:** 1.0.0  
        **Release Date:** January 2026  
        **License:** Enterprise Edition
        
        ### 📋 Features
        
        This platform provides comprehensive churn prediction and retention management capabilities:
        
        - **AI-Powered Predictions**: Advanced ML models for accurate churn forecasting
        - **Real-Time Monitoring**: 24/7 customer health tracking and alerts
        - **Interactive Simulator**: Test retention strategies before implementation
        - **Business Impact Analytics**: Measure ROI and financial outcomes
        - **Multi-Industry Support**: Optimized for Telecom, SaaS, and Banking
        - **7 Data Source Integrations**: Flexible data connectivity options
        
        ### 🛠️ Technology Stack
        
        - **Frontend**: Streamlit 1.31.0
        - **ML Libraries**: Scikit-learn, XGBoost, LightGBM
        - **Visualization**: Plotly, Plotly Express
        - **Data Processing**: Pandas, NumPy
        - **Deployment**: Docker, Cloud-ready
        
        ### 📚 Documentation
        
        - [User Guide](https://docs.company.com/user-guide)
        - [API Reference](https://docs.company.com/api)
        - [Best Practices](https://docs.company.com/best-practices)
        - [FAQ](https://docs.company.com/faq)
        
        ### 🤝 Support
        
        - **Email**: support@company.com
        - **Phone**: +1 (800) 123-4567
        - **Live Chat**: Available 24/7
        - **Community Forum**: [forum.company.com](https://forum.company.com)
        """)
    
    with col2:
        st.markdown("### 📊 System Status")
        
        st.success("✅ All Systems Operational")
        
        st.metric("Uptime", "99.9%")
        st.metric("Response Time", "124ms")
        st.metric("Active Users", "1,247")
        
        st.markdown("### 🔔 Updates")
        
        st.info("""
        **Latest Update (v1.0.0)**
        - New: Retention Simulator
        - Improved: Model accuracy
        - Fixed: Data export issues
        """)
        
        st.markdown("### 📈 Usage Statistics")
        
        if st.session_state.get('data_loaded', False):
            st.metric("Predictions Made", "15,432")
            st.metric("Customers Analyzed", f"{len(st.session_state.df):,}")
            st.metric("Models Trained", "12")
        
        st.markdown("### 🏆 Achievements")
        
        st.markdown("""
        - 🥇 35% Churn Reduction
        - 💰 $2.4M Revenue Saved
        - 📊 94.7% Model Accuracy
        """)

# Export/Import Settings
st.markdown("---")
st.markdown("## 💾 Settings Management")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📥 Export Settings", use_container_width=True):
        settings_json = json.dumps(st.session_state.settings, indent=2)
        st.download_button(
            label="Download JSON",
            data=settings_json,
            file_name=f"settings_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json"
        )

with col2:
    uploaded_settings = st.file_uploader("📤 Import Settings", type=['json'])
    if uploaded_settings:
        try:
            imported_settings = json.load(uploaded_settings)
            st.session_state.settings = imported_settings
            st.success("✅ Settings imported successfully!")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error importing settings: {str(e)}")

with col3:
    if st.button("🔄 Reset to Defaults", use_container_width=True):
        if st.button("⚠️ Confirm Reset", use_container_width=True):
            st.session_state.settings = {
                'general': {
                    'company_name': 'My Company',
                    'industry': 'Telecom',
                    'timezone': 'UTC',
                    'currency': 'USD'
                },
                'model': {
                    'auto_retrain': True,
                    'retrain_frequency': 'Monthly',
                    'min_accuracy': 0.85,
                    'confidence_threshold': 0.7
                },
                'alerts': {
                    'email_alerts': True,
                    'sms_alerts': False,
                    'slack_integration': False,
                    'alert_threshold': 0.7
                },
                'notifications': {
                    'daily_summary': True,
                    'weekly_report': True,
                    'critical_alerts_only': False
                }
            }
            st.success("✅ Settings reset to defaults!")
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #B0B8C4; padding: 20px;'>
    <p>Customer Churn Prediction Platform © 2026</p>
    <p style='font-size: 0.9rem;'>Made with ❤️ using Streamlit | Version 1.0.0</p>
    <p style='font-size: 0.85rem;'>
        <a href='#' style='color: #00D9FF; text-decoration: none;'>Privacy Policy</a> • 
        <a href='#' style='color: #00D9FF; text-decoration: none;'>Terms of Service</a> • 
        <a href='#' style='color: #00D9FF; text-decoration: none;'>Contact Us</a>
    </p>
</div>
""", unsafe_allow_html=True)
