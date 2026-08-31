"""
Flask Web Application for Cascade Agent Fraud Defense System
Premium dynamic dashboard with API endpoints for real-time fraud detection.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import torch
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
import time
import traceback

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from identify.attack_vectors import AttackVectorLibrary, AttackType
from generate.transaction_generator import TransactionGenerator
from generate.feature_engineering import FeatureEngineer
from defend.autoencoder import FraudDetectionModel
from defend.evaluator import DetectionEvaluator

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
CORS(app)

# Global state
state = {
    'model': None,
    'model_loaded': False,
    'attack_library': AttackVectorLibrary(),
    'transaction_generator': None,
    'feature_engineer': None,
    'evaluator': DetectionEvaluator(),
    'monitoring_data': {
        'timestamps': [],
        'reconstruction_errors': [],
        'thresholds': [],
        'anomaly_counts': [],
        'total_counts': []
    },
    'iteration_history': [],
    'current_metrics': {}
}


def _to_jsonable(value):
    """Recursively convert NumPy scalars/arrays to native JSON-safe values."""
    if isinstance(value, dict):
        return {str(k): _to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_jsonable(v) for v in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.generic,)):
        return value.item()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _load_model_from_path(model_path):
    """Load model, reading input_size from the checkpoint to avoid mismatches."""
    checkpoint = torch.load(model_path, map_location='cpu', weights_only=False)
    input_size = checkpoint['input_size']
    sequence_length = checkpoint.get('sequence_length', 30)
    
    model = FraudDetectionModel(input_size=input_size, sequence_length=sequence_length)
    model.load_model(model_path)
    return model


def initialize_components():
    """Initialize all system components."""
    try:
        state['feature_engineer'] = FeatureEngineer()
        state['transaction_generator'] = TransactionGenerator(num_users=100, fraud_ratio=0.05)
        
        # Try to load pre-trained model
        model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                                   'data', 'fraud_detection_model.pth')
        
        if os.path.exists(model_path):
            state['model'] = _load_model_from_path(model_path)
            state['model_loaded'] = True
            print(f"Model loaded from {model_path} (input_size={state['model'].input_size})")
        else:
            print("No pre-trained model found. Train with main.py first.")
            
    except Exception as e:
        print(f"Error initializing components: {e}")
        traceback.print_exc()


# ─── Routes ──────────────────────────────────────────

@app.route('/')
def index():
    """Serve the main dashboard page."""
    return render_template('index.html')


@app.route('/static/images/<path:filename>')
def serve_image(filename):
    """Serve static images."""
    return send_from_directory(os.path.join(app.static_folder, 'images'), filename)


# ─── API Endpoints ───────────────────────────────────

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status."""
    payload = {
        'model_loaded': state['model_loaded'],
        'model_info': state['model'].get_model_info() if state['model_loaded'] else None,
        'attack_count': len(list(AttackType)),
        'monitoring_points': len(state['monitoring_data']['timestamps']),
        'iterations_completed': len(state['iteration_history'])
    }
    return jsonify(_to_jsonable(payload))


@app.route('/api/attack-vectors', methods=['GET'])
def get_attack_vectors():
    """Get all attack vector definitions."""
    library = state['attack_library']
    summaries = library.get_attack_summary()
    return jsonify({'attacks': summaries, 'total': len(summaries)})


@app.route('/api/attack-vectors/<attack_id>', methods=['GET'])
def get_attack_detail(attack_id):
    """Get detailed information about a specific attack vector."""
    library = state['attack_library']
    try:
        attack_type = AttackType(attack_id)
        config = library.get_attack_config(attack_type)
        params = library.generate_attack_parameters(attack_type)

        clean_params = _to_jsonable(params)

        payload = {
            'id': attack_id,
            'name': config.name,
            'description': config.description,
            'detection_difficulty': config.detection_difficulty,
            'typical_velocity': config.typical_velocity,
            'channel': config.channel,
            'genai_element': config.genai_element,
            'real_world_impact': config.real_world_impact,
            'mitre_mapping': config.mitre_mapping,
            'sample_parameters': clean_params
        }
        return jsonify(_to_jsonable(payload))
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/generate', methods=['POST'])
def generate_transactions():
    """Generate synthetic transactions with optional attack injection."""
    if not state['model_loaded']:
        return jsonify({'error': 'Model not loaded. Run main.py first.'}), 400
    
    data = request.json or {}
    num_transactions = data.get('num_transactions', 50)
    attack_type_str = data.get('attack_type', None)
    
    try:
        generator = state['transaction_generator']
        feature_engineer = state['feature_engineer']
        
        if attack_type_str and attack_type_str != 'none':
            attack_enum = AttackType(attack_type_str)
            attack_sequence = [(i, attack_enum) for i in range(0, num_transactions, 3)]
            transactions = generator.generate_transaction_sequence(
                num_transactions, attack_sequence=attack_sequence
            )
        else:
            transactions = generator.generate_transaction_sequence(num_transactions)
        
        # Convert to DataFrame
        tx_df = generator.transactions_to_dataframe(transactions)
        
        # Engineer features
        tx_dicts = tx_df.to_dict('records')
        features = feature_engineer.engineer_features_for_sequence(tx_dicts)
        features_df = feature_engineer.features_to_dataframe(features)
        
        feature_cols = [c for c in features_df.columns if c not in ['user_id', 'is_fraud']]
        feature_data = features_df[feature_cols].values
        true_labels = tx_df['is_fraud'].values.astype(int)
        
        # Detect anomalies
        anomalies, recon_errors = state['model'].predict(feature_data)
        
        # Align lengths
        min_len = min(len(anomalies), len(true_labels))
        anomalies = anomalies[:min_len]
        recon_errors = recon_errors[:min_len]
        true_labels_aligned = true_labels[:min_len]
        
        # Calculate metrics
        from sklearn.metrics import precision_score, recall_score, f1_score
        precision = precision_score(true_labels_aligned, anomalies, zero_division=0)
        recall = recall_score(true_labels_aligned, anomalies, zero_division=0)
        f1 = f1_score(true_labels_aligned, anomalies, zero_division=0)
        
        # Update monitoring data
        current_time = time.time()
        state['monitoring_data']['timestamps'].append(current_time)
        state['monitoring_data']['reconstruction_errors'].append(float(np.mean(recon_errors)))
        state['monitoring_data']['thresholds'].append(float(state['model'].threshold))
        state['monitoring_data']['anomaly_counts'].append(int(np.sum(anomalies)))
        state['monitoring_data']['total_counts'].append(int(len(anomalies)))
        
        # Keep last 50 points
        for key in state['monitoring_data']:
            if len(state['monitoring_data'][key]) > 50:
                state['monitoring_data'][key] = state['monitoring_data'][key][-50:]
        
        # Build transaction list for display
        tx_list = []
        for i in range(min(min_len, 20)):
            tx_row = tx_df.iloc[i]
            
            # Map features to the UI format
            tx_features = []
            for col in feature_cols[:3]: # grab first 3 features for UI
                val = float(features_df.iloc[i][col])
                tx_features.append({
                    "name": col.replace('_', ' ').title(),
                    "impact": val,
                    "desc": "Autoencoder latent impact"
                })

            tx_list.append({
                'id': tx_row['transaction_id'][:12],
                'timestamp': str(tx_row['timestamp']) if 'timestamp' in tx_df.columns else f"{time.localtime().tm_hour}:{time.localtime().tm_min}:{time.localtime().tm_sec}",
                'amount': round(float(tx_row['amount']), 2),
                'currency': "USD",
                'user': tx_row['user_id'] if 'user_id' in tx_df.columns else "unknown",
                'cardLast4': str(np.random.randint(1000, 9999)),
                'cardBrand': "VISA" if np.random.random() > 0.5 else "MASTERCARD",
                'ipGeo': "Tor Exit / Proxy Node" if bool(anomalies[i]) else "San Francisco, CA (US)",
                'anomalyScore': round(float(recon_errors[i]), 6),
                'attackVector': tx_row['attack_type'] if 'attack_type' in tx_df.columns else None,
                'features': tx_features
            })
        
        state['current_metrics'] = {
            'precision': round(float(precision), 4),
            'recall': round(float(recall), 4),
            'f1_score': round(float(f1), 4),
            'anomalies_detected': int(np.sum(anomalies)),
            'total_transactions': int(len(anomalies)),
            'avg_recon_error': round(float(np.mean(recon_errors)), 6),
            'threshold': round(float(state['model'].threshold), 6),
            'fraud_count': int(np.sum(true_labels_aligned)),
            'false_positives': int(np.sum((anomalies == 1) & (true_labels_aligned == 0))),
            'false_negatives': int(np.sum((anomalies == 0) & (true_labels_aligned == 1)))
        }
        
        payload = {
            'metrics': state['current_metrics'],
            'transactions': tx_list,
            'monitoring': state['monitoring_data'],
            'recon_errors': [round(float(e), 6) for e in recon_errors[:50].tolist()],
            'labels': true_labels_aligned[:50].tolist()
        }
        return jsonify(_to_jsonable(payload))
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/run-iteration', methods=['POST'])
def run_iteration():
    """Run a closed-loop iteration (generate → detect → identify evasions → fine-tune)."""
    if not state['model_loaded']:
        return jsonify({'error': 'Model not loaded.'}), 400
    
    try:
        model = state['model']
        evaluator = state['evaluator']
        
        # Phase 1: Generate attack data
        num_samples = 500
        features = np.random.randn(num_samples, model.input_size)
        features[:, 0] = np.random.exponential(1, num_samples)
        features[:, 1] = np.random.uniform(0, 24, num_samples)
        
        fraud_ratio = 0.3
        labels = np.random.choice([0, 1], size=num_samples, p=[1-fraud_ratio, fraud_ratio])
        fraud_idx = labels == 1
        features[fraud_idx, 0] *= 3
        features[fraud_idx, 3:6] += np.random.randn(np.sum(fraud_idx), 3) * 2
        
        # Phase 2: Evaluate detection
        eval_result = evaluator.evaluate_detection(model, features, labels)
        metrics_before = eval_result['metrics']
        
        # Phase 3: Get evasion samples
        evasion_indices = evaluator.get_evasion_samples(eval_result)
        
        # Phase 4: Fine-tune on evasion samples
        if len(evasion_indices) > 0:
            evasive_samples = features[evasion_indices]
            model.fine_tune(evasive_samples, epochs=10, learning_rate=0.0001)
            normal_data = features[labels == 0]
            model.set_threshold(normal_data, percentile=93)
        
        # Re-evaluate after fine-tuning
        eval_result_after = evaluator.evaluate_detection(model, features, labels)
        metrics_after = eval_result_after['metrics']
        
        iteration_result = {
            'iteration': len(state['iteration_history']) + 1,
            'timestamp': time.time(),
            'metrics_before': {k: round(float(v), 4) if isinstance(v, (float, np.floating)) else int(v) 
                              for k, v in metrics_before.items()},
            'metrics_after': {k: round(float(v), 4) if isinstance(v, (float, np.floating)) else int(v) 
                             for k, v in metrics_after.items()},
            'evasion_count': len(evasion_indices),
            'total_samples': num_samples,
            'fraud_count': int(np.sum(labels))
        }
        
        state['iteration_history'].append(iteration_result)
        
        return jsonify(_to_jsonable(iteration_result))
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/iterations', methods=['GET'])
def get_iterations():
    """Get iteration history."""
    payload = {
        'iterations': state['iteration_history'],
        'total': len(state['iteration_history'])
    }
    return jsonify(_to_jsonable(payload))


@app.route('/api/monitoring', methods=['GET'])
def get_monitoring():
    """Get monitoring data."""
    return jsonify(_to_jsonable(state['monitoring_data']))


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get current metrics."""
    return jsonify(_to_jsonable(state['current_metrics']))


@app.route('/api/load-model', methods=['POST'])
def load_model():
    """Load or reload the fraud detection model."""
    try:
        model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                   'data', 'fraud_detection_model.pth')
        
        if not os.path.exists(model_path):
            return jsonify({'error': 'Model file not found. Run main.py first.'}), 404
        
        state['feature_engineer'] = FeatureEngineer()
        state['model'] = _load_model_from_path(model_path)
        state['model_loaded'] = True
        state['transaction_generator'] = TransactionGenerator(num_users=100, fraud_ratio=0.05)
        
        payload = {
            'success': True,
            'model_info': state['model'].get_model_info()
        }
        return jsonify(_to_jsonable(payload))
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ─── Startup ─────────────────────────────────────────

initialize_components()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("CASCADE AGENT - FRAUD DEFENSE DASHBOARD")
    print("="*60)
    print("Open http://localhost:5000 in your browser")
    print("="*60 + "\n")
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)
