"""
LSTM Classification Model Training

This module trains an LSTM model to predict the probability of 
next-day earthquake magnitude >= 4.5.
Architecture: LSTM(64) → Dropout(0.2) → LSTM(32) → Dense(1, sigmoid)
"""

import numpy as np
import os
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau


def build_classification_model(
    sequence_length: int,
    n_features: int,
    lstm_units_1: int = 64,
    lstm_units_2: int = 32,
    dropout_rate: float = 0.2,
    learning_rate: float = 0.001,
) -> Sequential:
    """
    Build LSTM model for earthquake probability classification.
    
    Args:
        sequence_length: Number of time steps in input sequence
        n_features: Number of features per time step
        lstm_units_1: Units in first LSTM layer
        lstm_units_2: Units in second LSTM layer
        dropout_rate: Dropout rate between layers
        learning_rate: Learning rate for Adam optimizer
        
    Returns:
        Compiled Keras Sequential model
    """
    model = Sequential([
        # First LSTM layer with return sequences for stacking
        LSTM(
            lstm_units_1, 
            return_sequences=True, 
            input_shape=(sequence_length, n_features),
            name="lstm_1"
        ),
        Dropout(dropout_rate, name="dropout_1"),
        
        # Second LSTM layer
        LSTM(lstm_units_2, return_sequences=False, name="lstm_2"),
        Dropout(dropout_rate, name="dropout_2"),
        
        # Output layer with sigmoid for binary classification
        Dense(1, activation="sigmoid", name="output")
    ])
    
    # Compile with binary crossentropy for classification
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=["accuracy"]
    )
    
    return model


def train_classification_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    epochs: int = 100,
    batch_size: int = 32,
    patience: int = 10,
    class_weight: dict = None,
) -> tuple:
    """
    Train the LSTM classification model.
    
    Args:
        X_train: Training sequences of shape (n_samples, sequence_length, n_features)
        y_train: Training targets of shape (n_samples,) - binary labels
        X_val: Validation sequences
        y_val: Validation targets
        epochs: Maximum number of training epochs
        batch_size: Batch size for training
        patience: Early stopping patience
        class_weight: Optional class weights for imbalanced data
        
    Returns:
        model: Trained Keras model
        history: Training history
    """
    sequence_length = X_train.shape[1]
    n_features = X_train.shape[2]
    
    print(f"\nBuilding classification model...")
    print(f"  Input shape: ({sequence_length}, {n_features})")
    
    model = build_classification_model(sequence_length, n_features)
    model.summary()
    
    # Calculate class weights if not provided (helps with imbalanced data)
    if class_weight is None:
        n_pos = np.sum(y_train)
        n_neg = len(y_train) - n_pos
        if n_pos > 0 and n_neg > 0:
            # Weight inversely proportional to class frequency
            class_weight = {
                0: len(y_train) / (2 * n_neg),
                1: len(y_train) / (2 * n_pos)
            }
            print(f"  Class weights: {class_weight}")
    
    # Callbacks for training
    callbacks = [
        # Early stopping to prevent overfitting
        EarlyStopping(
            monitor="val_loss",
            patience=patience,
            restore_best_weights=True,
            verbose=1
        ),
        # Reduce learning rate when plateau
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        )
    ]
    
    print(f"\nTraining classification model...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=callbacks,
        class_weight=class_weight,
        verbose=1
    )
    
    return model, history


def save_classification_model(model: Sequential, path: str):
    """Save the trained classification model to disk."""
    # Use .keras extension for native Keras format
    if path.endswith('.h5'):
        path = path.replace('.h5', '.keras')
    model.save(path)
    print(f"Classification model saved to {path}")


def load_classification_model(path: str) -> Sequential:
    """Load a trained classification model from disk."""
    return keras.models.load_model(path)


if __name__ == "__main__":
    # Test model building
    model = build_classification_model(sequence_length=30, n_features=7)
    model.summary()
