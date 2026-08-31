"""
Feature Engineering for Transaction Fraud Detection
Implements sophisticated temporal and spatial feature calculations for transaction sequences.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import radians, sin, cos, sqrt, asin


@dataclass
class TransactionFeatures:
    """Container for engineered transaction features."""
    user_id: str
    timestamp: float
    amount: float
    merchant_category_code: int
    device_id_change_flag: bool
    is_fraud: bool
    
    # Temporal features
    time_elapsed_between_transactions: float
    rolling_count_1h: int
    rolling_count_24h: int
    rolling_count_7d: int
    rolling_spend_1h: float
    rolling_spend_24h: float
    rolling_spend_7d: float
    
    # Spatial features
    latitude: float
    longitude: float
    geographic_distance_km: float
    geo_velocity_kmh: float
    
    # Additional features
    amount_deviation_from_user_mean: float
    merchant_diversity_score: float
    time_of_day: int
    day_of_week: int


class FeatureEngineer:
    """Engineers sophisticated features for fraud detection."""
    
    def __init__(self):
        self.user_transaction_history = {}  # Stores per-user transaction history
        self.user_spatial_history = {}  # Stores per-user location history
        self.global_transaction_timestamps = {}  # Global transaction timing
    
    def haversine_distance(self, lat1: float, lon1: float, 
                          lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on Earth.
        
        Args:
            lat1, lon1: Latitude and longitude of first point in degrees
            lat2, lon2: Latitude and longitude of second point in degrees
            
        Returns:
            Distance in kilometers
        """
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        
        # Radius of Earth in kilometers
        r = 6371
        return c * r
    
    def calculate_geo_velocity(self, distance_km: float, time_elapsed_seconds: float) -> float:
        """
        Calculate geographic velocity in km/h.
        
        Args:
            distance_km: Distance traveled in kilometers
            time_elapsed_seconds: Time elapsed in seconds
            
        Returns:
            Velocity in km/h
        """
        if time_elapsed_seconds <= 0:
            return 0.0
        time_hours = time_elapsed_seconds / 3600.0
        return distance_km / time_hours if time_hours > 0 else 0.0
    
    def calculate_rolling_metrics(self, user_id: str, current_timestamp: float, 
                                current_amount: float) -> Tuple[Dict[str, int], Dict[str, float]]:
        """
        Calculate rolling count and spend metrics over different time windows.
        
        Args:
            user_id: User identifier
            current_timestamp: Current transaction timestamp (Unix timestamp)
            current_amount: Current transaction amount
            
        Returns:
            Tuple of (rolling_counts, rolling_spends) dictionaries
        """
        if user_id not in self.user_transaction_history:
            self.user_transaction_history[user_id] = []
        
        history = self.user_transaction_history[user_id]
        
        # Define time windows in seconds
        windows = {
            '1h': 3600,
            '24h': 86400,
            '7d': 604800
        }
        
        rolling_counts = {}
        rolling_spends = {}
        
        for window_name, window_seconds in windows.items():
            window_start = current_timestamp - window_seconds
            
            # Count transactions in window
            count = sum(1 for ts, amt in history if ts >= window_start)
            rolling_counts[f'rolling_count_{window_name}'] = count
            
            # Sum amounts in window
            spend = sum(amt for ts, amt in history if ts >= window_start)
            rolling_spends[f'rolling_spend_{window_name}'] = spend
        
        return rolling_counts, rolling_spends
    
    def calculate_amount_deviation(self, user_id: str, current_amount: float) -> float:
        """
        Calculate deviation of current amount from user's historical mean.
        
        Args:
            user_id: User identifier
            current_amount: Current transaction amount
            
        Returns:
            Deviation as a ratio (current_amount / historical_mean)
        """
        if user_id not in self.user_transaction_history:
            return 1.0  # No history, no deviation
        
        history = self.user_transaction_history[user_id]
        if not history:
            return 1.0
        
        historical_amounts = [amt for ts, amt in history]
        historical_mean = np.mean(historical_amounts)
        
        if historical_mean == 0:
            return 1.0
        
        return current_amount / historical_mean
    
    def calculate_merchant_diversity(self, user_id: str, current_mcc: int) -> float:
        """
        Calculate merchant diversity score based on historical MCC distribution.
        
        Args:
            user_id: User identifier
            current_mcc: Current merchant category code
            
        Returns:
            Diversity score (0-1, higher = more diverse)
        """
        if user_id not in self.user_transaction_history:
            return 0.5  # No history, moderate diversity
        
        # In a real implementation, you'd track MCC history
        # For simplicity, return a moderate diversity score
        return 0.5
    
    def extract_temporal_features(self, timestamp: float) -> Tuple[int, int]:
        """
        Extract time-of-day and day-of-week features from timestamp.
        
        Args:
            timestamp: Unix timestamp
            
        Returns:
            Tuple of (hour_of_day, day_of_week)
        """
        dt = datetime.fromtimestamp(timestamp)
        return dt.hour, dt.weekday()
    
    def engineer_features(self, transaction: Dict, previous_transaction: Dict = None) -> TransactionFeatures:
        """
        Engineer comprehensive features for a single transaction.
        
        Args:
            transaction: Transaction dictionary with basic fields
            previous_transaction: Previous transaction for comparison (optional)
            
        Returns:
            TransactionFeatures object with all engineered features
        """
        user_id = transaction.get('user_id', 'unknown')
        timestamp = transaction.get('timestamp', 0)
        amount = transaction.get('amount', 0.0)
        merchant_category_code = transaction.get('merchant_category_code', 0)
        device_id_change_flag = transaction.get('device_id_change_flag', False)
        is_fraud = transaction.get('is_fraud', False)
        
        # Get or generate coordinates
        current_lat = transaction.get('latitude', 40.7128)
        current_lon = transaction.get('longitude', -74.0060)
        
        # Calculate temporal features
        if previous_transaction and previous_transaction.get('user_id') == user_id:
            prev_timestamp = previous_transaction.get('timestamp', 0)
            time_elapsed = timestamp - prev_timestamp
        else:
            time_elapsed = 0.0
        
        # Calculate rolling metrics
        rolling_counts, rolling_spends = self.calculate_rolling_metrics(
            user_id, timestamp, amount
        )
        
        # Calculate spatial features
        if previous_transaction and previous_transaction.get('user_id') == user_id:
            prev_lat = previous_transaction.get('latitude', current_lat)
            prev_lon = previous_transaction.get('longitude', current_lon)
            geo_distance = self.haversine_distance(prev_lat, prev_lon, current_lat, current_lon)
            geo_velocity = self.calculate_geo_velocity(geo_distance, time_elapsed)
        else:
            geo_distance = 0.0
            geo_velocity = 0.0
        
        # Calculate additional features
        amount_deviation = self.calculate_amount_deviation(user_id, amount)
        merchant_diversity = self.calculate_merchant_diversity(user_id, merchant_category_code)
        time_of_day, day_of_week = self.extract_temporal_features(timestamp)
        
        # Update user history
        if user_id not in self.user_transaction_history:
            self.user_transaction_history[user_id] = []
        self.user_transaction_history[user_id].append((timestamp, amount))
        
        return TransactionFeatures(
            user_id=user_id,
            timestamp=timestamp,
            amount=amount,
            merchant_category_code=merchant_category_code,
            device_id_change_flag=device_id_change_flag,
            is_fraud=is_fraud,
            time_elapsed_between_transactions=time_elapsed,
            rolling_count_1h=rolling_counts.get('rolling_count_1h', 0),
            rolling_count_24h=rolling_counts.get('rolling_count_24h', 0),
            rolling_count_7d=rolling_counts.get('rolling_count_7d', 0),
            rolling_spend_1h=rolling_spends.get('rolling_spend_1h', 0.0),
            rolling_spend_24h=rolling_spends.get('rolling_spend_24h', 0.0),
            rolling_spend_7d=rolling_spends.get('rolling_spend_7d', 0.0),
            latitude=current_lat,
            longitude=current_lon,
            geographic_distance_km=geo_distance,
            geo_velocity_kmh=geo_velocity,
            amount_deviation_from_user_mean=amount_deviation,
            merchant_diversity_score=merchant_diversity,
            time_of_day=time_of_day,
            day_of_week=day_of_week
        )
    
    def engineer_features_for_sequence(self, transactions: List[Dict]) -> List[TransactionFeatures]:
        """
        Engineer features for a sequence of transactions.
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of TransactionFeatures objects
        """
        features = []
        previous_transaction = None
        
        # Sort transactions by timestamp
        sorted_transactions = sorted(transactions, key=lambda x: x.get('timestamp', 0))
        
        for transaction in sorted_transactions:
            feature = self.engineer_features(transaction, previous_transaction)
            features.append(feature)
            previous_transaction = transaction
        
        return features
    
    def features_to_dataframe(self, features: List[TransactionFeatures]) -> pd.DataFrame:
        """
        Convert TransactionFeatures objects to pandas DataFrame.
        
        Args:
            features: List of TransactionFeatures objects
            
        Returns:
            pandas DataFrame with feature columns
        """
        data = []
        for feature in features:
            data.append({
                'user_id': feature.user_id,
                'timestamp': feature.timestamp,
                'amount': feature.amount,
                'merchant_category_code': feature.merchant_category_code,
                'device_id_change_flag': int(feature.device_id_change_flag),
                'is_fraud': int(feature.is_fraud),
                'time_elapsed_between_transactions': feature.time_elapsed_between_transactions,
                'rolling_count_1h': feature.rolling_count_1h,
                'rolling_count_24h': feature.rolling_count_24h,
                'rolling_count_7d': feature.rolling_count_7d,
                'rolling_spend_1h': feature.rolling_spend_1h,
                'rolling_spend_24h': feature.rolling_spend_24h,
                'rolling_spend_7d': feature.rolling_spend_7d,
                'latitude': feature.latitude,
                'longitude': feature.longitude,
                'geographic_distance_km': feature.geographic_distance_km,
                'geo_velocity_kmh': feature.geo_velocity_kmh,
                'amount_deviation_from_user_mean': feature.amount_deviation_from_user_mean,
                'merchant_diversity_score': feature.merchant_diversity_score,
                'time_of_day': feature.time_of_day,
                'day_of_week': feature.day_of_week
            })
        
        return pd.DataFrame(data)
    
    def get_feature_names(self) -> List[str]:
        """Get list of feature names for model training."""
        # Define the feature names directly based on TransactionFeatures structure
        feature_names = [
            'timestamp',
            'amount',
            'merchant_category_code',
            'device_id_change_flag',
            'time_elapsed_between_transactions',
            'rolling_count_1h',
            'rolling_count_24h',
            'rolling_count_7d',
            'rolling_spend_1h',
            'rolling_spend_24h',
            'rolling_spend_7d',
            'latitude',
            'longitude',
            'geographic_distance_km',
            'geo_velocity_kmh',
            'amount_deviation_from_user_mean',
            'merchant_diversity_score',
            'time_of_day',
            'day_of_week'
        ]
        
        return feature_names