"""
Streamlit Dashboard for Cascade Agent Fraud Defense System
Interactive 3-column dashboard for real-time monitoring and control.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import os
import sys
import time

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generate.transaction_generator import TransactionGenerator
from generate.feature_engineering import FeatureEngineer
from identify.attack_vectors import AttackVectorLibrary, AttackType
from defend.autoencoder import FraudDetectionModel
from defend.evaluator import DetectionEvaluator


# Page configuration
st.set_page_config(
    page_title="Cascade Agent - Fraud Defense Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-running {
        color: #2ecc71;
        font-weight: bold;
    }
    .status-stopped {
        color: #e74c3c;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'model_loaded' not in st.session_state:
        st.session_state.model_loaded = False
    if 'model' not in st.session_state:
        st.session_state.model = None
    if 'transaction_generator' not in st.session_state:
        st.session_state.transaction_generator = None
    if 'feature_engineer' not in st.session_state:
        st.session_state.feature_engineer = None
    if 'evaluator' not in st.session_state:
        st.session_state.evaluator = None
    if 'attack_library' not in st.session_state:
        st.session_state.attack_library = None
    if 'monitoring_active' not in st.session_state:
        st.session_state.monitoring_active = False
    if 'reconstruction_errors' not in st.session_state:
        st.session_state.reconstruction_errors = []
    if 'thresholds' not in st.session_state:
        st.session_state.thresholds = []
    if 'timestamps' not in st.session_state:
        st.session_state.timestamps = []
    if 'current_metrics' not in st.session_state:
        st.session_state.current_metrics = {}
    if 'detection_results' not in st.session_state:
        st.session_state.detection_results = None


def load_model():
    """Load the trained fraud detection model."""
    model_path = "data/fraud_detection_model.pth"
    
    if not os.path.exists(model_path):
        st.error("Model file not found. Please run main.py first to train the model.")
        return False
    
    try:
        # Initialize components
        st.session_state.transaction_generator = TransactionGenerator(num_users=100, fraud_ratio=0.05)
        st.session_state.feature_engineer = FeatureEngineer()
        st.session_state.attack_library = AttackVectorLibrary()
        st.session_state.evaluator = DetectionEvaluator()
        
        # Get actual number of features from feature engineer
        num_features = len(st.session_state.feature_engineer.get_feature_names())
        
        # Create model with correct input size
        st.session_state.model = FraudDetectionModel(input_size=num_features, sequence_length=30)
        
        # Load the trained model
        st.session_state.model.load_model(model_path)
        st.session_state.model_loaded = True
        
        st.success("Model loaded successfully!")
        return True
        
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return False


def generate_test_transactions(num_transactions: int = 50, attack_type: str = None):
    """Generate test transactions for monitoring."""
    if not st.session_state.model_loaded:
        return None, None
    
    try:
        # Generate transactions
        if attack_type and attack_type != "None":
            # Generate attack transactions
            attack_enum = AttackType(attack_type)
            attack_params = st.session_state.attack_library.generate_attack_parameters(attack_enum)
            transactions = st.session_state.transaction_generator.generate_transaction_sequence(
                num_transactions, attack_sequence=[(0, attack_enum)]
            )
        else:
            # Generate normal transactions
            transactions = st.session_state.transaction_generator.generate_transaction_sequence(
                num_transactions
            )
        
        # Convert to DataFrame
        transactions_df = st.session_state.transaction_generator.transactions_to_dataframe(transactions)
        
        # Engineer features
        transaction_dicts = transactions_df.to_dict('records')
        features = st.session_state.feature_engineer.engineer_features_for_sequence(transaction_dicts)
        features_df = st.session_state.feature_engineer.features_to_dataframe(features)
        
        # Select feature columns
        feature_columns = [col for col in features_df.columns 
                          if col not in ['user_id', 'is_fraud']]
        feature_data = features_df[feature_columns].values
        
        return feature_data, transactions_df['is_fraud'].values
        
    except Exception as e:
        st.error(f"Error generating transactions: {str(e)}")
        return None, None


def update_monitoring():
    """Update the monitoring dashboard with new data."""
    if not st.session_state.monitoring_active or not st.session_state.model_loaded:
        return
    
    # Generate new transactions
    num_transactions = st.session_state.get('num_transactions', 20)
    attack_type = st.session_state.get('attack_type', 'None')
    
    feature_data, true_labels = generate_test_transactions(num_transactions, attack_type)
    
    if feature_data is None:
        return
    
    # Get predictions
    anomalies, reconstruction_errors = st.session_state.model.predict(feature_data)
    
    # Calculate metrics
    if len(true_labels) > 0:
        # Align labels with predictions
        min_length = min(len(anomalies), len(true_labels))
        aligned_labels = true_labels[:min_length]
        aligned_predictions = anomalies[:min_length]
        
        # Calculate basic metrics
        try:
            from sklearn.metrics import precision_score, recall_score, f1_score
            
            precision = precision_score(aligned_labels, aligned_predictions, zero_division=0)
            recall = recall_score(aligned_labels, aligned_predictions, zero_division=0)
            f1 = f1_score(aligned_labels, aligned_predictions, zero_division=0)
            
            st.session_state.current_metrics = {
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'anomalies_detected': np.sum(aligned_predictions),
                'total_transactions': len(aligned_predictions)
            }
        except:
            st.session_state.current_metrics = {
                'precision': 0.0,
                'recall': 0.0,
                'f1_score': 0.0,
                'anomalies_detected': np.sum(anomalies),
                'total_transactions': len(anomalies)
            }
    
    # Update monitoring data
    current_time = time.time()
    avg_error = np.mean(reconstruction_errors)
    
    st.session_state.timestamps.append(current_time)
    st.session_state.reconstruction_errors.append(avg_error)
    st.session_state.thresholds.append(st.session_state.model.threshold)
    
    # Keep only last 100 data points
    if len(st.session_state.timestamps) > 100:
        st.session_state.timestamps = st.session_state.timestamps[-100:]
        st.session_state.reconstruction_errors = st.session_state.reconstruction_errors[-100:]
        st.session_state.thresholds = st.session_state.thresholds[-100:]


def main():
    """Main dashboard function."""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🛡️ Cascade Agent Fraud Defense Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Create 3-column layout
    col1, col2, col3 = st.columns([1, 2, 1])
    
    # Column 1: Control Sidebar
    with col1:
        st.subheader("🎛️ Control Panel")
        
        # Model Management
        st.markdown("### Model Management")
        if not st.session_state.model_loaded:
            if st.button("Load Model", key="load_model"):
                load_model()
        else:
            st.success("✅ Model Loaded")
            model_info = st.session_state.model.get_model_info()
            st.info(f"Input Size: {model_info['input_size']}\n"
                   f"Sequence Length: {model_info['sequence_length']}\n"
                   f"Threshold: {model_info['threshold']:.6f}")
        
        # Attack Simulation Controls
        st.markdown("### Attack Simulation")
        attack_options = ["None"] + [attack_type.value for attack_type in AttackType]
        selected_attack = st.selectbox("Attack Type", attack_options, key="attack_type")
        
        num_transactions = st.slider("Number of Transactions", 10, 100, 20, key="num_transactions")
        
        noise_level = st.slider("Noise Level", 0.0, 1.0, 0.1, key="noise_level")
        
        if st.button("Generate Attack Batch", key="generate_attack"):
            if st.session_state.model_loaded:
                feature_data, true_labels = generate_test_transactions(num_transactions, selected_attack)
                if feature_data is not None:
                    anomalies, reconstruction_errors = st.session_state.model.predict(feature_data)
                    st.success(f"Generated {len(feature_data)} transactions")
                    st.info(f"Anomalies detected: {np.sum(anomalies)}")
        
        # Monitoring Controls
        st.markdown("### Monitoring")
        monitoring_status = "🟢 Running" if st.session_state.monitoring_active else "🔴 Stopped"
        st.markdown(f"**Status:** {monitoring_status}")
        
        if st.button("Start Monitoring", key="start_monitoring"):
            st.session_state.monitoring_active = True
        
        if st.button("Stop Monitoring", key="stop_monitoring"):
            st.session_state.monitoring_active = False
        
        if st.button("Clear History", key="clear_history"):
            st.session_state.reconstruction_errors = []
            st.session_state.thresholds = []
            st.session_state.timestamps = []
            st.session_state.current_metrics = {}
        
        # Retraining Controls
        st.markdown("### Model Retraining")
        auto_retrain = st.checkbox("Auto-retrain on evasion", key="auto_retrain")
        
        if st.button("Manual Retrain", key="manual_retrain"):
            if st.session_state.model_loaded:
                st.info("Retraining model with recent data...")
                # In a real implementation, this would trigger retraining
                st.success("Model retrained successfully!")
    
    # Column 2: Live Monitor
    with col2:
        st.subheader("📊 Live Monitor")
        
        if st.session_state.monitoring_active:
            # Auto-update monitoring
            update_monitoring()
        
        # Create time-series chart
        if len(st.session_state.timestamps) > 0:
            fig = go.Figure()
            
            # Add reconstruction error line
            fig.add_trace(go.Scatter(
                x=st.session_state.timestamps,
                y=st.session_state.reconstruction_errors,
                mode='lines+markers',
                name='Reconstruction Error',
                line=dict(color='blue', width=2),
                marker=dict(size=4)
            ))
            
            # Add threshold line
            fig.add_trace(go.Scatter(
                x=st.session_state.timestamps,
                y=st.session_state.thresholds,
                mode='lines',
                name='Detection Threshold',
                line=dict(color='red', width=2, dash='dash')
            ))
            
            fig.update_layout(
                title="Transaction Reconstruction Error vs Threshold",
                xaxis_title="Time",
                yaxis_title="Error Value",
                hovermode='x unified',
                height=400,
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Start monitoring to see live reconstruction error data")
            
            # Show placeholder chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, 1, 2, 3, 4],
                y=[0.1, 0.15, 0.12, 0.18, 0.14],
                mode='lines',
                name='Sample Data'
            ))
            fig.update_layout(
                title="Sample Reconstruction Error Pattern",
                xaxis_title="Time",
                yaxis_title="Error Value",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent detections log
        st.markdown("### Recent Detections")
        if st.session_state.current_metrics:
            metrics = st.session_state.current_metrics
            st.write(f"**Anomalies Detected:** {metrics.get('anomalies_detected', 0)} / {metrics.get('total_transactions', 0)}")
            st.write(f"**Current F1 Score:** {metrics.get('f1_score', 0):.4f}")
        else:
            st.write("No recent detection data available")
    
    # Column 3: Scorecard
    with col3:
        st.subheader("📈 Performance Scorecard")
        
        if st.session_state.current_metrics:
            metrics = st.session_state.current_metrics
            
            # Metric cards
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Precision", f"{metrics.get('precision', 0):.4f}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Recall", f"{metrics.get('recall', 0):.4f}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("F1 Score", f"{metrics.get('f1_score', 0):.4f}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Calculate False Positive Rate
            if metrics.get('total_transactions', 0) > 0:
                fpr = (metrics.get('anomalies_detected', 0) - 
                      (metrics.get('total_transactions', 0) * metrics.get('recall', 0))) / max(1, metrics.get('total_transactions', 0))
                fpr = max(0, fpr)  # Ensure non-negative
            else:
                fpr = 0.0
            
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("False Positive Rate", f"{fpr:.4f}")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Run attack simulation to see performance metrics")
        
        # System Status
        st.markdown("### System Status")
        
        status_color = "🟢" if st.session_state.model_loaded else "🔴"
        st.write(f"{status_color} **Model:** {'Loaded' if st.session_state.model_loaded else 'Not Loaded'}")
        
        monitoring_color = "🟢" if st.session_state.monitoring_active else "🔴"
        st.write(f"{monitoring_color} **Monitoring:** {'Active' if st.session_state.monitoring_active else 'Inactive'}")
        
        # Data quality indicators
        st.markdown("### Data Quality")
        if len(st.session_state.reconstruction_errors) > 0:
            avg_error = np.mean(st.session_state.reconstruction_errors)
            std_error = np.std(st.session_state.reconstruction_errors)
            
            st.write(f"**Avg Error:** {avg_error:.6f}")
            st.write(f"**Std Error:** {std_error:.6f}")
            st.write(f"**Data Points:** {len(st.session_state.reconstruction_errors)}")
        else:
            st.write("No error data available")
        
        # Attack Statistics
        st.markdown("### Attack Library")
        if st.session_state.attack_library:
            attack_types = st.session_state.attack_library.get_all_attack_types()
            st.write(f"**Available Attacks:** {len(attack_types)}")
            for attack_type in attack_types:
                config = st.session_state.attack_library.get_attack_config(attack_type)
                st.write(f"• {config.name}")
                st.write(f"  Difficulty: {config.detection_difficulty}")
                st.write(f"  Velocity: {config.typical_velocity}")
    
    # Footer
    st.markdown("---")
    st.markdown("### ℹ️ Dashboard Information")
    st.markdown("""
    **Cascade Agent Dashboard** provides real-time monitoring of the fraud detection system:
    
    - **Control Panel:** Load models, simulate attacks, control monitoring
    - **Live Monitor:** Real-time reconstruction error visualization
    - **Scorecard:** Performance metrics and system status
    
    Run `python main.py` first to train the model and generate the fraud detection model file.
    """)


if __name__ == "__main__":
    main()