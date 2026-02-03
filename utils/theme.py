import streamlit as st
from pathlib import Path

def load_custom_css():
    """Load custom CSS for killer UI"""
    css_file = Path(__file__).parent.parent / "assets" / "custom.css"
    
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    else:
        # Fallback inline CSS if file not found
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        * { font-family: 'Inter', sans-serif !important; }
        .stApp { background: linear-gradient(135deg, #0E1117 0%, #1A1D29 50%, #0E1117 100%); }
        h1 { color: #00D9FF !important; font-weight: 800 !important; text-shadow: 0 0 20px #00D9FF80; }
        div[data-testid="stMetric"] {
            background: linear-gradient(135deg, #1E2130 0%, #252A3D 100%);
            border: 1px solid #00D9FF30;
            border-radius: 16px;
            padding: 25px !important;
            box-shadow: 0 8px 32px rgba(0, 217, 255, 0.15);
            transition: all 0.3s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 48px rgba(0, 217, 255, 0.25);
        }
        </style>
        """, unsafe_allow_html=True)

def create_metric_card(label, value, delta=None, help_text=None):
    """Create a beautiful metric card"""
    col = st.columns(1)[0]
    with col:
        st.metric(
            label=label,
            value=value,
            delta=delta,
            help=help_text
        )

def create_kpi_row(metrics_data):
    """Create a row of KPI cards
    
    Args:
        metrics_data: List of dicts with keys: label, value, delta, help
    """
    cols = st.columns(len(metrics_data))
    for col, metric in zip(cols, metrics_data):
        with col:
            st.metric(
                label=metric.get('label'),
                value=metric.get('value'),
                delta=metric.get('delta'),
                help=metric.get('help')
            )

def page_header(title, subtitle=None, icon="🚀"):
    """Create consistent page headers"""
    st.markdown(f"# {icon} {title}")
    if subtitle:
        st.markdown(f"<p style='font-size: 1.2rem; color: #B0B8C4; margin-top: -20px;'>{subtitle}</p>", 
                    unsafe_allow_html=True)
    st.markdown("---")

def create_card(content, title=None):
    """Create a custom card container"""
    card_html = f"""
    <div class="custom-card">
        {f'<h3 style="margin-top: 0;">{title}</h3>' if title else ''}
        {content}
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
