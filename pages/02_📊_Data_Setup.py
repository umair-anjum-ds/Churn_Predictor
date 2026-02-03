import streamlit as st
from utils.theme import load_custom_css, page_header
from utils.data_loader import DataSourceManager, generate_sample_data
import pandas as pd

st.set_page_config(page_title="Data Setup", page_icon="📊", layout="wide")
load_custom_css()

# Initialize session state FIRST (before any access)
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'df' not in st.session_state:
    st.session_state.df = None
if 'industry' not in st.session_state:
    st.session_state.industry = 'Telecom'

# Get current industry
current_industry = st.session_state.industry

page_header(
    f"Data Setup & Integration - {current_industry}", 
    f"Connect to 7 different data sources for {current_industry} analysis", 
    "📊"
)

# Industry indicator
st.markdown(f"""
<div style='background: linear-gradient(135deg, #00D9FF20 0%, #00D9FF10 100%); 
            border-left: 4px solid #00D9FF; 
            padding: 15px; 
            border-radius: 12px; 
            margin-bottom: 20px;'>
    <strong>Current Industry:</strong> {current_industry} | 
    <span style='color: #B0B8C4;'>Data will be optimized for {current_industry} churn prediction</span>
</div>
""", unsafe_allow_html=True)

# Initialize data manager
data_manager = DataSourceManager()

# Data source selector with beautiful cards
st.markdown("## Choose Your Data Source")

# Create tabs for data sources
tabs = st.tabs([
    "📁 CSV Upload",
    "📊 Excel Upload", 
    "🐘 PostgreSQL",
    "🐬 MySQL",
    "🍃 MongoDB",
    "🌐 REST API",
    "☁️ AWS S3"
])

# Tab 1: CSV Upload
with tabs[0]:
    st.markdown("### Upload CSV File")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload customer data in CSV format"
        )
        
        if uploaded_file:
            with st.spinner("Loading CSV data..."):
                df, message = data_manager.load_csv_file(uploaded_file)
                if df is not None:
                    st.success(message)
                    st.session_state.df = df
                    st.session_state.data_loaded = True
                    st.dataframe(df.head(10), use_container_width=True)
                else:
                    st.error(message)
    
    with col2:
        st.info("""
        **CSV Requirements:**
        - UTF-8 encoding
        - Header row required
        - No special characters
        - Max size: 200MB
        """)
        
        if st.button(f"📥 Use Sample {current_industry} Data", use_container_width=True):
            with st.spinner(f"Generating sample {current_industry} data..."):
                df = generate_sample_data(current_industry)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.success(f"✅ Generated {len(df)} sample {current_industry} records")
                st.rerun()

# Tab 2: Excel Upload
with tabs[1]:
    st.markdown("### Upload Excel File")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        excel_file = st.file_uploader(
            "Choose an Excel file",
            type=['xlsx', 'xls'],
            help="Upload customer data in Excel format"
        )
        
        if excel_file:
            with st.spinner("Loading Excel data..."):
                df, message = data_manager.load_excel_file(excel_file)
                if df is not None:
                    st.success(message)
                    st.session_state.df = df
                    st.session_state.data_loaded = True
                    st.dataframe(df.head(10), use_container_width=True)
                else:
                    st.error(message)
    
    with col2:
        st.info("""
        **Excel Requirements:**
        - .xlsx or .xls format
        - First sheet will be read
        - Header row required
        - Max size: 200MB
        """)

# Tab 3: PostgreSQL
with tabs[2]:
    st.markdown("### Connect to PostgreSQL Database")
    
    col1, col2 = st.columns(2)
    
    with col1:
        pg_host = st.text_input("Host", value="localhost", key="pg_host")
        pg_port = st.number_input("Port", value=5432, key="pg_port")
        pg_database = st.text_input("Database", key="pg_database")
    
    with col2:
        pg_user = st.text_input("Username", key="pg_user")
        pg_password = st.text_input("Password", type="password", key="pg_password")
    
    pg_query = st.text_area(
        "SQL Query",
        value=f"SELECT * FROM {current_industry.lower()}_customers LIMIT 1000;",
        height=100,
        key="pg_query"
    )
    
    if st.button("🔌 Connect to PostgreSQL", use_container_width=True):
        with st.spinner("Connecting to PostgreSQL..."):
            df, message = data_manager.load_postgresql(
                pg_host, pg_port, pg_database, pg_user, pg_password, pg_query
            )
            if df is not None:
                st.success(message)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.dataframe(df.head(10), use_container_width=True)
            else:
                st.error(message)

# Tab 4: MySQL
with tabs[3]:
    st.markdown("### Connect to MySQL Database")
    
    col1, col2 = st.columns(2)
    
    with col1:
        mysql_host = st.text_input("Host", value="localhost", key="mysql_host")
        mysql_port = st.number_input("Port", value=3306, key="mysql_port")
        mysql_database = st.text_input("Database", key="mysql_database")
    
    with col2:
        mysql_user = st.text_input("Username", key="mysql_user")
        mysql_password = st.text_input("Password", type="password", key="mysql_password")
    
    mysql_query = st.text_area(
        "SQL Query",
        value=f"SELECT * FROM {current_industry.lower()}_customers LIMIT 1000;",
        height=100,
        key="mysql_query"
    )
    
    if st.button("🔌 Connect to MySQL", use_container_width=True):
        with st.spinner("Connecting to MySQL..."):
            df, message = data_manager.load_mysql(
                mysql_host, mysql_port, mysql_database, mysql_user, mysql_password, mysql_query
            )
            if df is not None:
                st.success(message)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.dataframe(df.head(10), use_container_width=True)
            else:
                st.error(message)

# Tab 5: MongoDB
with tabs[4]:
    st.markdown("### Connect to MongoDB")
    
    mongo_connection = st.text_input(
        "Connection String",
        value="mongodb://localhost:27017/",
        help="MongoDB connection URI",
        key="mongo_conn"
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        mongo_database = st.text_input("Database", value=f"{current_industry.lower()}_db", key="mongo_db")
    
    with col2:
        mongo_collection = st.text_input("Collection", value="customers", key="mongo_coll")
    
    with col3:
        mongo_filter = st.text_input(
            "Filter (JSON)",
            value='{}',
            help='e.g., {"status": "active"}',
            key="mongo_filter"
        )
    
    if st.button("🔌 Connect to MongoDB", use_container_width=True):
        with st.spinner("Connecting to MongoDB..."):
            df, message = data_manager.load_mongodb(
                mongo_connection, mongo_database, mongo_collection, mongo_filter
            )
            if df is not None:
                st.success(message)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.dataframe(df.head(10), use_container_width=True)
            else:
                st.error(message)

# Tab 6: REST API
with tabs[5]:
    st.markdown("### Connect to REST API")
    
    api_url = st.text_input(
        "API Endpoint URL",
        placeholder=f"https://api.example.com/{current_industry.lower()}/customers",
        key="api_url"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        api_headers = st.text_area(
            "Headers (JSON)",
            value='{"Content-Type": "application/json"}',
            height=100,
            key="api_headers"
        )
    
    with col2:
        api_params = st.text_area(
            "Query Parameters (JSON)",
            value='{"limit": 1000}',
            height=100,
            key="api_params"
        )
    
    api_token = st.text_input(
        "Authorization Token (Optional)",
        type="password",
        key="api_token"
    )
    
    if st.button("🔌 Fetch from API", use_container_width=True):
        with st.spinner("Fetching data from API..."):
            df, message = data_manager.load_api(
                api_url, api_headers, api_params, api_token
            )
            if df is not None:
                st.success(message)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.dataframe(df.head(10), use_container_width=True)
            else:
                st.error(message)

# Tab 7: AWS S3
with tabs[6]:
    st.markdown("### Connect to AWS S3")
    
    col1, col2 = st.columns(2)
    
    with col1:
        s3_bucket = st.text_input("Bucket Name", value=f"{current_industry.lower()}-data", key="s3_bucket")
        s3_file_key = st.text_input(
            "File Key (Path)",
            placeholder=f"data/{current_industry.lower()}_customers.csv",
            key="s3_key"
        )
        s3_region = st.text_input("Region", value="us-east-1", key="s3_region")
    
    with col2:
        s3_access_key = st.text_input("AWS Access Key", type="password", key="s3_access")
        s3_secret_key = st.text_input("AWS Secret Key", type="password", key="s3_secret")
    
    if st.button("🔌 Load from S3", use_container_width=True):
        with st.spinner("Loading from AWS S3..."):
            df, message = data_manager.load_aws_s3(
                s3_bucket, s3_file_key, s3_access_key, s3_secret_key, s3_region
            )
            if df is not None:
                st.success(message)
                st.session_state.df = df
                st.session_state.data_loaded = True
                st.dataframe(df.head(10), use_container_width=True)
            else:
                st.error(message)

# Data Preview Section (with SMART VALIDATION)
if st.session_state.data_loaded and st.session_state.df is not None:
    st.markdown("---")
    st.markdown(f"## 📋 Data Validation & Preview - {current_industry}")
    
    df = st.session_state.df
    
    # Initialize validator
    from utils.data_validator import SmartDataValidator, auto_feature_engineer
    validator = SmartDataValidator()
    
    # Validate and prepare data
    with st.spinner("🔍 Analyzing your data..."):
        df_prepared, mapping, issues, warnings = validator.validate_and_prepare(df)
        
        # Display validation report
        is_valid = validator.display_validation_report(df_prepared, mapping, issues, warnings)
    
    if not is_valid:
        st.error("⚠️ Please fix the critical issues before proceeding.")
        st.stop()
    
    # Update session state with prepared data
    st.session_state.df = df_prepared
    
    # Show feature columns
    st.markdown("---")
    st.markdown("### 🎯 Available Features for Training")
    
    feature_cols = validator.get_feature_columns(df_prepared)
    
    if len(feature_cols) == 0:
        st.error("❌ No suitable numeric features found for training!")
        st.stop()
    
    st.success(f"✅ Found {len(feature_cols)} features suitable for churn prediction")
    
    # Display in columns
    cols_per_row = 5
    cols = st.columns(cols_per_row)
    for idx, col in enumerate(feature_cols[:20]):  # Show first 20
        with cols[idx % cols_per_row]:
            st.markdown(f"✓ `{col}`")
    
    if len(feature_cols) > 20:
        with st.expander(f"➕ Show all {len(feature_cols)} features"):
            st.write(feature_cols)
    
    # Auto feature engineering option
    st.markdown("---")
    st.markdown("### 🔧 Feature Engineering")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("💡 Automatically create additional features from your data (ratios, bins, date features, etc.)")
    
    with col2:
        if st.button("🚀 Auto Engineer Features", use_container_width=True):
            with st.spinner("Creating features..."):
                df_engineered = auto_feature_engineer(df_prepared)
                st.session_state.df = df_engineered
                
                new_features = len(df_engineered.columns) - len(df_prepared.columns)
                st.success(f"✅ Created {new_features} new features!")
                st.rerun()
    
    # KPIs
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Records", f"{len(df_prepared):,}")
    
    with col2:
        st.metric("Total Features", len(df_prepared.columns))
    
    with col3:
        st.metric("Missing Values", f"{df_prepared.isnull().sum().sum():,}")
    
    with col4:
        st.metric("Duplicates", f"{df_prepared.duplicated().sum():,}")
    
    with col5:
        memory_mb = df_prepared.memory_usage(deep=True).sum() / 1024**2
        st.metric("Memory Usage", f"{memory_mb:.2f} MB")
    
    # Data preview tabs
    tab1, tab2, tab3 = st.tabs(["📊 Preview", "📈 Statistics", "🔍 Data Types"])
    
    with tab1:
        st.dataframe(df_prepared.head(20), use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            csv = df_prepared.to_csv(index=False)
            st.download_button(
                label="⬇️ Download Prepared Data",
                data=csv,
                file_name=f"{current_industry.lower()}_prepared_data.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            if st.button("➡️ Proceed to EDA", use_container_width=True, type="primary"):
                st.switch_page("pages/03_📈_EDA_Dashboard.py")
    
    with tab2:
        st.dataframe(df_prepared.describe(), use_container_width=True)
    
    with tab3:
        dtype_df = pd.DataFrame({
            'Column': df_prepared.columns,
            'Data Type': df_prepared.dtypes.values,
            'Non-Null Count': df_prepared.count().values,
            'Null Count': df_prepared.isnull().sum().values,
            'Unique Values': df_prepared.nunique().values
        })
        st.dataframe(dtype_df, use_container_width=True)
