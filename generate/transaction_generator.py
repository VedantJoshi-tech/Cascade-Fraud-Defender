"""
Synthetic Transaction Generator
Stateful, sequence-based generator simulating normal and adversarial transaction patterns.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import uuid

from identify.attack_vectors import AttackVectorLibrary, AttackType
from generate.feature_engineering import FeatureEngineer, TransactionFeatures


@dataclass
class Transaction:
    """Basic transaction structure."""
    transaction_id: str
    user_id: str
    timestamp: float
    amount: float
    merchant_category_code: int
    device_id: str
    latitude: float
    longitude: float
    is_fraud: bool
    attack_type: Optional[str] = None


class TransactionGenerator:
    """Stateful generator for synthetic transaction sequences."""
    
    def __init__(self, num_users: int = 1000, fraud_ratio: float = 0.05):
        """
        Initialize the transaction generator.
        
        Args:
            num_users: Number of unique users to simulate
            fraud_ratio: Ratio of fraudulent transactions in generated data
        """
        self.num_users = num_users
        self.fraud_ratio = fraud_ratio
        self.feature_engineer = FeatureEngineer()
        self.attack_library = AttackVectorLibrary()
        
        # Device inventory
        self.device_inventory = [f"device_{i}" for i in range(num_users * 2)]
        
        # Merchant category codes (common MCCs)
        self.merchant_categories = [
            5411,  # Grocery stores
            5812,  # Restaurants
            5541,  # Service stations
            5944,  # News dealers
            4121,  # Taxicabs
            4829,  # Money orders
            5999,  # Miscellaneous
            6011,  # Financial institutions
            7299,  # Personal services
            8011   # Doctors
        ]
        
        # Geographic regions for simulation
        self.geo_regions = {
            'north_america': {'lat_range': (25, 50), 'lon_range': (-125, -65)},
            'europe': {'lat_range': (35, 70), 'lon_range': (-10, 40)},
            'asia': {'lat_range': (10, 50), 'lon_range': (60, 150)},
            'south_america': {'lat_range': (-55, 15), 'lon_range': (-80, -35)}
        }
        
        # User profiles for realistic simulation (must be after geo_regions is defined)
        self.user_profiles = self._generate_user_profiles()
    
    def _generate_user_profiles(self) -> Dict[str, Dict]:
        """Generate realistic user profiles for simulation."""
        profiles = {}
        
        for i in range(self.num_users):
            user_id = f"user_{i}"
            
            # Assign user to a geographic region
            region = np.random.choice(list(self.geo_regions.keys()))
            region_config = self.geo_regions[region]
            
            profiles[user_id] = {
                'region': region,
                'base_latitude': np.random.uniform(*region_config['lat_range']),
                'base_longitude': np.random.uniform(*region_config['lon_range']),
                'preferred_mcc': np.random.choice(self.merchant_categories),
                'typical_amount_range': (np.random.uniform(10, 50), np.random.uniform(100, 500)),
                'transaction_frequency': np.random.randint(1, 10),  # Transactions per day
                'account_age_days': np.random.randint(30, 365),
                'is_high_risk': np.random.random() < 0.1  # 10% high-risk users
            }
        
        return profiles
    
    def _generate_timestamp(self, base_time: float, user_profile: Dict) -> float:
        """Generate realistic timestamp based on user behavior patterns."""
        # Add random time variation based on user's typical frequency
        daily_seconds = 86400
        frequency = user_profile['transaction_frequency']
        avg_interval = daily_seconds / frequency
        
        # Add randomness around the average interval
        interval = np.random.normal(avg_interval, avg_interval * 0.3)
        interval = max(60, interval)  # Minimum 1 minute between transactions
        
        return base_time + interval
    
    def _generate_amount(self, user_profile: Dict, is_fraud: bool = False) -> float:
        """Generate transaction amount based on user profile and fraud status."""
        if is_fraud:
            # Fraudulent transactions often have different amount patterns
            if np.random.random() < 0.3:
                # Some fraud uses high amounts
                return np.random.uniform(200, 2000)
            else:
                # Some fraud uses low amounts to avoid detection
                return np.random.uniform(1, 50)
        else:
            # Normal transactions follow user's typical pattern
            min_amount, max_amount = user_profile['typical_amount_range']
            return np.random.uniform(min_amount, max_amount)
    
    def _generate_location(self, user_profile: Dict, is_fraud: bool = False, 
                         previous_location: Optional[Tuple[float, float]] = None) -> Tuple[float, float]:
        """Generate geographic coordinates for transaction."""
        if is_fraud and np.random.random() < 0.4:
            # Fraud may involve unusual locations
            region = np.random.choice(list(self.geo_regions.keys()))
            region_config = self.geo_regions[region]
            lat = np.random.uniform(*region_config['lat_range'])
            lon = np.random.uniform(*region_config['lon_range'])
            return lat, lon
        else:
            # Normal transactions stay near user's base location
            if previous_location and np.random.random() < 0.7:
                # 70% chance to stay near previous location
                lat_variation = np.random.normal(0, 0.01)  # Small variation
                lon_variation = np.random.normal(0, 0.01)
                lat = previous_location[0] + lat_variation
                lon = previous_location[1] + lon_variation
            else:
                # Use base location with some variation
                lat = user_profile['base_latitude'] + np.random.normal(0, 0.05)
                lon = user_profile['base_longitude'] + np.random.normal(0, 0.05)
            
            return lat, lon
    
    def _generate_device_id(self, user_id: str, is_fraud: bool = False) -> str:
        """Generate device ID, potentially changing for fraud."""
        if is_fraud and np.random.random() < 0.3:
            # Fraud may involve device changes
            return f"device_{np.random.randint(0, len(self.device_inventory))}"
        else:
            # Normal users typically use consistent devices
            user_index = int(user_id.split('_')[1])
            return self.device_inventory[user_index % len(self.device_inventory)]
    
    def generate_normal_transaction(self, user_id: str, base_time: float, 
                                   previous_transaction: Optional[Transaction] = None) -> Transaction:
        """Generate a single normal transaction."""
        user_profile = self.user_profiles[user_id]
        
        timestamp = self._generate_timestamp(base_time, user_profile)
        amount = self._generate_amount(user_profile, is_fraud=False)
        mcc = user_profile['preferred_mcc'] if np.random.random() < 0.7 else np.random.choice(self.merchant_categories)
        
        prev_location = (previous_transaction.latitude, previous_transaction.longitude) if previous_transaction else None
        latitude, longitude = self._generate_location(user_profile, is_fraud=False, previous_location=prev_location)
        
        device_id = self._generate_device_id(user_id, is_fraud=False)
        
        return Transaction(
            transaction_id=str(uuid.uuid4()),
            user_id=user_id,
            timestamp=timestamp,
            amount=amount,
            merchant_category_code=mcc,
            device_id=device_id,
            latitude=latitude,
            longitude=longitude,
            is_fraud=False
        )
    
    def generate_fraud_transaction(self, user_id: str, base_time: float, 
                                   attack_type: AttackType,
                                   previous_transaction: Optional[Transaction] = None) -> Transaction:
        """Generate a single fraudulent transaction with specific attack characteristics."""
        user_profile = self.user_profiles[user_id]
        
        # Get attack-specific parameters
        attack_params = self.attack_library.generate_attack_parameters(attack_type)
        
        timestamp = self._generate_timestamp(base_time, user_profile)
        amount = self._generate_amount(user_profile, is_fraud=True)
        
        # Default location and MCC
        prev_location = (previous_transaction.latitude, previous_transaction.longitude) if previous_transaction else None
        latitude, longitude = self._generate_location(user_profile, is_fraud=True, previous_location=prev_location)
        mcc = np.random.choice(self.merchant_categories)
        
        # Apply attack-specific modifications
        if attack_type == AttackType.LLM_ORCHESTRATED_DRIP:
            # Micro-transaction amounts below monitoring thresholds
            amount = np.random.uniform(1.0, 15.0)
            mcc = np.random.choice([5411, 5812, 5944])  # Common everyday merchants
        
        elif attack_type == AttackType.ADAPTIVE_GEO_HOPPING:
            # Unusual location patterns - jump to random global location
            region = np.random.choice(list(self.geo_regions.keys()))
            region_config = self.geo_regions[region]
            latitude = np.random.uniform(*region_config['lat_range'])
            longitude = np.random.uniform(*region_config['lon_range'])
            amount = np.random.uniform(50, 500)
        
        elif attack_type == AttackType.SYNTHETIC_ACCOUNT_AGING:
            # Gradual build-up patterns, stay near home
            factor = attack_params.get('gradual_increase_factor', 1.1)
            if isinstance(factor, (int, float)):
                amount = amount * factor
            mcc = user_profile['preferred_mcc']
            latitude = user_profile['base_latitude']
            longitude = user_profile['base_longitude']
        
        elif attack_type == AttackType.DEEPFAKE_VOICE_AUTH:
            # High-value transactions authorized via voice
            amount = np.random.uniform(500, 5000)
            latitude = user_profile['base_latitude'] + np.random.normal(0, 0.01)
            longitude = user_profile['base_longitude'] + np.random.normal(0, 0.01)
        
        elif attack_type == AttackType.AI_MERCHANT_FRONTS:
            # Moderate amounts through fake merchant
            amount = np.random.uniform(30, 300)
            mcc = 5999  # Miscellaneous retail
        
        elif attack_type == AttackType.PROMPT_INJECTION_CHARGEBACK:
            # Normal-looking purchase amounts that will be chargebacked
            amount = np.random.uniform(100, 2000)
            mcc = np.random.choice([5411, 5812, 5944, 5999, 7299])
        
        elif attack_type == AttackType.BEHAVIORAL_BIOMETRIC_MIMICRY:
            # Transactions from mobile that mimic user behavior
            amount = np.random.uniform(200, 3000)
            latitude = user_profile['base_latitude'] + np.random.normal(0, 0.02)
            longitude = user_profile['base_longitude'] + np.random.normal(0, 0.02)
        
        elif attack_type == AttackType.MULTI_WALLET_LAYERING:
            # Small hops across wallets
            amount = np.random.uniform(50, 500)
            mcc = 6011  # Financial institutions / money transfer
        
        elif attack_type == AttackType.REALTIME_BIN_PROBING:
            # Tiny probe amounts
            amount = np.random.uniform(0.01, 1.00)
            mcc = np.random.choice([8398, 8661])  # Charities / nonprofits
        
        elif attack_type == AttackType.SYNTHETIC_IDENTITY_FUSION:
            # Normal-looking amounts during credit-building phase
            amount = np.random.uniform(20, 200)
            mcc = np.random.choice(self.merchant_categories)
        
        elif attack_type == AttackType.ADVERSARIAL_TX_PERTURBATION:
            # Amount is perturbed to look normal
            base_amount = np.random.uniform(30, 300)
            perturbation = np.random.uniform(0.95, 1.05)
            amount = base_amount * perturbation
            # Location perturbed to stay near normal
            latitude = user_profile['base_latitude'] + np.random.normal(0, 0.005)
            longitude = user_profile['base_longitude'] + np.random.normal(0, 0.005)
            mcc = user_profile['preferred_mcc']
        
        elif attack_type == AttackType.COLLUSION_NETWORK:
            # Small P2P-like amounts
            amount = np.random.uniform(20, 200)
            mcc = 6011  # Financial institutions / P2P
        
        device_id = self._generate_device_id(user_id, is_fraud=True)
        
        return Transaction(
            transaction_id=str(uuid.uuid4()),
            user_id=user_id,
            timestamp=timestamp,
            amount=amount,
            merchant_category_code=mcc,
            device_id=device_id,
            latitude=latitude,
            longitude=longitude,
            is_fraud=True,
            attack_type=attack_type.value
        )
    
    def generate_transaction_sequence(self, num_transactions: int, 
                                     user_id: Optional[str] = None,
                                     attack_sequence: Optional[List[Tuple[int, AttackType]]] = None) -> List[Transaction]:
        """
        Generate a sequence of transactions for a user.
        
        Args:
            num_transactions: Number of transactions to generate
            user_id: Specific user ID (if None, random user is selected)
            attack_sequence: List of (transaction_index, attack_type) tuples for fraud injection
            
        Returns:
            List of Transaction objects
        """
        if user_id is None:
            user_id = f"user_{np.random.randint(0, self.num_users)}"
        
        transactions = []
        base_time = datetime.now().timestamp()
        previous_transaction = None
        
        # Convert attack_sequence to a set for quick lookup
        attack_indices = {idx: attack_type for idx, attack_type in (attack_sequence or [])}
        
        for i in range(num_transactions):
            # Determine if this transaction should be fraudulent
            if i in attack_indices:
                transaction = self.generate_fraud_transaction(
                    user_id, base_time, attack_indices[i], previous_transaction
                )
            elif np.random.random() < self.fraud_ratio:
                # Random fraud injection
                attack_type = np.random.choice(list(AttackType))
                transaction = self.generate_fraud_transaction(
                    user_id, base_time, attack_type, previous_transaction
                )
            else:
                transaction = self.generate_normal_transaction(
                    user_id, base_time, previous_transaction
                )
            
            transactions.append(transaction)
            previous_transaction = transaction
            base_time = transaction.timestamp
        
        return transactions
    
    def generate_dataset(self, num_sequences: int = 100, 
                        transactions_per_sequence: int = 50,
                        attack_probability: float = 0.3) -> List[List[Transaction]]:
        """
        Generate a complete dataset of transaction sequences.
        
        Args:
            num_sequences: Number of user sequences to generate
            transactions_per_sequence: Number of transactions per user
            attack_probability: Probability of injecting attacks into sequences
            
        Returns:
            List of transaction sequences
        """
        dataset = []
        
        for _ in range(num_sequences):
            user_id = f"user_{np.random.randint(0, self.num_users)}"
            
            # Determine if this sequence should contain attacks
            if np.random.random() < attack_probability:
                # Generate attack sequence
                num_attacks = np.random.randint(1, 4)
                attack_indices = sorted(np.random.choice(
                    range(transactions_per_sequence), 
                    num_attacks, 
                    replace=False
                ))
                attack_types = [np.random.choice(list(AttackType)) for _ in range(num_attacks)]
                attack_sequence = list(zip(attack_indices, attack_types))
            else:
                attack_sequence = None
            
            sequence = self.generate_transaction_sequence(
                transactions_per_sequence, user_id, attack_sequence
            )
            dataset.append(sequence)
        
        return dataset
    
    def transactions_to_dataframe(self, transactions: List[Transaction]) -> pd.DataFrame:
        """Convert Transaction objects to pandas DataFrame."""
        data = []
        for transaction in transactions:
            data.append({
                'transaction_id': transaction.transaction_id,
                'user_id': transaction.user_id,
                'timestamp': transaction.timestamp,
                'amount': transaction.amount,
                'merchant_category_code': transaction.merchant_category_code,
                'device_id': transaction.device_id,
                'latitude': transaction.latitude,
                'longitude': transaction.longitude,
                'is_fraud': transaction.is_fraud,
                'attack_type': transaction.attack_type
            })
        
        return pd.DataFrame(data)
    
    def generate_engineered_dataset(self, num_sequences: int = 100,
                                   transactions_per_sequence: int = 50) -> Tuple[pd.DataFrame, List[List[TransactionFeatures]]]:
        """
        Generate dataset with engineered features.
        
        Args:
            num_sequences: Number of user sequences to generate
            transactions_per_sequence: Number of transactions per user
            
        Returns:
            Tuple of (DataFrame with basic transactions, List of engineered feature sequences)
        """
        # Generate raw transaction sequences
        raw_sequences = self.generate_dataset(num_sequences, transactions_per_sequence)
        
        # Engineer features for each sequence
        engineered_sequences = []
        all_transactions = []
        
        for sequence in raw_sequences:
            # Convert to dict format for feature engineering
            transaction_dicts = [
                {
                    'user_id': t.user_id,
                    'timestamp': t.timestamp,
                    'amount': t.amount,
                    'merchant_category_code': t.merchant_category_code,
                    'device_id_change_flag': t.device_id != sequence[0].device_id if i > 0 else False,
                    'is_fraud': t.is_fraud,
                    'latitude': t.latitude,
                    'longitude': t.longitude,
                    'attack_type': t.attack_type
                }
                for i, t in enumerate(sequence)
            ]
            
            # Engineer features
            features = self.feature_engineer.engineer_features_for_sequence(transaction_dicts)
            engineered_sequences.append(features)
            
            # Collect all transactions for DataFrame
            all_transactions.extend(transaction_dicts)
        
        return pd.DataFrame(all_transactions), engineered_sequences