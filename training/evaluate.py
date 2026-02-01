"""
Model Evaluation Module

This module provides evaluation metrics and visualization for:
1. Regression: RMSE, MAE, actual vs predicted plot
2. Classification: Accuracy, ROC-AUC
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import (
    mean_squared_error,
    mean_absolute_error,
    accuracy_score,
    roc_auc_score,
    roc_curve,
    confusion_matrix,
    classification_report,
)
from tensorflow.keras.models import Sequential
import os


def evaluate_regression(
    model: Sequential,
    X_val: np.ndarray,
    y_val: np.ndarray,
    save_plot_path: str = None,
) -> dict:
    """
    Evaluate regression model with RMSE and MAE.
    
    Args:
        model: Trained regression model
        X_val: Validation sequences
        y_val: Validation targets (actual magnitudes)
        save_plot_path: Optional path to save actual vs predicted plot
        
    Returns:
        Dictionary with evaluation metrics
    """
    print("\n" + "="*50)
    print("REGRESSION MODEL EVALUATION")
    print("="*50)
    
    # Get predictions
    y_pred = model.predict(X_val, verbose=0).flatten()
    
    # Calculate metrics
    rmse = np.sqrt(mean_squared_error(y_val, y_pred))
    mae = mean_absolute_error(y_val, y_pred)
    
    print(f"  RMSE: {rmse:.4f}")
    print(f"  MAE:  {mae:.4f}")
    
    # Create actual vs predicted plot
    if save_plot_path:
        plt.figure(figsize=(12, 5))
        
        # Plot 1: Time series comparison
        plt.subplot(1, 2, 1)
        plt.plot(y_val, label="Actual", alpha=0.7)
        plt.plot(y_pred, label="Predicted", alpha=0.7)
        plt.xlabel("Sample Index")
        plt.ylabel("Magnitude")
        plt.title("Actual vs Predicted Magnitude (Time Series)")
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Plot 2: Scatter plot
        plt.subplot(1, 2, 2)
        plt.scatter(y_val, y_pred, alpha=0.5)
        plt.plot([y_val.min(), y_val.max()], [y_val.min(), y_val.max()], 'r--', lw=2)
        plt.xlabel("Actual Magnitude")
        plt.ylabel("Predicted Magnitude")
        plt.title("Actual vs Predicted (Scatter)")
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_plot_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"  Plot saved to: {save_plot_path}")
    
    return {
        "rmse": rmse,
        "mae": mae,
        "predictions": y_pred,
        "actuals": y_val,
    }


def evaluate_classification(
    model: Sequential,
    X_val: np.ndarray,
    y_val: np.ndarray,
    save_plot_path: str = None,
) -> dict:
    """
    Evaluate classification model with Accuracy and ROC-AUC.
    
    Args:
        model: Trained classification model
        X_val: Validation sequences
        y_val: Validation targets (binary labels)
        save_plot_path: Optional path to save ROC curve plot
        
    Returns:
        Dictionary with evaluation metrics
    """
    print("\n" + "="*50)
    print("CLASSIFICATION MODEL EVALUATION")
    print("="*50)
    
    # Get predictions
    y_prob = model.predict(X_val, verbose=0).flatten()
    y_pred = (y_prob >= 0.5).astype(int)
    
    # Calculate metrics
    accuracy = accuracy_score(y_val, y_pred)
    
    # ROC-AUC (handle case when only one class is present)
    if len(np.unique(y_val)) > 1:
        roc_auc = roc_auc_score(y_val, y_prob)
    else:
        roc_auc = np.nan
        print("  Warning: Only one class present in validation set, ROC-AUC undefined")
    
    print(f"  Accuracy: {accuracy:.4f}")
    print(f"  ROC-AUC:  {roc_auc:.4f}" if not np.isnan(roc_auc) else "  ROC-AUC:  N/A")
    
    # Confusion matrix (handle single class case)
    unique_classes = np.unique(np.concatenate([y_val, y_pred]))
    cm = confusion_matrix(y_val, y_pred, labels=[0, 1])
    
    print(f"\n  Confusion Matrix:")
    if cm.shape == (2, 2):
        print(f"    TN={cm[0,0]:4d}  FP={cm[0,1]:4d}")
        print(f"    FN={cm[1,0]:4d}  TP={cm[1,1]:4d}")
    else:
        print(f"    {cm}")
        print("  (Note: Single class present in data)")
    
    # Classification report (handle single class)
    if len(unique_classes) > 1:
        print(f"\n  Classification Report:")
        print(classification_report(y_val, y_pred, target_names=["No Event", "Event (M>=4.5)"], zero_division=0))
    else:
        print(f"\n  Classification Report: Only one class present (class {unique_classes[0]})")
    
    # Create ROC curve plot
    if save_plot_path and len(np.unique(y_val)) > 1:
        fpr, tpr, _ = roc_curve(y_val, y_prob)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, 'b-', lw=2, label=f'ROC Curve (AUC = {roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], 'r--', lw=2, label='Random Classifier')
        plt.xlabel("False Positive Rate")
        plt.ylabel("True Positive Rate")
        plt.title("ROC Curve - Earthquake Event Classification")
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        
        plt.savefig(save_plot_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"  Plot saved to: {save_plot_path}")
    elif save_plot_path:
        print(f"  Skipping ROC plot: single class in validation set")
    
    return {
        "accuracy": accuracy,
        "roc_auc": roc_auc,
        "probabilities": y_prob,
        "predictions": y_pred,
        "actuals": y_val,
        "confusion_matrix": cm,
    }


if __name__ == "__main__":
    # Test with dummy data
    print("Evaluation module loaded successfully")
