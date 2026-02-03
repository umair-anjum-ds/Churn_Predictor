# 🎯 Churn Prediction & Retention Simulator

A comprehensive Streamlit-based application for predicting customer churn and simulating retention strategies across multiple industries. This powerful tool combines machine learning, real-time monitoring, and business impact analysis to help organizations reduce customer attrition and maximize revenue retention.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Application Structure](#application-structure)
- [Supported Industries](#supported-industries)
- [Technology Stack](#technology-stack)
- [Pages Overview](#pages-overview)
- [Contributing](#contributing)
- [License](#license)

## 🌟 Overview

The Churn Prediction & Retention Simulator is an end-to-end solution for understanding, predicting, and preventing customer churn. It provides:

- **Multi-Industry Support**: Tailored for Telecom, SaaS, and Banking sectors
- **Advanced ML Models**: XGBoost, LightGBM, and other state-of-the-art algorithms
- **Interactive Dashboards**: Real-time visualization and monitoring
- **Business Impact Analysis**: ROI calculations and financial projections
- **Retention Simulation**: Test different strategies before implementation
- **Actionable Recommendations**: AI-powered insights for reducing churn

## ✨ Features

### Core Capabilities

- 📊 **Data Setup & Validation**: Upload data from CSV, databases, or cloud storage
- 📈 **Exploratory Data Analysis**: Interactive visualizations and statistical insights
- 🔧 **Feature Engineering**: Automated feature creation and selection
- 🤖 **Model Training**: Multiple ML algorithms with hyperparameter tuning
- 🎯 **Churn Prediction**: Real-time customer risk scoring
- 🎮 **Retention Simulator**: Test intervention strategies and measure impact
- 💡 **Smart Recommendations**: Personalized retention strategies per customer
- 📡 **Real-Time Monitoring**: Live dashboard for tracking churn metrics
- 💰 **Business Impact**: Financial analysis and ROI calculations
- ⚙️ **Settings**: Customizable configurations and preferences

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download the repository**
   ```bash
   cd Churn_Predictor
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run App.py
   ```

5. **Access the application**
   Open your browser and navigate to `http://localhost:8501`

## 📖 Usage

### Quick Start Guide

1. **Launch the Application**
   - Run `streamlit run App.py`
   - The homepage displays key metrics and industry selection

2. **Load Your Data** (📊 Data Setup)
   - Upload CSV files or connect to databases
   - Select your industry (Telecom, SaaS, or Banking)
   - Validate data quality

3. **Explore Your Data** (📈 EDA Dashboard)
   - View distribution charts and correlations
   - Identify churn patterns
   - Generate statistical insights

4. **Engineer Features** (🔧 Feature Engineering)
   - Create derived features
   - Select important variables
   - Prepare data for modeling

5. **Train Models** (🤖 Model Training)
   - Choose algorithms (XGBoost, LightGBM, etc.)
   - Tune hyperparameters
   - Compare model performance

6. **Make Predictions** (🎯 Churn Prediction)
   - Score individual customers
   - Identify at-risk segments
   - Export predictions

7. **Simulate Strategies** (🎮 Retention Simulator)
   - Test different intervention strategies
   - Measure potential impact
   - Optimize retention budget

8. **Get Recommendations** (💡 Recommendations)
   - Receive personalized retention strategies
   - Prioritize high-value customers
   - Implement action plans

## 📁 Application Structure

```
Churn_Predictor/
│
├── App.py                          # Main application entry point
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── assets/
│   └── custom.css                  # Custom styling
│
├── pages/
│   ├── 02_📊_Data_Setup.py         # Data loading and validation
│   ├── 03_📈_EDA_Dashboard.py      # Exploratory data analysis
│   ├── 04_🔧_Feature_Engineering.py # Feature creation and selection
│   ├── 05_🤖_Model_Training.py     # ML model training
│   ├── 06_🎯_Churn_Prediction.py   # Customer risk scoring
│   ├── 07_🎮_Retention_Simulator.py # Strategy simulation
│   ├── 08_💡_Recommendations.py    # Actionable insights
│   ├── 09_📡_Real_Time_Monitoring.py # Live dashboard
│   ├── 10_💰_Business_Impact.py    # Financial analysis
│   └── 11_⚙️_Settings.py          # Application settings
│
└── utils/
    ├── data_loader.py              # Data loading utilities
    ├── data_validator.py           # Data validation functions
    └── theme.py                    # UI theme and styling
```

## 🏢 Supported Industries

### Telecom 📡
- Call duration & frequency analysis
- Network quality metrics
- Plan usage patterns
- Customer service interactions

### SaaS 💻
- Feature usage tracking
- Login frequency analysis
- Support ticket patterns
- Subscription tier behavior

### Banking 🏦
- Transaction frequency analysis
- Account balance trends
- Product usage patterns
- Branch visit frequency

## 🛠️ Technology Stack

### Core Framework
- **Streamlit**: Web application framework
- **Python 3.8+**: Programming language

### Data Processing
- **Pandas**: Data manipulation
- **NumPy**: Numerical computing

### Machine Learning
- **Scikit-learn**: ML algorithms and preprocessing
- **XGBoost**: Gradient boosting
- **LightGBM**: Light gradient boosting
- **SHAP**: Model explainability

### Visualization
- **Plotly**: Interactive charts
- **Seaborn**: Statistical visualization

### Database & Storage
- **MongoDB**: NoSQL database support (via pymongo)
- **PostgreSQL**: Relational database support (via psycopg2)
- **MySQL**: Relational database support (via mysql-connector)
- **SQLAlchemy**: Database ORM
- **AWS S3**: Cloud storage (via boto3)
- **Google Cloud Storage**: Cloud storage support

### Data Formats
- **OpenPyXL**: Excel file handling
- **CSV**: Standard data format support

## 📄 Pages Overview

### 1. 🏠 Home (App.py)
Main dashboard displaying:
- Key performance indicators (KPIs)
- Total customers and churn rate
- Revenue metrics and at-risk analysis
- Quick navigation to all features

### 2. 📊 Data Setup
- Multiple data source support (CSV, databases, cloud storage)
- Data validation and quality checks
- Industry-specific configurations
- Sample data generation

### 3. 📈 EDA Dashboard
- Distribution analysis
- Correlation heatmaps
- Churn pattern identification
- Statistical summaries

### 4. 🔧 Feature Engineering
- Automated feature creation
- Feature importance analysis
- Feature selection tools
- Data transformation utilities

### 5. 🤖 Model Training
- Multiple algorithm support
- Hyperparameter optimization
- Cross-validation
- Model comparison and selection

### 6. 🎯 Churn Prediction
- Individual customer scoring
- Batch predictions
- Risk segmentation
- Export capabilities

### 7. 🎮 Retention Simulator
- Strategy scenario testing
- Impact measurement
- Budget optimization
- A/B testing simulation

### 8. 💡 Recommendations
- AI-powered retention strategies
- Customer prioritization
- Personalized action plans
- Success probability scoring

### 9. 📡 Real-Time Monitoring
- Live churn metrics
- Alert system
- Trend analysis
- Performance tracking

### 10. 💰 Business Impact
- ROI calculations
- Revenue impact analysis
- Cost-benefit analysis
- Financial projections

### 11. ⚙️ Settings
- Application preferences
- Model configurations
- Data source settings
- Notification preferences

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## 📧 Support

For questions or support, please open an issue in the repository.

## 📝 License

This project is provided as-is for educational and commercial use.

---

**Built with ❤️ using Streamlit and Python**

*Last Updated: January 2026*
