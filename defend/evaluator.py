"""
Evaluator for Fraud Detection Model
Handles detection logic, metrics calculation, and model evaluation.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score
import matplotlib.pyplot as plt
import seaborn as sns


class DetectionEvaluator:
    """
    Evaluator for fraud detection model performance.
    Calculates metrics and provides analysis of detection results.
    """
    
    def __init__(self):
        """Initialize the evaluator."""
        self.detection_history = []
        self.metrics_history = []
    
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray, 
                          reconstruction_errors: np.ndarray) -> Dict[str, float]:
        """
        Calculate comprehensive detection metrics.
        
        Args:
            y_true: True labels (0 = normal, 1 = fraud)
            y_pred: Predicted labels (0 = normal, 1 = fraud)
            reconstruction_errors: Reconstruction error values
            
        Returns:
            Dictionary of metric names and values
        """
        # Basic metrics
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        # Confusion matrix components
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        
        # Additional metrics
        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0
        false_negative_rate = fn / (fn + tp) if (fn + tp) > 0 else 0
        true_negative_rate = tn / (tn + fp) if (tn + fp) > 0 else 0
        
        # ROC AUC if we have varying thresholds
        try:
            auc = roc_auc_score(y_true, reconstruction_errors)
        except:
            auc = 0.5  # Default if calculation fails
        
        # Error statistics
        normal_errors = reconstruction_errors[y_true == 0]
        fraud_errors = reconstruction_errors[y_true == 1]
        
        avg_normal_error = np.mean(normal_errors) if len(normal_errors) > 0 else 0
        avg_fraud_error = np.mean(fraud_errors) if len(fraud_errors) > 0 else 0
        error_separation = avg_fraud_error - avg_normal_error
        
        metrics = {
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'true_positives': tp,
            'true_negatives': tn,
            'false_positives': fp,
            'false_negatives': fn,
            'false_positive_rate': false_positive_rate,
            'false_negative_rate': false_negative_rate,
            'true_negative_rate': true_negative_rate,
            'auc_score': auc,
            'avg_normal_error': avg_normal_error,
            'avg_fraud_error': avg_fraud_error,
            'error_separation': error_separation
        }
        
        return metrics
    
    def evaluate_detection(self, model, test_data: np.ndarray, 
                          true_labels: np.ndarray) -> Dict[str, any]:
        """
        Evaluate model detection performance on test data.
        
        Args:
            model: Trained fraud detection model
            test_data: Test data array
            true_labels: True labels for test data
            
        Returns:
            Dictionary containing predictions and metrics
        """
        # Get predictions
        anomalies, reconstruction_errors = model.predict(test_data)
        
        # Align predictions with original data length
        # Since sequence-based prediction produces fewer predictions
        sequence_length = model.sequence_length
        if len(anomalies) < len(true_labels):
            # Pad predictions to match original length
            padding_length = len(true_labels) - len(anomalies)
            padded_anomalies = np.pad(anomalies, (padding_length, 0), 'constant')
            padded_errors = np.pad(reconstruction_errors, (padding_length, 0), 'constant')
            
            y_pred = padded_anomalies
            final_errors = padded_errors
        else:
            y_pred = anomalies[:len(true_labels)]
            final_errors = reconstruction_errors[:len(true_labels)]
        
        # Calculate metrics
        metrics = self.calculate_metrics(true_labels, y_pred, final_errors)
        
        # Store evaluation results
        evaluation_result = {
            'predictions': y_pred,
            'reconstruction_errors': final_errors,
            'true_labels': true_labels,
            'metrics': metrics
        }
        
        self.detection_history.append(evaluation_result)
        self.metrics_history.append(metrics)
        
        return evaluation_result
    
    def optimize_threshold(self, model, validation_data: np.ndarray, 
                          validation_labels: np.ndarray, 
                          percentile_range: Tuple[int, int] = (90, 99)) -> float:
        """
        Optimize the detection threshold for maximum F1 score.
        
        Args:
            model: Trained fraud detection model
            validation_data: Validation data array
            validation_labels: True labels for validation data
            percentile_range: Range of percentiles to test
            
        Returns:
            Optimal threshold value
        """
        best_f1 = 0
        best_threshold = 0
        best_percentile = 95
        
        # Calculate reconstruction errors
        reconstruction_errors = model.calculate_reconstruction_error(validation_data)
        
        # Align with labels
        sequence_length = model.sequence_length
        if len(reconstruction_errors) < len(validation_labels):
            padding_length = len(validation_labels) - len(reconstruction_errors)
            reconstruction_errors = np.pad(reconstruction_errors, (padding_length, 0), 'constant')
        else:
            reconstruction_errors = reconstruction_errors[:len(validation_labels)]
        
        # Test different percentiles
        for percentile in range(percentile_range[0], percentile_range[1] + 1):
            threshold = np.percentile(reconstruction_errors, percentile)
            predictions = reconstruction_errors > threshold
            
            try:
                f1 = f1_score(validation_labels, predictions, zero_division=0)
                if f1 > best_f1:
                    best_f1 = f1
                    best_threshold = threshold
                    best_percentile = percentile
            except:
                continue
        
        # Update model threshold
        model.threshold = best_threshold
        model.threshold_percentile = best_percentile
        
        print(f"Optimal threshold: {best_threshold:.6f} (percentile: {best_percentile})")
        print(f"Best F1 score: {best_f1:.4f}")
        
        return best_threshold
    
    def get_performance_summary(self) -> pd.DataFrame:
        """
        Get a summary of performance metrics across all evaluations.
        
        Returns:
            DataFrame with metrics summary
        """
        if not self.metrics_history:
            return pd.DataFrame()
        
        summary_data = []
        for i, metrics in enumerate(self.metrics_history):
            row = {'evaluation_id': i}
            row.update(metrics)
            summary_data.append(row)
        
        return pd.DataFrame(summary_data)
    
    def analyze_false_negatives(self, evaluation_result: Dict) -> Dict[str, any]:
        """
        Analyze false negative cases (missed fraud).
        
        Args:
            evaluation_result: Result from evaluate_detection
            
        Returns:
            Analysis of false negative patterns
        """
        predictions = evaluation_result['predictions']
        true_labels = evaluation_result['true_labels']
        reconstruction_errors = evaluation_result['reconstruction_errors']
        
        # Find false negatives
        false_negatives = (predictions == 0) & (true_labels == 1)
        fn_indices = np.where(false_negatives)[0]
        
        if len(fn_indices) == 0:
            return {'count': 0, 'analysis': 'No false negatives found'}
        
        # Analyze false negative characteristics
        fn_errors = reconstruction_errors[fn_indices]
        
        # Calculate percentile rank of each FN error within overall distribution
        all_errors_sorted = np.sort(reconstruction_errors)
        fn_percentile_ranks = [
            np.searchsorted(all_errors_sorted, err) / len(all_errors_sorted) * 100
            for err in fn_errors
        ]
        
        analysis = {
            'count': len(fn_indices),
            'indices': fn_indices.tolist(),
            'mean_error': float(np.mean(fn_errors)),
            'max_error': float(np.max(fn_errors)),
            'min_error': float(np.min(fn_errors)),
            'std_error': float(np.std(fn_errors)),
            'median_percentile_rank': float(np.median(fn_percentile_ranks)) if fn_percentile_ranks else 0.0,
        }
        
        return analysis
    
    def analyze_false_positives(self, evaluation_result: Dict) -> Dict[str, any]:
        """
        Analyze false positive cases (false alarms).
        
        Args:
            evaluation_result: Result from evaluate_detection
            
        Returns:
            Analysis of false positive patterns
        """
        predictions = evaluation_result['predictions']
        true_labels = evaluation_result['true_labels']
        reconstruction_errors = evaluation_result['reconstruction_errors']
        
        # Find false positives
        false_positives = (predictions == 1) & (true_labels == 0)
        fp_indices = np.where(false_positives)[0]
        
        if len(fp_indices) == 0:
            return {'count': 0, 'analysis': 'No false positives found'}
        
        # Analyze false positive characteristics
        fp_errors = reconstruction_errors[fp_indices]
        analysis = {
            'count': len(fp_indices),
            'indices': fp_indices.tolist(),
            'mean_error': np.mean(fp_errors),
            'max_error': np.max(fp_errors),
            'min_error': np.min(fp_errors),
            'std_error': np.std(fp_errors)
        }
        
        return analysis
    
    def generate_detection_report(self, evaluation_result: Dict) -> str:
        """
        Generate a human-readable detection report.
        
        Args:
            evaluation_result: Result from evaluate_detection
            
        Returns:
            Formatted report string
        """
        metrics = evaluation_result['metrics']
        
        report = f"""
FRAUD DETECTION PERFORMANCE REPORT
===================================

BASIC METRICS:
- Precision: {metrics['precision']:.4f}
- Recall: {metrics['recall']:.4f}
- F1 Score: {metrics['f1_score']:.4f}
- AUC Score: {metrics['auc_score']:.4f}

CONFUSION MATRIX:
- True Positives: {metrics['true_positives']}
- True Negatives: {metrics['true_negatives']}
- False Positives: {metrics['false_positives']}
- False Negatives: {metrics['false_negatives']}

ERROR RATES:
- False Positive Rate: {metrics['false_positive_rate']:.4f}
- False Negative Rate: {metrics['false_negative_rate']:.4f}
- True Negative Rate: {metrics['true_negative_rate']:.4f}

RECONSTRUCTION ERROR ANALYSIS:
- Average Normal Error: {metrics['avg_normal_error']:.6f}
- Average Fraud Error: {metrics['avg_fraud_error']:.6f}
- Error Separation: {metrics['error_separation']:.6f}
"""
        return report
    
    def plot_reconstruction_errors(self, evaluation_result: Dict, save_path: Optional[str] = None):
        """
        Plot reconstruction error distribution.
        
        Args:
            evaluation_result: Result from evaluate_detection
            save_path: Optional path to save the plot
        """
        true_labels = evaluation_result['true_labels']
        reconstruction_errors = evaluation_result['reconstruction_errors']
        
        normal_errors = reconstruction_errors[true_labels == 0]
        fraud_errors = reconstruction_errors[true_labels == 1]
        
        plt.figure(figsize=(10, 6))
        plt.hist(normal_errors, bins=50, alpha=0.5, label='Normal', color='blue')
        plt.hist(fraud_errors, bins=50, alpha=0.5, label='Fraud', color='red')
        plt.xlabel('Reconstruction Error')
        plt.ylabel('Frequency')
        plt.title('Reconstruction Error Distribution')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path)
            print(f"Plot saved to {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_confusion_matrix(self, evaluation_result: Dict, save_path: Optional[str] = None):
        """
        Plot confusion matrix.
        
        Args:
            evaluation_result: Result from evaluate_detection
            save_path: Optional path to save the plot
        """
        predictions = evaluation_result['predictions']
        true_labels = evaluation_result['true_labels']
        
        cm = confusion_matrix(true_labels, predictions)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Normal', 'Fraud'],
                   yticklabels=['Normal', 'Fraud'])
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.title('Confusion Matrix')
        
        if save_path:
            plt.savefig(save_path)
            print(f"Plot saved to {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def get_evasion_samples(self, evaluation_result: Dict) -> np.ndarray:
        """
        Get samples that evaded detection (false negatives).
        
        Args:
            evaluation_result: Result from evaluate_detection
            
        Returns:
            Indices of evasive samples
        """
        predictions = evaluation_result['predictions']
        true_labels = evaluation_result['true_labels']
        
        # False negatives: predicted as normal but actually fraud
        evasion_samples = (predictions == 0) & (true_labels == 1)
        
        return np.where(evasion_samples)[0]
    
    def reset_history(self):
        """Reset evaluation history."""
        self.detection_history = []
        self.metrics_history = []