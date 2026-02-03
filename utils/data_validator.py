import pandas as pd
import numpy as np
import streamlit as st

class SmartDataValidator:
    """Intelligently validates and maps columns from any dataset"""
    
    def __init__(self):
        # Define possible column name variations for each required field
        self.column_mappings = {
            'customer_id': ['customer_id', 'customerid', 'id', 'customer_number', 'cust_id', 'user_id', 'account_id', 'client_id'],
            'churn': ['churn', 'churned', 'is_churn', 'attrition', 'left', 'cancelled', 'status', 'customer_status'],
            'tenure': ['tenure', 'tenure_months', 'months', 'duration', 'account_age', 'customer_tenure', 'time_with_company'],
            'monthly_charges': ['monthly_charges', 'monthlycharges', 'monthly_fee', 'monthly_revenue', 'mrr', 'monthly_payment', 'subscription_fee'],
            'total_charges': ['total_charges', 'totalcharges', 'total_revenue', 'lifetime_revenue', 'total_spent', 'cumulative_charges'],
            'contract_type': ['contract_type', 'contract', 'subscription_type', 'plan_type', 'account_type', 'tier', 'package'],
            'age': ['age', 'customer_age', 'user_age', 'years_old'],
            'gender': ['gender', 'sex'],
            'location': ['location', 'city', 'state', 'region', 'country', 'address'],
        }
    
    def detect_column_mapping(self, df):
        """Automatically detect which columns map to standard fields"""
        mapping = {}
        detected_columns = []
        
        df_lower = {col.lower().replace(' ', '_'): col for col in df.columns}
        
        for standard_name, possible_names in self.column_mappings.items():
            for possible_name in possible_names:
                if possible_name.lower() in df_lower:
                    original_col = df_lower[possible_name.lower()]
                    mapping[standard_name] = original_col
                    detected_columns.append(original_col)
                    break
        
        return mapping, detected_columns
    
    def detect_churn_column(self, df):
        """Smart detection of churn/target column"""
        possible_churn_cols = ['churn', 'churned', 'is_churn', 'attrition', 'left', 
                               'cancelled', 'status', 'customer_status', 'exited', 'target']
        
        for col in df.columns:
            col_lower = col.lower().replace(' ', '_')
            if col_lower in possible_churn_cols:
                # Check if it's binary
                unique_vals = df[col].nunique()
                if unique_vals <= 3:
                    return col
        
        # Check for binary columns
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64', 'bool']:
                unique_vals = df[col].nunique()
                if unique_vals == 2:
                    unique_set = set(df[col].unique())
                    if unique_set.issubset({0, 1, True, False, 'Yes', 'No', 'yes', 'no'}):
                        return col
        
        return None
    
    def standardize_churn_column(self, df, churn_col):
        """Convert churn column to binary 0/1"""
        if churn_col not in df.columns:
            return df
        
        # Map various formats to 0/1
        if df[churn_col].dtype == 'object':
            churn_map = {
                'Yes': 1, 'yes': 1, 'YES': 1, 'Y': 1, 'y': 1,
                'No': 0, 'no': 0, 'NO': 0, 'N': 0, 'n': 0,
                'True': 1, 'true': 1, 'TRUE': 1,
                'False': 0, 'false': 0, 'FALSE': 0,
                'Churned': 1, 'churned': 1, 'Active': 0, 'active': 0,
                'Left': 1, 'left': 1, 'Stayed': 0, 'stayed': 0,
                '1': 1, '0': 0
            }
            df['churn'] = df[churn_col].map(churn_map).fillna(0).astype(int)
        else:
            df['churn'] = df[churn_col].astype(int)
        
        return df
    
    def validate_and_prepare(self, df):
        """Main validation and preparation function"""
        issues = []
        warnings = []
        
        # 1. Detect column mappings
        mapping, detected_cols = self.detect_column_mapping(df)
        
        # 2. Detect churn column
        churn_col = self.detect_churn_column(df)
        
        if churn_col is None:
            issues.append("❌ No churn/target column detected. Please ensure your data has a binary target variable.")
        else:
            df = self.standardize_churn_column(df, churn_col)
            if churn_col != 'churn':
                warnings.append(f"✅ Detected churn column: '{churn_col}' → mapped to 'churn'")
        
        # 3. Check for numeric features
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if 'churn' in numeric_cols:
            numeric_cols.remove('churn')
        
        if len(numeric_cols) < 3:
            warnings.append(f"⚠️ Only {len(numeric_cols)} numeric features found. Model may have limited predictive power.")
        
        # 4. Check for missing values
        missing_pct = (df.isnull().sum() / len(df) * 100)
        high_missing = missing_pct[missing_pct > 50]
        
        if len(high_missing) > 0:
            warnings.append(f"⚠️ {len(high_missing)} columns have >50% missing values")
        
        # 5. Check data size
        if len(df) < 100:
            issues.append(f"❌ Dataset too small ({len(df)} rows). Need at least 100 rows for training.")
        elif len(df) < 500:
            warnings.append(f"⚠️ Small dataset ({len(df)} rows). Results may not be reliable.")
        
        # 6. Handle duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            warnings.append(f"⚠️ Found {duplicates} duplicate rows")
        
        return df, mapping, issues, warnings
    
    def get_feature_columns(self, df):
        """Get list of features suitable for training"""
        # Exclude non-numeric and identifier columns
        exclude_keywords = ['id', 'name', 'email', 'phone', 'address', 'date', 'time', 'timestamp']
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove churn column
        if 'churn' in numeric_cols:
            numeric_cols.remove('churn')
        
        # Remove ID-like columns
        feature_cols = []
        for col in numeric_cols:
            col_lower = col.lower()
            if not any(keyword in col_lower for keyword in exclude_keywords):
                feature_cols.append(col)
        
        return feature_cols
    
    def display_validation_report(self, df, mapping, issues, warnings):
        """Display a nice validation report in Streamlit"""
        
        st.markdown("### 📋 Data Validation Report")
        
        # Show issues
        if issues:
            st.error("**Critical Issues Found:**")
            for issue in issues:
                st.markdown(f"- {issue}")
            return False
        
        # Show warnings
        if warnings:
            st.warning("**Warnings:**")
            for warning in warnings:
                st.markdown(f"- {warning}")
        
        # Show detected mappings
        if mapping:
            st.success("**Detected Column Mappings:**")
            cols = st.columns(3)
            for idx, (standard, original) in enumerate(mapping.items()):
                with cols[idx % 3]:
                    st.markdown(f"**{standard}** ← `{original}`")
        
        # Show statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", f"{len(df):,}")
        with col2:
            st.metric("Total Columns", len(df.columns))
        with col3:
            numeric_count = len(df.select_dtypes(include=[np.number]).columns)
            st.metric("Numeric Features", numeric_count)
        with col4:
            if 'churn' in df.columns:
                churn_rate = df['churn'].mean() * 100
                st.metric("Churn Rate", f"{churn_rate:.1f}%")
        
        return True


def auto_feature_engineer(df):
    """Automatically create useful features from any dataset"""
    df_engineered = df.copy()
    
    # 1. Detect date columns and create age/duration features
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                df_engineered[col + '_date'] = pd.to_datetime(df[col], errors='coerce')
                if df_engineered[col + '_date'].notna().sum() > len(df) * 0.5:
                    df_engineered[col + '_days_ago'] = (pd.Timestamp.now() - df_engineered[col + '_date']).dt.days
                df_engineered = df_engineered.drop(col + '_date', axis=1)
            except:
                pass
    
    # 2. Create interaction features for top numeric columns
    numeric_cols = df_engineered.select_dtypes(include=[np.number]).columns.tolist()
    if 'churn' in numeric_cols:
        numeric_cols.remove('churn')
    
    # Only for top 5 columns by importance
    if len(numeric_cols) >= 2:
        for i in range(min(3, len(numeric_cols))):
            for j in range(i+1, min(3, len(numeric_cols))):
                col1, col2 = numeric_cols[i], numeric_cols[j]
                # Ratio
                if (df_engineered[col2] != 0).all():
                    df_engineered[f'{col1}_{col2}_ratio'] = df_engineered[col1] / (df_engineered[col2] + 1)
    
    # 3. Binning for high-cardinality numeric columns
    for col in numeric_cols[:5]:
        if df_engineered[col].nunique() > 50:
            df_engineered[f'{col}_bin'] = pd.qcut(df_engineered[col], q=5, labels=False, duplicates='drop')
    
    return df_engineered
