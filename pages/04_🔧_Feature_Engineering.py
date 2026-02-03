import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder

st.set_page_config(page_title="Feature Engineering", page_icon="🔧", layout="wide")
load_custom_css()

# Check if data is loaded
if not st.session_state.get('data_loaded', False):
    st.error("⚠️ No data loaded! Please load data first.")
    if st.button("Go to Data Setup", type="primary"):
        st.switch_page("pages/02_📊_Data_Setup.py")
    st.stop()

df = st.session_state.df.copy()
current_industry = st.session_state.get('industry', 'Telecom')

page_header(
    f"Feature Engineering - {current_industry}",
    "Create, transform, and select features for optimal model performance",
    "🔧"
)

# Initialize engineered features in session state
if 'engineered_df' not in st.session_state:
    st.session_state.engineered_df = None
if 'selected_features' not in st.session_state:
    st.session_state.selected_features = []

st.markdown("## 🎯 Feature Engineering Pipeline")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🔄 Data Preprocessing",
    "➕ Feature Creation",
    "🎨 Feature Selection",
    "📊 Engineered Features Preview"
])

# Tab 1: Data Preprocessing
with tab1:
    st.markdown("### 🧹 Data Cleaning & Preprocessing")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Missing Values Handling")
        missing_strategy = st.selectbox(
            "Select Strategy",
            ["Drop rows with missing values", "Fill with mean", "Fill with median", "Fill with mode", "Forward fill"]
        )
        
        if st.button("Apply Missing Value Strategy", use_container_width=True):
            if missing_strategy == "Drop rows with missing values":
                df = df.dropna()
                st.success(f"✅ Dropped rows. New shape: {df.shape}")
            elif missing_strategy == "Fill with mean":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
                st.success("✅ Filled missing values with mean")
            elif missing_strategy == "Fill with median":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
                st.success("✅ Filled missing values with median")
            elif missing_strategy == "Fill with mode":
                for col in df.columns:
                    if df[col].isnull().sum() > 0:
                        df[col] = df[col].fillna(df[col].mode()[0])
                st.success("✅ Filled missing values with mode")
            elif missing_strategy == "Forward fill":
                df = df.fillna(method='ffill')
                st.success("✅ Applied forward fill")
            
            st.session_state.engineered_df = df
    
    with col2:
        st.markdown("#### Duplicate Removal")
        duplicates = df.duplicated().sum()
        st.info(f"Found {duplicates} duplicate rows")
        
        if duplicates > 0:
            if st.button("Remove Duplicates", use_container_width=True):
                df = df.drop_duplicates()
                st.success(f"✅ Removed {duplicates} duplicates. New shape: {df.shape}")
                st.session_state.engineered_df = df
    
    # Encoding categorical variables
    st.markdown("### 🏷️ Encode Categorical Variables")
    
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    if 'customer_id' in categorical_cols:
        categorical_cols.remove('customer_id')
    
    if categorical_cols:
        col1, col2 = st.columns(2)
        
        with col1:
            encoding_method = st.selectbox(
                "Select Encoding Method",
                ["Label Encoding", "One-Hot Encoding"]
            )
        
        with col2:
            cols_to_encode = st.multiselect(
                "Select Columns to Encode",
                categorical_cols,
                default=categorical_cols[:3] if len(categorical_cols) >= 3 else categorical_cols
            )
        
        if st.button("Apply Encoding", use_container_width=True):
            if encoding_method == "Label Encoding":
                le = LabelEncoder()
                for col in cols_to_encode:
                    df[col] = le.fit_transform(df[col].astype(str))
                st.success(f"✅ Label encoded {len(cols_to_encode)} columns")
            else:
                df = pd.get_dummies(df, columns=cols_to_encode, drop_first=True)
                st.success(f"✅ One-hot encoded {len(cols_to_encode)} columns")
            
            st.session_state.engineered_df = df

# Tab 2: Feature Creation
with tab2:
    st.markdown("### ➕ Create New Features")
    
    # Automated feature creation
    st.markdown("#### 🤖 Automated Feature Generation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_ratio_features = st.checkbox("Create Ratio Features", value=True)
    with col2:
        create_interaction_features = st.checkbox("Create Interaction Features")
    with col3:
        create_polynomial_features = st.checkbox("Create Polynomial Features")
    
    if st.button("Generate Features", use_container_width=True, type="primary"):
        with st.spinner("Creating features..."):
            feature_count = 0
            
            # Ratio features
            if create_ratio_features:
                if 'total_charges' in df.columns and 'monthly_charges' in df.columns:
                    df['charges_ratio'] = df['total_charges'] / (df['monthly_charges'] + 1)
                    feature_count += 1
                
                if 'tenure_months' in df.columns and 'monthly_charges' in df.columns:
                    df['revenue_per_month'] = df['monthly_charges'] / (df['tenure_months'] + 1)
                    feature_count += 1
                
                if 'active_users' in df.columns and 'seats_purchased' in df.columns:
                    df['seat_utilization'] = df['active_users'] / (df['seats_purchased'] + 1)
                    feature_count += 1
            
            # Interaction features
            if create_interaction_features:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()[:5]
                for i in range(len(numeric_cols)):
                    for j in range(i+1, min(i+3, len(numeric_cols))):
                        col_name = f"{numeric_cols[i]}_{numeric_cols[j]}_interaction"
                        df[col_name] = df[numeric_cols[i]] * df[numeric_cols[j]]
                        feature_count += 1
            
            # Polynomial features
            if create_polynomial_features:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()[:3]
                for col in numeric_cols:
                    df[f"{col}_squared"] = df[col] ** 2
                    feature_count += 1
            
            st.success(f"✅ Created {feature_count} new features!")
            st.session_state.engineered_df = df
            st.rerun()
    
    # Custom feature creation
    st.markdown("#### 🛠️ Custom Feature Creation")
    
    with st.expander("Create Custom Feature"):
        custom_feature_name = st.text_input("Feature Name")
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        col1, col2 = st.columns(2)
        with col1:
            feature_col1 = st.selectbox("Select First Column", numeric_cols, key="custom_col1")
            operation = st.selectbox("Operation", ["+", "-", "*", "/"])
        with col2:
            feature_col2 = st.selectbox("Select Second Column", numeric_cols, key="custom_col2")
        
        if st.button("Create Custom Feature"):
            if custom_feature_name:
                if operation == "+":
                    df[custom_feature_name] = df[feature_col1] + df[feature_col2]
                elif operation == "-":
                    df[custom_feature_name] = df[feature_col1] - df[feature_col2]
                elif operation == "*":
                    df[custom_feature_name] = df[feature_col1] * df[feature_col2]
                elif operation == "/":
                    df[custom_feature_name] = df[feature_col1] / (df[feature_col2] + 1)
                
                st.success(f"✅ Created feature: {custom_feature_name}")
                st.session_state.engineered_df = df

# Tab 3: Feature Selection
with tab3:
    st.markdown("### 🎨 Feature Selection")
    
    if 'churn' in df.columns:
        # Calculate feature importance (correlation with target)
        numeric_df = df.select_dtypes(include=[np.number])
        
        if 'churn' in numeric_df.columns:
            correlations = numeric_df.corr()['churn'].drop('churn').abs().sort_values(ascending=False)
            
            st.markdown("#### 🎯 Top Features by Correlation with Churn")
            
            import plotly.graph_objects as go
            
            top_features = correlations.head(15)
            fig = go.Figure(data=[
                go.Bar(
                    x=top_features.values,
                    y=top_features.index,
                    orientation='h',
                    marker=dict(
                        color=top_features.values,
                        colorscale='Viridis',
                        showscale=True
                    ),
                    text=[f"{val:.3f}" for val in top_features.values],
                    textposition='outside'
                )
            ])
            fig.update_layout(
                title="Top 15 Features by Correlation",
                xaxis_title="Absolute Correlation",
                yaxis_title="Feature",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=500
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Feature selection
            st.markdown("#### ✅ Select Features for Model Training")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                all_features = [col for col in numeric_df.columns if col != 'churn']
                st.session_state.selected_features = st.multiselect(
                    "Select features to use in model",
                    all_features,
                    default=top_features.index.tolist()[:10]
                )
            
            with col2:
                st.metric("Selected Features", len(st.session_state.selected_features))
                st.metric("Total Available", len(all_features))
                
                if len(st.session_state.selected_features) > 0:
                    coverage = (correlations[st.session_state.selected_features].mean() * 100)
                    st.metric("Avg Correlation", f"{coverage:.1f}%")

# Tab 4: Preview
with tab4:
    st.markdown("### 📊 Engineered Features Preview")
    
    if st.session_state.engineered_df is not None:
        display_df = st.session_state.engineered_df
    else:
        display_df = df
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Features", len(display_df.columns))
    with col2:
        st.metric("Numeric Features", len(display_df.select_dtypes(include=[np.number]).columns))
    with col3:
        st.metric("Categorical Features", len(display_df.select_dtypes(include=['object']).columns))
    with col4:
        st.metric("Total Rows", len(display_df))
    
    st.markdown("#### 🔍 Feature Preview")
    st.dataframe(display_df.head(20), use_container_width=True)
    
    # Save engineered features
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Save Engineered Features", use_container_width=True, type="primary"):
            st.session_state.engineered_df = display_df
            st.session_state.df = display_df
            st.success("✅ Features saved successfully!")
    
    with col2:
        if st.button("➡️ Proceed to Model Training", use_container_width=True, type="primary"):
            st.session_state.engineered_df = display_df
            st.session_state.df = display_df
            st.switch_page("pages/05_🤖_Model_Training.py")
