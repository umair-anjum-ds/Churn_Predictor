import streamlit as st
from utils.theme import load_custom_css, page_header
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve
import xgboost as xgb
import lightgbm as lgb
import pickle
from datetime import datetime

st.set_page_config(page_title="Model Training", page_icon="🤖", layout="wide")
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
    f"Model Training & Evaluation - {current_industry}",
    "Train and compare multiple ML algorithms for churn prediction",
    "🤖"
)

# Initialize session state
if 'trained_models' not in st.session_state:
    st.session_state.trained_models = {}
if 'model_metrics' not in st.session_state:
    st.session_state.model_metrics = {}
if 'best_model' not in st.session_state:
    st.session_state.best_model = None
if 'X_train' not in st.session_state:
    st.session_state.X_train = None
if 'X_test' not in st.session_state:
    st.session_state.X_test = None
if 'y_train' not in st.session_state:
    st.session_state.y_train = None
if 'y_test' not in st.session_state:
    st.session_state.y_test = None
if 'scaler' not in st.session_state:
    st.session_state.scaler = None

# Check if churn column exists
if 'churn' not in df.columns:
    st.error("⚠️ 'churn' column not found in dataset. Please ensure your data has a target variable.")
    st.stop()

# Prepare data
st.markdown("## 📋 Data Preparation")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Samples", f"{len(df):,}")
with col2:
    churn_count = df['churn'].sum()
    st.metric("Churned Customers", f"{churn_count:,}")
with col3:
    churn_rate = (churn_count / len(df)) * 100
    st.metric("Churn Rate", f"{churn_rate:.1f}%")
with col4:
    st.metric("Features Available", len(df.columns) - 1)

st.markdown("---")

# Configuration Section
st.markdown("## ⚙️ Training Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    test_size = st.slider("Test Set Size (%)", 10, 40, 20, 5) / 100
    
with col2:
    random_state = st.number_input("Random State", 0, 100, 42)
    
with col3:
    scale_features = st.checkbox("Scale Features", value=True)

# Feature Selection
st.markdown("### 🎯 Feature Selection")

# Get numeric columns only (exclude target)
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
if 'churn' in numeric_cols:
    numeric_cols.remove('churn')

# Remove customer_id if exists
feature_cols = [col for col in numeric_cols if 'id' not in col.lower()]

selected_features = st.multiselect(
    "Select features for training (default: all numeric features)",
    feature_cols,
    default=feature_cols[:15] if len(feature_cols) > 15 else feature_cols
)

if len(selected_features) == 0:
    st.warning("⚠️ Please select at least one feature")
    st.stop()

# Model Selection
st.markdown("### 🎯 Select Models to Train")

col1, col2, col3 = st.columns(3)

with col1:
    train_logistic = st.checkbox("Logistic Regression", value=True)
    train_decision_tree = st.checkbox("Decision Tree", value=True)
    
with col2:
    train_random_forest = st.checkbox("Random Forest", value=True)
    train_gradient_boost = st.checkbox("Gradient Boosting", value=True)
    
with col3:
    train_xgboost = st.checkbox("XGBoost", value=True)
    train_lightgbm = st.checkbox("LightGBM", value=True)

# Training Button
if st.button("🚀 Start Training", use_container_width=True, type="primary"):
    
    with st.spinner("Preparing data..."):
        # Prepare features and target
        X = df[selected_features].fillna(0)
        y = df['churn']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Scale features
        if scale_features:
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            st.session_state.scaler = scaler
        else:
            X_train_scaled = X_train.values
            X_test_scaled = X_test.values
        
        # Save to session state
        st.session_state.X_train = X_train_scaled
        st.session_state.X_test = X_test_scaled
        st.session_state.y_train = y_train
        st.session_state.y_test = y_test
        st.session_state.feature_names = selected_features
    
    st.success("✅ Data prepared successfully!")
    
    # Train models
    models_to_train = []
    if train_logistic:
        models_to_train.append(("Logistic Regression", LogisticRegression(max_iter=1000, random_state=random_state)))
    if train_decision_tree:
        models_to_train.append(("Decision Tree", DecisionTreeClassifier(random_state=random_state)))
    if train_random_forest:
        models_to_train.append(("Random Forest", RandomForestClassifier(n_estimators=100, random_state=random_state)))
    if train_gradient_boost:
        models_to_train.append(("Gradient Boosting", GradientBoostingClassifier(n_estimators=100, random_state=random_state)))
    if train_xgboost:
        models_to_train.append(("XGBoost", xgb.XGBClassifier(n_estimators=100, random_state=random_state, eval_metric='logloss')))
    if train_lightgbm:
        models_to_train.append(("LightGBM", lgb.LGBMClassifier(n_estimators=100, random_state=random_state, verbose=-1)))
    
    # Training progress
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    results = []
    
    for idx, (model_name, model) in enumerate(models_to_train):
        status_text.text(f"Training {model_name}... ({idx+1}/{len(models_to_train)})")
        
        try:
            # Train model
            model.fit(X_train_scaled, y_train)
            
            # Predictions
            y_pred = model.predict(X_test_scaled)
            y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            roc_auc = roc_auc_score(y_test, y_pred_proba)
            
            # Store results
            results.append({
                'Model': model_name,
                'Accuracy': accuracy,
                'Precision': precision,
                'Recall': recall,
                'F1-Score': f1,
                'ROC-AUC': roc_auc
            })
            
            # Save model
            st.session_state.trained_models[model_name] = {
                'model': model,
                'predictions': y_pred,
                'predictions_proba': y_pred_proba,
                'metrics': {
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1': f1,
                    'roc_auc': roc_auc
                }
            }
            
        except Exception as e:
            st.error(f"Error training {model_name}: {str(e)}")
        
        progress_bar.progress((idx + 1) / len(models_to_train))
    
    status_text.text("✅ Training completed!")
    st.session_state.model_metrics = results
    st.session_state.model_trained = True
    
    # Find best model
    results_df = pd.DataFrame(results)
    best_idx = results_df['ROC-AUC'].idxmax()
    st.session_state.best_model = results_df.iloc[best_idx]['Model']
    st.session_state.model_accuracy = results_df.iloc[best_idx]['Accuracy'] * 100
    
    st.balloons()
    st.rerun()

# Display Results
if st.session_state.get('model_trained', False) and len(st.session_state.model_metrics) > 0:
    
    st.markdown("---")
    st.markdown("## 📊 Model Performance Comparison")
    
    results_df = pd.DataFrame(st.session_state.model_metrics)
    
    # Highlight best model
    best_model = st.session_state.best_model
    st.success(f"🏆 **Best Model:** {best_model} (ROC-AUC: {results_df[results_df['Model'] == best_model]['ROC-AUC'].values[0]:.4f})")
    
    # Display metrics table
    st.dataframe(
        results_df.style.highlight_max(subset=['Accuracy', 'Precision', 'Recall', 'F1-Score', 'ROC-AUC'], 
                                       color='lightgreen', axis=0)
                        .format({
                            'Accuracy': '{:.4f}',
                            'Precision': '{:.4f}',
                            'Recall': '{:.4f}',
                            'F1-Score': '{:.4f}',
                            'ROC-AUC': '{:.4f}'
                        }),
        use_container_width=True,
        hide_index=True
    )
    
    # Visualizations
    st.markdown("### 📈 Performance Visualizations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Metrics comparison
        metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'ROC-AUC']
        fig = go.Figure()
        
        for metric in metrics:
            fig.add_trace(go.Bar(
                name=metric,
                x=results_df['Model'],
                y=results_df[metric],
                text=results_df[metric].round(3),
                textposition='outside'
            ))
        
        fig.update_layout(
            title="Model Performance Metrics",
            barmode='group',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400,
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # ROC-AUC comparison
        fig = go.Figure(data=[
            go.Bar(
                x=results_df['Model'],
                y=results_df['ROC-AUC'],
                marker=dict(
                    color=results_df['ROC-AUC'],
                    colorscale='Viridis',
                    showscale=True
                ),
                text=results_df['ROC-AUC'].round(4),
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title="ROC-AUC Score Comparison",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400,
            xaxis_tickangle=-45,
            yaxis=dict(range=[0, 1.1])
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed Analysis for Best Model
    st.markdown(f"### 🔍 Detailed Analysis - {best_model}")
    
    best_model_data = st.session_state.trained_models[best_model]
    y_pred = best_model_data['predictions']
    y_pred_proba = best_model_data['predictions_proba']
    y_test = st.session_state.y_test
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        
        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=['Predicted: Retained', 'Predicted: Churned'],
            y=['Actual: Retained', 'Actual: Churned'],
            text=cm,
            texttemplate='%{text}',
            textfont={"size": 16},
            colorscale='Blues',
            showscale=True
        ))
        
        fig.update_layout(
            title=f"Confusion Matrix - {best_model}",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Display metrics
        tn, fp, fn, tp = cm.ravel()
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("True Positives", tp)
            st.metric("False Positives", fp)
        with col_b:
            st.metric("True Negatives", tn)
            st.metric("False Negatives", fn)
    
    with col2:
        # ROC Curve
        fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=fpr,
            y=tpr,
            mode='lines',
            name=f'{best_model} (AUC = {best_model_data["metrics"]["roc_auc"]:.3f})',
            line=dict(color='#00D9FF', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode='lines',
            name='Random Classifier',
            line=dict(color='red', width=2, dash='dash')
        ))
        
        fig.update_layout(
            title=f"ROC Curve - {best_model}",
            xaxis_title="False Positive Rate",
            yaxis_title="True Positive Rate",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Feature Importance (for tree-based models)
    if best_model in ['Random Forest', 'Gradient Boosting', 'XGBoost', 'LightGBM', 'Decision Tree']:
        st.markdown(f"### 🎯 Feature Importance - {best_model}")
        
        model = best_model_data['model']
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
            feature_names = st.session_state.feature_names
            
            importance_df = pd.DataFrame({
                'Feature': feature_names,
                'Importance': importances
            }).sort_values('Importance', ascending=False).head(15)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=importance_df['Importance'],
                    y=importance_df['Feature'],
                    orientation='h',
                    marker=dict(
                        color=importance_df['Importance'],
                        colorscale='Viridis',
                        showscale=True
                    ),
                    text=importance_df['Importance'].round(4),
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title="Top 15 Most Important Features",
                xaxis_title="Importance Score",
                yaxis_title="Feature",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#FAFAFA'),
                height=500
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Model Export
    st.markdown("### 💾 Save & Export")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Download Best Model", use_container_width=True):
            model = st.session_state.trained_models[best_model]['model']
            model_bytes = pickle.dumps(model)
            st.download_button(
                label="Download Model File",
                data=model_bytes,
                file_name=f"{best_model.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.pkl",
                mime="application/octet-stream"
            )
    
    with col2:
        if st.button("📊 Download Metrics Report", use_container_width=True):
            csv = results_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"model_metrics_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col3:
        if st.button("➡️ Proceed to Predictions", use_container_width=True, type="primary"):
            st.switch_page("pages/06_🎯_Churn_Prediction.py")

else:
    st.info("👆 Configure training parameters and click 'Start Training' to begin")
