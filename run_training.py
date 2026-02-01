"""
Main Training Orchestrator

This script orchestrates the complete training pipeline:
1. Fetch earthquake data from USGS
2. Preprocess and create sequences
3. Train regression model (magnitude prediction)
4. Train classification model (probability prediction)
5. Evaluate both models
6. Save all artifacts
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from data.fetch_data import fetch_diverse_training_data
from training.preprocess import prepare_training_data, save_scaler, SEQUENCE_LENGTH, FEATURE_COLUMNS
from training.train_regression import build_regression_model
from training.train_classification import build_classification_model
from training.evaluate import evaluate_regression, evaluate_classification

# Constants
DAYS_HISTORY = 365  # Increased to 1 year for better seasonal coverage across regions
EPOCHS = 50
BATCH_SIZE = 32

# Paths for saving artifacts
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")
REGRESSION_MODEL_PATH = os.path.join(MODELS_DIR, "lstm_magnitude.keras")
CLASSIFICATION_MODEL_PATH = os.path.join(MODELS_DIR, "lstm_probability.keras")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler.save")
REGRESSION_PLOT_PATH = os.path.join(MODELS_DIR, "regression_evaluation.png")
CLASSIFICATION_PLOT_PATH = os.path.join(MODELS_DIR, "classification_evaluation.png")


def main():
    print("=" * 50)
    print("STARTING MULTI-REGION EARTHQUAKE MODEL TRAINING")
    print("=" * 50)
    
    # 1. Fetch Data from Diverse Regions
    print(f"\n[1] Fetching data for past {DAYS_HISTORY} days from diverse global regions...")
    df = fetch_diverse_training_data(days=DAYS_HISTORY)
    print(f"Total earthquakes collected: {len(df)}")
    
    if df.empty:
        print("Error: No data fetched. Exiting.")
        return
    print(f"  Date range: {df['time'].min()} to {df['time'].max()}")
    print(f"  Magnitude range: {df['magnitude'].min():.2f} to {df['magnitude'].max():.2f}")
    
    # =========================================
    # STEP 2: Preprocess data
    # =========================================
    print("\n[STEP 2] Preprocessing data...")
    X_train, X_val, y_train_reg, y_val_reg, y_train_class, y_val_class, scaler = prepare_training_data(df)
    
    print(f"\n  Training set: {len(X_train)} samples")
    print(f"  Validation set: {len(X_val)} samples")
    print(f"  Sequence length: {SEQUENCE_LENGTH}")
    print(f"  Features: {len(FEATURE_COLUMNS)}")
    print(f"  Feature names: {FEATURE_COLUMNS}")
    
    # =========================================
    # STEP 3: Train regression model
    # =========================================
    print("\n[STEP 3] Training regression model...")
    # =========================================
    # STEP 3: Train regression model
    # =========================================
    print("\n[STEP 3] Training regression model...")
    # Build model directly
    regression_model = build_regression_model(X_train.shape[1], X_train.shape[2])
    
    # Train
    regression_history = regression_model.fit(
        X_train, y_train_reg,
        validation_data=(X_val, y_val_reg),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        verbose=1
    )
    
    # =========================================
    # STEP 4: Train classification model
    # =========================================
    print("\n[STEP 4] Training classification model...")
    # Build model directly
    classification_model = build_classification_model(X_train.shape[1], X_train.shape[2])
    
    # Calculate class weights
    from sklearn.utils.class_weight import compute_class_weight
    import numpy as np
    
    classes = np.unique(y_train_class)
    weights = compute_class_weight('balanced', classes=classes, y=y_train_class)
    class_weights = dict(zip(classes, weights))
    print(f"  Class weights: {class_weights}")
    
    # Train
    classification_history = classification_model.fit(
        X_train, y_train_class,
        validation_data=(X_val, y_val_class),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        class_weight=class_weights,
        verbose=1
    )
    
    # =========================================
    # STEP 5: Evaluate models
    # =========================================
    print("\n[STEP 5] Evaluating models...")
    
    # =========================================
    # STEP 5: Evaluate models
    # =========================================
    print("\n[STEP 5] Evaluating models...")
    
    regression_metrics = evaluate_regression(
        regression_model,
        X_val, y_val_reg,
        save_plot_path=REGRESSION_PLOT_PATH,
    )
    
    classification_metrics = evaluate_classification(
        classification_model,
        X_val, y_val_class,
        save_plot_path=CLASSIFICATION_PLOT_PATH,
    )
    
    # =========================================
    # STEP 6: Save artifacts
    # =========================================
    print("\n[STEP 6] Saving artifacts...")
    
    regression_model.save(REGRESSION_MODEL_PATH)
    classification_model.save(CLASSIFICATION_MODEL_PATH)
    save_scaler(scaler, SCALER_PATH)
    
    # =========================================
    # Summary
    # =========================================
    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60)
    print(f"\nSaved artifacts:")
    print(f"  - Regression model:     {REGRESSION_MODEL_PATH}")
    print(f"  - Classification model: {CLASSIFICATION_MODEL_PATH}")
    print(f"  - Scaler:               {SCALER_PATH}")
    print(f"  - Regression plot:      {REGRESSION_PLOT_PATH}")
    print(f"  - Classification plot:  {CLASSIFICATION_PLOT_PATH}")
    
    print(f"\nFinal Metrics:")
    print(f"  Regression:")
    print(f"    - RMSE: {regression_metrics['rmse']:.4f}")
    print(f"    - MAE:  {regression_metrics['mae']:.4f}")
    print(f"  Classification:")
    print(f"    - Accuracy: {classification_metrics['accuracy']:.4f}")
    print(f"    - ROC-AUC:  {classification_metrics['roc_auc']:.4f}")
    
    print("\nYou can now start the API server with:")
    print("  uvicorn api.main:app --reload --port 8000")
    
    return regression_metrics, classification_metrics


if __name__ == "__main__":
    main()
