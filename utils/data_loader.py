import streamlit as st
import pandas as pd
import pymongo
import psycopg2
import mysql.connector
from sqlalchemy import create_engine
import requests
import json
import boto3
from google.cloud import storage
from io import StringIO, BytesIO
import numpy as np

class DataSourceManager:
    """Handles all 7 data source integrations"""
    
    @staticmethod
    def load_csv_file(uploaded_file):
        """1. CSV File Upload"""
        try:
            df = pd.read_csv(uploaded_file)
            return df, f"✅ Loaded {len(df)} rows from CSV"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_excel_file(uploaded_file):
        """2. Excel File Upload"""
        try:
            df = pd.read_excel(uploaded_file)
            return df, f"✅ Loaded {len(df)} rows from Excel"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_postgresql(host, port, database, user, password, query):
        """3. PostgreSQL Database"""
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                database=database,
                user=user,
                password=password
            )
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df, f"✅ Loaded {len(df)} rows from PostgreSQL"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_mysql(host, port, database, user, password, query):
        """4. MySQL Database"""
        try:
            conn = mysql.connector.connect(
                host=host,
                port=port,
                database=database,
                user=user,
                password=password
            )
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df, f"✅ Loaded {len(df)} rows from MySQL"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_mongodb(connection_string, database, collection, query_filter=None):
        """5. MongoDB"""
        try:
            client = pymongo.MongoClient(connection_string)
            db = client[database]
            coll = db[collection]
            
            if query_filter:
                query = json.loads(query_filter)
            else:
                query = {}
            
            cursor = coll.find(query)
            df = pd.DataFrame(list(cursor))
            client.close()
            
            if '_id' in df.columns:
                df = df.drop('_id', axis=1)
            
            return df, f"✅ Loaded {len(df)} rows from MongoDB"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_api(url, headers=None, params=None, auth_token=None):
        """6. REST API"""
        try:
            headers_dict = json.loads(headers) if headers else {}
            params_dict = json.loads(params) if params else {}
            
            if auth_token:
                headers_dict['Authorization'] = f'Bearer {auth_token}'
            
            response = requests.get(url, headers=headers_dict, params=params_dict)
            response.raise_for_status()
            
            data = response.json()
            
            # Handle different JSON structures
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                if 'data' in data:
                    df = pd.DataFrame(data['data'])
                elif 'results' in data:
                    df = pd.DataFrame(data['results'])
                else:
                    df = pd.DataFrame([data])
            else:
                return None, "❌ Unsupported JSON format"
            
            return df, f"✅ Loaded {len(df)} rows from API"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"
    
    @staticmethod
    def load_aws_s3(bucket_name, file_key, aws_access_key, aws_secret_key, region='us-east-1'):
        """7. AWS S3"""
        try:
            s3_client = boto3.client(
                's3',
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                region_name=region
            )
            
            obj = s3_client.get_object(Bucket=bucket_name, Key=file_key)
            data = obj['Body'].read()
            
            if file_key.endswith('.csv'):
                df = pd.read_csv(BytesIO(data))
            elif file_key.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(BytesIO(data))
            elif file_key.endswith('.json'):
                df = pd.read_json(BytesIO(data))
            else:
                return None, "❌ Unsupported file format"
            
            return df, f"✅ Loaded {len(df)} rows from AWS S3"
        except Exception as e:
            return None, f"❌ Error: {str(e)}"

def generate_sample_data(industry='Telecom'):
    """Generate industry-specific sample churn data"""
    np.random.seed(42)
    n_customers = 1000
    
    if industry == 'Telecom':
        return generate_telecom_data(n_customers)
    elif industry == 'SaaS':
        return generate_saas_data(n_customers)
    elif industry == 'Banking':
        return generate_banking_data(n_customers)
    else:
        return generate_telecom_data(n_customers)

def generate_telecom_data(n_customers):
    """Generate sample telecom churn data"""
    np.random.seed(42)
    
    data = {
        'customer_id': [f'TEL{str(i).zfill(6)}' for i in range(1, n_customers + 1)],
        'gender': np.random.choice(['Male', 'Female'], n_customers),
        'age': np.random.randint(18, 70, n_customers),
        'tenure_months': np.random.randint(1, 72, n_customers),
        'monthly_charges': np.round(np.random.uniform(20, 120, n_customers), 2),
        'total_charges': np.round(np.random.uniform(100, 8000, n_customers), 2),
        'contract_type': np.random.choice(['Month-to-Month', 'One Year', 'Two Year'], n_customers),
        'internet_service': np.random.choice(['DSL', 'Fiber Optic', 'No'], n_customers),
        'phone_service': np.random.choice(['Yes', 'No'], n_customers),
        'tech_support': np.random.choice(['Yes', 'No', 'No internet'], n_customers),
        'payment_method': np.random.choice(['Electronic check', 'Mailed check', 'Credit card', 'Bank transfer'], n_customers),
        'paperless_billing': np.random.choice(['Yes', 'No'], n_customers),
        'call_duration_avg_min': np.round(np.random.uniform(50, 500, n_customers), 1),
        'data_usage_gb': np.round(np.random.uniform(1, 100, n_customers), 2),
        'support_tickets': np.random.randint(0, 10, n_customers),
        'churn': np.random.choice([0, 1], n_customers, p=[0.73, 0.27])
    }
    
    df = pd.DataFrame(data)
    return df

def generate_saas_data(n_customers):
    """Generate sample SaaS churn data"""
    np.random.seed(42)
    
    data = {
        'customer_id': [f'SAS{str(i).zfill(6)}' for i in range(1, n_customers + 1)],
        'company_size': np.random.choice(['1-10', '11-50', '51-200', '201-1000', '1000+'], n_customers),
        'industry': np.random.choice(['Tech', 'Finance', 'Healthcare', 'Retail', 'Education'], n_customers),
        'subscription_tier': np.random.choice(['Basic', 'Professional', 'Enterprise'], n_customers),
        'tenure_months': np.random.randint(1, 60, n_customers),
        'monthly_mrr': np.round(np.random.uniform(50, 5000, n_customers), 2),
        'login_frequency': np.random.randint(0, 100, n_customers),
        'feature_adoption_rate': np.round(np.random.uniform(0, 100, n_customers), 1),
        'api_calls_monthly': np.random.randint(0, 10000, n_customers),
        'support_tickets': np.random.randint(0, 15, n_customers),
        'seats_purchased': np.random.randint(1, 500, n_customers),
        'active_users': np.random.randint(1, 450, n_customers),
        'last_login_days': np.random.randint(0, 60, n_customers),
        'feature_usage_score': np.round(np.random.uniform(0, 100, n_customers), 1),
        'payment_method': np.random.choice(['Credit Card', 'ACH', 'Invoice', 'PayPal'], n_customers),
        'churn': np.random.choice([0, 1], n_customers, p=[0.78, 0.22])
    }
    
    df = pd.DataFrame(data)
    return df

def generate_banking_data(n_customers):
    """Generate sample banking churn data"""
    np.random.seed(42)
    
    data = {
        'customer_id': [f'BNK{str(i).zfill(6)}' for i in range(1, n_customers + 1)],
        'gender': np.random.choice(['Male', 'Female'], n_customers),
        'age': np.random.randint(18, 75, n_customers),
        'tenure_years': np.random.randint(0, 30, n_customers),
        'account_balance': np.round(np.random.uniform(100, 100000, n_customers), 2),
        'num_products': np.random.randint(1, 5, n_customers),
        'has_credit_card': np.random.choice([0, 1], n_customers),
        'is_active_member': np.random.choice([0, 1], n_customers),
        'transaction_count': np.random.randint(0, 200, n_customers),
        'branch_visits_year': np.random.randint(0, 50, n_customers),
        'digital_banking_usage': np.round(np.random.uniform(0, 100, n_customers), 1),
        'loan_amount': np.round(np.random.uniform(0, 500000, n_customers), 2),
        'credit_score': np.random.randint(300, 850, n_customers),
        'complaints': np.random.randint(0, 5, n_customers),
        'geography': np.random.choice(['Urban', 'Suburban', 'Rural'], n_customers),
        'employment_status': np.random.choice(['Employed', 'Self-Employed', 'Retired', 'Student'], n_customers),
        'churn': np.random.choice([0, 1], n_customers, p=[0.80, 0.20])
    }
    
    df = pd.DataFrame(data)
    return df

# Keep backwards compatibility
def generate_sample_telecom_data():
    """Legacy function for backwards compatibility"""
    return generate_telecom_data(1000)
