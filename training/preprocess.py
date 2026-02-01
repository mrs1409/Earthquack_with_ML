"""
Data Preprocessing Module

This module handles:
1. Aggregating earthquake data to daily features
2. Creating event labels (magnitude >= 4.5)
3. Creating sequences for LSTM input
4. Normalizing features with MinMaxScaler
5. Train/validation split (last 20%, no shuffle)
"""

import numpy as np
import pandas as pd
import joblib
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, Optional
import os


# Feature columns used for training
FEATURE_COLUMNS = [
    "mean_magnitude",
    "max_magnitude", 
    "min_magnitude",
    "earthquake_count",
    "mean_depth",
    "max_depth",
    "magnitude_std",
]

# Sequence length for LSTM (30 days)
SEQUENCE_LENGTH = 30

# Threshold for significant earthquake event
MAGNITUDE_THRESHOLD = 4.5


def aggregate_to_daily(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate raw earthquake data to daily statistics.
    
    Args:
        df: Raw earthquake DataFrame with columns [time, latitude, longitude, magnitude, depth]
        
    Returns:
        Daily aggregated DataFrame with statistical features
    """
    if df.empty:
        return pd.DataFrame()
    
    # Extract date from timestamp
    df = df.copy()
    df["date"] = pd.to_datetime(df["time"]).dt.date
    
    # Aggregate daily statistics
    daily = df.groupby("date").agg(
        mean_magnitude=("magnitude", "mean"),
        max_magnitude=("magnitude", "max"),
        min_magnitude=("magnitude", "min"),
        earthquake_count=("magnitude", "count"),
        mean_depth=("depth", "mean"),
        max_depth=("depth", "max"),
        magnitude_std=("magnitude", "std"),
    ).reset_index()
    
    # Fill NaN std values (single observation days) with 0
    daily["magnitude_std"] = daily["magnitude_std"].fillna(0)
    
    # Create event label: 1 if max_magnitude >= 4.5, else 0
    daily["event"] = (daily["max_magnitude"] >= MAGNITUDE_THRESHOLD).astype(int)
    
    # Sort by date
    daily = daily.sort_values("date").reset_index(drop=True)
    
    return daily


def fill_missing_days(daily_df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing days in the daily DataFrame with interpolated/zero values.
    
    Args:
        daily_df: Daily aggregated DataFrame
        
    Returns:
        DataFrame with all dates filled
    """
    if daily_df.empty:
        return daily_df
    
    # Create date range
    date_range = pd.date_range(
        start=daily_df["date"].min(),
        end=daily_df["date"].max(),
        freq="D"
    )
    
    # Create full date DataFrame
    full_dates = pd.DataFrame({"date": date_range.date})
    
    # Merge with existing data
    merged = full_dates.merge(daily_df, on="date", how="left")
    
    # Fill missing values for days with no earthquakes
    merged["earthquake_count"] = merged["earthquake_count"].fillna(0)
    merged["mean_magnitude"] = merged["mean_magnitude"].fillna(0)
    merged["max_magnitude"] = merged["max_magnitude"].fillna(0)
    merged["min_magnitude"] = merged["min_magnitude"].fillna(0)
    merged["mean_depth"] = merged["mean_depth"].fillna(0)
    merged["max_depth"] = merged["max_depth"].fillna(0)
    merged["magnitude_std"] = merged["magnitude_std"].fillna(0)
    merged["event"] = merged["event"].fillna(0).astype(int)
    
    return merged


def create_sequences(
    data: np.ndarray, 
    targets_regression: np.ndarray,
    targets_classification: np.ndarray,
    sequence_length: int = SEQUENCE_LENGTH
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Create sequences for LSTM input.
    
    Args:
        data: Feature array of shape (n_samples, n_features)
        targets_regression: Target array for regression (max_magnitude)
        targets_classification: Target array for classification (event)
        sequence_length: Number of time steps in each sequence
        
    Returns:
        X: Sequences of shape (n_sequences, sequence_length, n_features)
        y_regression: Regression targets of shape (n_sequences,)
        y_classification: Classification targets of shape (n_sequences,)
    """
    X, y_reg, y_class = [], [], []
    
    for i in range(len(data) - sequence_length):
        # Input sequence: days i to i+sequence_length-1
        X.append(data[i:i + sequence_length])
        # Target: next day (day i+sequence_length)
        y_reg.append(targets_regression[i + sequence_length])
        y_class.append(targets_classification[i + sequence_length])
    
    return np.array(X), np.array(y_reg), np.array(y_class)


def prepare_training_data(
    df: pd.DataFrame,
    scaler: Optional[MinMaxScaler] = None,
    fit_scaler: bool = True,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, MinMaxScaler]:
    """
    Complete preprocessing pipeline for training data.
    
    Args:
        df: Raw earthquake DataFrame
        scaler: Optional pre-fitted scaler (for inference)
        fit_scaler: Whether to fit the scaler (True for training, False for inference)
        
    Returns:
        X_train: Training sequences
        X_val: Validation sequences
        y_train_reg: Training regression targets
        y_val_reg: Validation regression targets
        y_train_class: Training classification targets
        y_val_class: Validation classification targets
        scaler: Fitted MinMaxScaler
    """
    print("Aggregating and creating sequences per region...")
    
    # Initialize lists to hold sequences from all regions
    all_X = []
    all_y_reg = []
    all_y_class = []
    
    # Check if 'region' column exists
    if 'region' not in df.columns:
        df['region'] = 'global'
        
    # Process each region independently to prevent sequence leakage across boundaries
    for region_name, region_df in df.groupby('region'):
        # print(f"  Processing region: {region_name} ({len(region_df)} records)")
        
        # 1. Aggregate to daily
        daily = aggregate_to_daily(region_df)
        
        # 2. Fill missing days
        daily = fill_missing_days(daily)
        
        # Skip if not enough data for a single sequence
        if len(daily) <= SEQUENCE_LENGTH:
            continue
            
        # 3. Extract features and targets
        features = daily[FEATURE_COLUMNS].values
        targets_regression = daily["max_magnitude"].values
        targets_classification = daily["event"].values
        
        # 4. Use FIXED normalization ranges (same as inference)
        fixed_ranges = {
            'mean_magnitude': (0.0, 8.0),
            'max_magnitude': (0.0, 9.0),
            'min_magnitude': (0.0, 6.0),
            'earthquake_count': (0.0, 100.0),
            'mean_depth': (0.0, 300.0),
            'max_depth': (0.0, 700.0),
            'magnitude_std': (0.0, 3.0),
        }
        
        features_scaled = np.zeros_like(features, dtype=np.float32)
        for i, col in enumerate(FEATURE_COLUMNS):
            min_val, max_val = fixed_ranges[col]
            features_scaled[:, i] = np.clip(
                (features[:, i] - min_val) / (max_val - min_val + 1e-8),
                0.0, 1.0
            )
            
        # 5. Create Sequences
        X, y_reg, y_class = create_sequences(
            features_scaled, 
            targets_regression,
            targets_classification,
            SEQUENCE_LENGTH
        )
        
        if len(X) > 0:
            all_X.append(X)
            all_y_reg.append(y_reg)
            all_y_class.append(y_class)
            
    if not all_X:
        raise ValueError("No valid sequences could be created from the data!")
        
    # Concatenate all regional sequences
    X = np.concatenate(all_X, axis=0)
    y_reg = np.concatenate(all_y_reg, axis=0)
    y_class = np.concatenate(all_y_class, axis=0)
    
    print(f"Total Combined Sequence shape: {X.shape}")
    
    # Create a dummy scaler for compatibility (but we use fixed ranges)
    if scaler is None:
        scaler = MinMaxScaler()
        # Fit on a small sample just to satisfy the API
        scaler.fit(np.zeros((1, len(FEATURE_COLUMNS)))) 
    
    # Split: last 20% for validation (NO shuffle for time series)
    # Note: With multi-region, simple split might cut a region in half, which is fine
    # Random shuffle WOULD be better here since sequences are independent now?
    # Actually for time-series, we usually keep order. But since we have many regions,
    # shuffling broadly is okay if we want to test on mixed regions.
    # Let's stick to time-ordered split for simplicity and rigor.
    split_idx = int(len(X) * 0.8)
    
    X_train = X[:split_idx]
    X_val = X[split_idx:]
    y_train_reg = y_reg[:split_idx]
    y_val_reg = y_reg[split_idx:]
    y_train_class = y_class[:split_idx]
    y_val_class = y_class[split_idx:]
    
    print(f"Training samples: {len(X_train)}, Validation samples: {len(X_val)}")
    
    return X_train, X_val, y_train_reg, y_val_reg, y_train_class, y_val_class, scaler


def prepare_inference_data(
    df: pd.DataFrame,
    scaler: MinMaxScaler = None,  # Optional - we'll use fixed ranges instead
) -> Optional[np.ndarray]:
    """
    Prepare data for inference (single sequence).
    Uses fixed normalization ranges to ensure consistent input scale.
    
    Args:
        df: Raw earthquake DataFrame for the region
        scaler: Pre-fitted MinMaxScaler (optional, not used in fixed normalization)
        
    Returns:
        X: Single sequence of shape (1, sequence_length, n_features) or None if insufficient data
    """
    if df.empty:
        return None
    
    # Aggregate to daily
    daily = aggregate_to_daily(df)
    daily = fill_missing_days(daily)
    
    if len(daily) < SEQUENCE_LENGTH:
        print(f"Insufficient data: {len(daily)} days, need {SEQUENCE_LENGTH}")
        return None
    
    # Take last SEQUENCE_LENGTH days
    features = daily[FEATURE_COLUMNS].values[-SEQUENCE_LENGTH:]
    
    # Use FIXED normalization ranges based on realistic earthquake data ranges
    # This ensures consistent scaling regardless of local vs global data
    # Feature columns: mean_magnitude, max_magnitude, min_magnitude, earthquake_count, 
    #                  mean_depth, max_depth, magnitude_std
    fixed_ranges = {
        'mean_magnitude': (0.0, 8.0),   # Typical magnitude range
        'max_magnitude': (0.0, 9.0),    # Max possible earthquake
        'min_magnitude': (0.0, 6.0),    # Min in a day
        'earthquake_count': (0.0, 100.0),  # Reasonable daily count for a region
        'mean_depth': (0.0, 300.0),     # Depth in km
        'max_depth': (0.0, 700.0),      # Maximum depth
        'magnitude_std': (0.0, 3.0),    # Standard deviation of magnitudes
    }
    
    # Apply fixed normalization
    features_scaled = np.zeros_like(features, dtype=np.float32)
    for i, col in enumerate(FEATURE_COLUMNS):
        min_val, max_val = fixed_ranges[col]
        # Clip and normalize to 0-1
        features_scaled[:, i] = np.clip(
            (features[:, i] - min_val) / (max_val - min_val + 1e-8),
            0.0, 1.0
        )
    
    # Reshape for LSTM: (1, sequence_length, n_features)
    X = features_scaled.reshape(1, SEQUENCE_LENGTH, len(FEATURE_COLUMNS))
    
    return X


def save_scaler(scaler: MinMaxScaler, path: str):
    """Save the fitted scaler to disk."""
    joblib.dump(scaler, path)
    print(f"Scaler saved to {path}")


def load_scaler(path: str) -> MinMaxScaler:
    """Load a fitted scaler from disk."""
    return joblib.load(path)


if __name__ == "__main__":
    # Test preprocessing with sample data
    from data.fetch_data import fetch_global_training_data
    
    df = fetch_global_training_data(days=60)
    print(f"\nRaw data shape: {df.shape}")
    
    X_train, X_val, y_train_reg, y_val_reg, y_train_class, y_val_class, scaler = prepare_training_data(df)
    
    print(f"\nTraining data shapes:")
    print(f"  X_train: {X_train.shape}")
    print(f"  X_val: {X_val.shape}")
    print(f"  y_train_reg: {y_train_reg.shape}")
    print(f"  y_val_reg: {y_val_reg.shape}")
    print(f"  y_train_class: {y_train_class.shape}")
    print(f"  y_val_class: {y_val_class.shape}")
    
    print(f"\nEvent distribution (training): {np.sum(y_train_class)} / {len(y_train_class)}")
    print(f"Event distribution (validation): {np.sum(y_val_class)} / {len(y_val_class)}")
