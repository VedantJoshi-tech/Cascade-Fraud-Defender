"""
PyTorch LSTM Autoencoder for Anomaly Detection
Sequence-based anomaly detection architecture using PyTorch for fraud detection.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import numpy as np
from sklearn.preprocessing import StandardScaler
from typing import Tuple, List, Optional
import os


class LSTMAutoencoder(nn.Module):
    """
    LSTM Autoencoder for sequence-based anomaly detection.
    
    Architecture:
    - Encoder: Two LSTM layers compressing the sequence
    - Decoder: Two LSTM layers reconstructing the sequence
    - Final linear layer outputs feature reconstruction
    """
    
    def __init__(self, input_size: int, hidden_size_1: int = 64, 
                 hidden_size_2: int = 32, dropout: float = 0.0):
        """
        Initialize the LSTM Autoencoder.
        
        Args:
            input_size: Number of features in the input sequence
            hidden_size_1: Hidden size for first LSTM layer
            hidden_size_2: Hidden size for second LSTM layer (compressed representation)
            dropout: Dropout rate for regularization
        """
        super(LSTMAutoencoder, self).__init__()
        
        self.input_size = input_size
        self.hidden_size_1 = hidden_size_1
        self.hidden_size_2 = hidden_size_2
        
        # Encoder
        self.encoder_lstm1 = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size_1,
            batch_first=True,
            dropout=dropout
        )
        self.encoder_lstm2 = nn.LSTM(
            input_size=hidden_size_1,
            hidden_size=hidden_size_2,
            batch_first=True,
            dropout=dropout
        )
        
        # Decoder
        self.decoder_lstm1 = nn.LSTM(
            input_size=hidden_size_2,
            hidden_size=hidden_size_1,
            batch_first=True,
            dropout=dropout
        )
        self.decoder_lstm2 = nn.LSTM(
            input_size=hidden_size_1,
            hidden_size=input_size,
            batch_first=True,
            dropout=dropout
        )
        
        # Output layer
        self.output_layer = nn.Linear(input_size, input_size)
        
        # Dropout for regularization
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through the autoencoder.
        
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
            
        Returns:
            Reconstructed tensor of same shape as input
        """
        # Encoder
        encoded1, (h1, c1) = self.encoder_lstm1(x)
        encoded1 = self.dropout(encoded1)
        
        encoded2, (h2, c2) = self.encoder_lstm2(encoded1)
        encoded2 = self.dropout(encoded2)
        
        # Decoder
        decoded1, (h3, c3) = self.decoder_lstm1(encoded2)
        decoded1 = self.dropout(decoded1)
        
        decoded2, (h4, c4) = self.decoder_lstm2(decoded1)
        decoded2 = self.dropout(decoded2)
        
        # Output layer
        output = self.output_layer(decoded2)
        
        return output
    
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """
        Encode input to compressed representation.
        
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
            
        Returns:
            Compressed representation tensor
        """
        encoded1, _ = self.encoder_lstm1(x)
        encoded2, _ = self.encoder_lstm2(encoded1)
        return encoded2


class FraudDetectionModel:
    """
    Complete fraud detection system using LSTM Autoencoder.
    Handles data preprocessing, model training, and inference.
    """
    
    def __init__(self, input_size: int, sequence_length: int = 30,
                 hidden_size_1: int = 64, hidden_size_2: int = 32,
                 learning_rate: float = 0.001, batch_size: int = 32):
        """
        Initialize the fraud detection model.
        
        Args:
            input_size: Number of features in the input
            sequence_length: Length of input sequences
            hidden_size_1: First LSTM hidden size
            hidden_size_2: Second LSTM hidden size (compressed)
            learning_rate: Learning rate for optimizer
            batch_size: Batch size for training
        """
        self.input_size = input_size
        self.sequence_length = sequence_length
        self.batch_size = batch_size
        
        # Initialize model
        self.model = LSTMAutoencoder(input_size, hidden_size_1, hidden_size_2, dropout=0.0)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
        # Initialize optimizer and loss function
        self.optimizer = optim.Adam(self.model.parameters(), lr=learning_rate)
        self.criterion = nn.MSELoss()
        
        # Initialize scaler for feature normalization
        self.scaler = StandardScaler()
        self.scaler_fitted = False
        
        # Training history
        self.training_losses = []
        self.threshold = None
        self.threshold_percentile = 95  # Default threshold percentile
    
    def prepare_sequences(self, data: np.ndarray, sequence_length: int) -> np.ndarray:
        """
        Prepare sequences from time series data.
        
        Args:
            data: Input data array of shape (n_samples, n_features)
            sequence_length: Length of sequences to create
            
        Returns:
            Sequences array of shape (n_sequences, sequence_length, n_features)
        """
        # Handle case where data is shorter than sequence length
        if len(data) < sequence_length:
            # Pad sequence with initial observations if data is shorter than window
            pad_width = ((sequence_length - len(data), 0), (0, 0))
            data = np.pad(data, pad_width, mode='edge')
        
        sequences = []
        for i in range(len(data) - sequence_length + 1):
            sequences.append(data[i:i + sequence_length])
        
        return np.array(sequences)
    
    def fit_scaler(self, data: np.ndarray):
        """
        Fit the scaler on the data.
        
        Args:
            data: Input data array
        """
        self.scaler.fit(data)
        self.scaler_fitted = True
    
    def transform_data(self, data: np.ndarray) -> np.ndarray:
        """
        Transform data using fitted scaler.
        
        Args:
            data: Input data array
            
        Returns:
            Scaled data array
        """
        if not self.scaler_fitted:
            raise ValueError("Scaler not fitted. Call fit_scaler first.")
        return self.scaler.transform(data)
    
    def create_data_loader(self, sequences: np.ndarray, 
                          shuffle: bool = True) -> DataLoader:
        """
        Create a DataLoader for training/inference.
        
        Args:
            sequences: Input sequences array
            shuffle: Whether to shuffle the data
            
        Returns:
            DataLoader object
        """
        # Convert to tensors
        tensor_sequences = torch.FloatTensor(sequences)
        
        # Create dataset and dataloader
        dataset = TensorDataset(tensor_sequences)
        dataloader = DataLoader(dataset, batch_size=self.batch_size, 
                               shuffle=shuffle)
        
        return dataloader
    
    def train(self, train_data: np.ndarray, epochs: int = 50, 
              verbose: bool = True) -> List[float]:
        """
        Train the autoencoder model.
        
        Args:
            train_data: Training data array of shape (n_samples, n_features)
            epochs: Number of training epochs
            verbose: Whether to print training progress
            
        Returns:
            List of training losses per epoch
        """
        # Fit scaler if not already fitted
        if not self.scaler_fitted:
            self.fit_scaler(train_data)
        
        # Scale data
        scaled_data = self.transform_data(train_data)
        
        # Create sequences
        sequences = self.prepare_sequences(scaled_data, self.sequence_length)
        
        # Create dataloader
        dataloader = self.create_data_loader(sequences, shuffle=True)
        
        # Training loop
        self.model.train()
        epoch_losses = []
        
        for epoch in range(epochs):
            epoch_loss = 0
            num_batches = 0
            
            for batch in dataloader:
                batch = batch[0].to(self.device)
                
                # Forward pass
                self.optimizer.zero_grad()
                reconstructed = self.model(batch)
                
                # Calculate loss
                loss = self.criterion(reconstructed, batch)
                
                # Backward pass
                loss.backward()
                self.optimizer.step()
                
                epoch_loss += loss.item()
                num_batches += 1
            
            avg_loss = epoch_loss / num_batches
            epoch_losses.append(avg_loss)
            self.training_losses.append(avg_loss)
            
            if verbose and (epoch + 1) % 10 == 0:
                print(f'Epoch [{epoch+1}/{epochs}], Loss: {avg_loss:.6f}')
        
        return epoch_losses
    
    def calculate_reconstruction_error(self, data: np.ndarray) -> np.ndarray:
        """
        Calculate reconstruction error for input data.
        
        Args:
            data: Input data array
            
        Returns:
            Array of reconstruction errors
        """
        # Scale data
        scaled_data = self.transform_data(data)
        
        # Create sequences
        sequences = self.prepare_sequences(scaled_data, self.sequence_length)
        
        # Create dataloader
        dataloader = self.create_data_loader(sequences, shuffle=False)
        
        # Calculate reconstruction errors
        self.model.eval()
        reconstruction_errors = []
        
        with torch.no_grad():
            for batch in dataloader:
                batch = batch[0].to(self.device)
                reconstructed = self.model(batch)
                
                # Calculate MSE for each sequence
                batch_errors = torch.mean((reconstructed - batch) ** 2, dim=(1, 2))
                reconstruction_errors.extend(batch_errors.cpu().numpy())
        
        return np.array(reconstruction_errors)
    
    def set_threshold(self, threshold_data: np.ndarray, percentile: float = 95):
        """
        Set anomaly detection threshold based on reconstruction errors.
        
        Args:
            threshold_data: Data to calculate threshold from (typically normal data)
            percentile: Percentile for threshold calculation
        """
        reconstruction_errors = self.calculate_reconstruction_error(threshold_data)
        self.threshold = np.percentile(reconstruction_errors, percentile)
        self.threshold_percentile = percentile
    
    def detect_anomalies(self, data: np.ndarray) -> np.ndarray:
        """
        Detect anomalies in input data.
        
        Args:
            data: Input data array
            
        Returns:
            Boolean array indicating anomalies (True = anomaly)
        """
        if self.threshold is None:
            raise ValueError("Threshold not set. Call set_threshold first.")
        
        reconstruction_errors = self.calculate_reconstruction_error(data)
        anomalies = reconstruction_errors > self.threshold
        
        return anomalies
    
    def predict(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Make predictions on input data.
        
        Args:
            data: Input data array
            
        Returns:
            Tuple of (anomaly_predictions, reconstruction_errors)
        """
        reconstruction_errors = self.calculate_reconstruction_error(data)
        
        if self.threshold is None:
            # If no threshold set, use default percentile
            self.set_threshold(data, self.threshold_percentile)
        
        anomalies = reconstruction_errors > self.threshold
        
        return anomalies, reconstruction_errors
    
    def fine_tune(self, new_data: np.ndarray, epochs: int = 10, 
                 learning_rate: float = 0.0001):
        """
        Fine-tune the model on new data (for closed-loop learning).
        
        Args:
            new_data: New training data
            epochs: Number of fine-tuning epochs
            learning_rate: Learning rate for fine-tuning
        """
        # Update learning rate
        for param_group in self.optimizer.param_groups:
            param_group['lr'] = learning_rate
        
        # Train on new data
        self.train(new_data, epochs=epochs, verbose=False)
        
        # Reset learning rate
        for param_group in self.optimizer.param_groups:
            param_group['lr'] = 0.001
    
    def save_model(self, filepath: str):
        """
        Save the model and scaler.
        
        Args:
            filepath: Path to save the model
        """
        model_state = {
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scaler': self.scaler,
            'threshold': self.threshold,
            'threshold_percentile': self.threshold_percentile,
            'input_size': self.input_size,
            'sequence_length': self.sequence_length,
            'training_losses': self.training_losses
        }
        
        torch.save(model_state, filepath, _use_new_zipfile_serialization=False)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load the model and scaler.
        
        Args:
            filepath: Path to load the model from
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        model_state = torch.load(filepath, map_location=self.device, weights_only=False)
        
        self.model.load_state_dict(model_state['model_state_dict'])
        self.optimizer.load_state_dict(model_state['optimizer_state_dict'])
        self.scaler = model_state['scaler']
        self.threshold = model_state['threshold']
        self.threshold_percentile = model_state['threshold_percentile']
        self.input_size = model_state['input_size']
        self.sequence_length = model_state['sequence_length']
        self.training_losses = model_state['training_losses']
        self.scaler_fitted = True
        
        print(f"Model loaded from {filepath}")
    
    def get_model_info(self) -> dict:
        """Get information about the model."""
        return {
            'input_size': self.input_size,
            'sequence_length': self.sequence_length,
            'device': str(self.device),
            'num_parameters': sum(p.numel() for p in self.model.parameters()),
            'threshold': self.threshold,
            'threshold_percentile': self.threshold_percentile,
            'training_epochs': len(self.training_losses)
        }