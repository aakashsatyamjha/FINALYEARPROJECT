"""
Regularized Regression Benchmark Pipeline
Trains and compares:
1. Linear Regression (Ordinary Least Squares - baseline normal regression)
2. Ridge Regression (L2 regularization via RidgeCV)
3. Lasso Regression (L1 regularization via LassoCV)
4. Elastic Net (Combined L1 + L2 regularization via ElasticNetCV)

Evaluates R^2, RMSE, MAE on both clean and OCR-noisy holdout sets,
and records coefficient norms and sparsity to illustrate regularization effects.
"""

import json
import os
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNetCV, LassoCV, LinearRegression, RidgeCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(__file__))
from train_models import (
    FEATURE_COLS,
    TARGET_COL,
    add_engineered_features,
    apply_noisy_ocr_perturbation,
)

REGRESSION_TARGET = "quality_score"


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute R^2, RMSE, and MAE for regression predictions."""
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {
        "r2": round(float(r2_score(y_true, y_pred)), 4),
        "rmse": round(rmse, 4),
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
    }


def train_and_evaluate_regression():
    """Train OLS, Ridge, Lasso, and Elastic Net on food_products_dataset.csv."""
    data_path = os.path.join(os.path.dirname(__file__), "data", "food_products_dataset.csv")
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}.")

    df = pd.read_csv(data_path)
    df = df.dropna(subset=FEATURE_COLS + [REGRESSION_TARGET, TARGET_COL])

    X_raw = df[FEATURE_COLS]
    y = df[REGRESSION_TARGET].to_numpy(dtype=float)
    stratify_labels = df[TARGET_COL]

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_raw, y, test_size=0.20, random_state=42, stratify=stratify_labels
    )

    X_test_noisy_raw = apply_noisy_ocr_perturbation(X_test_raw)

    extended_features = FEATURE_COLS + [
        "sugar_to_fiber_ratio",
        "additive_density",
        "bad_fat_index",
    ]
    X_train = add_engineered_features(X_train_raw)[extended_features]
    X_test_clean = add_engineered_features(X_test_raw)[extended_features]
    X_test_noisy = add_engineered_features(X_test_noisy_raw)[extended_features]

    # Standardization is required so L1/L2 penalties apply equally across feature scales
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_clean_scaled = scaler.transform(X_test_clean)
    X_test_noisy_scaled = scaler.transform(X_test_noisy)

    alphas = np.logspace(-3, 3, 50)
    models = {
        "Linear Regression (OLS)": LinearRegression(),
        "Ridge Regression (L2)": RidgeCV(alphas=alphas, cv=5),
        "Lasso Regression (L1)": LassoCV(alphas=alphas, cv=5, max_iter=10000, random_state=42),
        "Elastic Net (L1 + L2)": ElasticNetCV(
            l1_ratio=[0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 0.99],
            alphas=alphas,
            cv=5,
            max_iter=10000,
            random_state=42,
        ),
    }

    results = {}
    best_model_name = None
    best_noisy_rmse = float("inf")
    trained_models = {}

    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        trained_models[name] = model

        pred_train = model.predict(X_train_scaled)
        pred_clean = model.predict(X_test_clean_scaled)
        pred_noisy = model.predict(X_test_noisy_scaled)

        train_metrics = compute_regression_metrics(y_train, pred_train)
        clean_metrics = compute_regression_metrics(y_test, pred_clean)
        noisy_metrics = compute_regression_metrics(y_test, pred_noisy)

        coefs = np.asarray(model.coef_, dtype=float)
        nonzero_count = int(np.sum(np.abs(coefs) > 1e-6))
        coef_map = {
            feat: round(float(w), 4) for feat, w in zip(extended_features, coefs)
        }

        hyperparams = {}
        if hasattr(model, "alpha_"):
            hyperparams["alpha"] = round(float(model.alpha_), 6)
        if hasattr(model, "l1_ratio_"):
            hyperparams["l1_ratio"] = round(float(model.l1_ratio_), 4)

        results[name] = {
            "hyperparameters": hyperparams,
            "train": train_metrics,
            "test_clean": clean_metrics,
            "test_noisy_ocr": noisy_metrics,
            "coefficient_stats": {
                "nonzero_features": nonzero_count,
                "total_features": len(extended_features),
                "zeroed_features": [
                    feat for feat, w in zip(extended_features, coefs) if abs(w) <= 1e-6
                ],
                "l1_norm": round(float(np.sum(np.abs(coefs))), 4),
                "l2_norm": round(float(np.sqrt(np.sum(coefs ** 2))), 4),
                "max_abs_coef": round(float(np.max(np.abs(coefs))), 4),
            },
            "coefficients": coef_map,
        }

        print(f"\n--- {name} ---")
        if hyperparams:
            print(f"Selected hyperparameters: {hyperparams}")
        print(f"Train      -> R2: {train_metrics['r2']:.4f} | RMSE: {train_metrics['rmse']:.4f} | MAE: {train_metrics['mae']:.4f}")
        print(f"Test Clean -> R2: {clean_metrics['r2']:.4f} | RMSE: {clean_metrics['rmse']:.4f} | MAE: {clean_metrics['mae']:.4f}")
        print(f"Test Noisy -> R2: {noisy_metrics['r2']:.4f} | RMSE: {noisy_metrics['rmse']:.4f} | MAE: {noisy_metrics['mae']:.4f}")
        print(
            f"Active Features: {nonzero_count}/{len(extended_features)} | "
            f"L1 norm: {results[name]['coefficient_stats']['l1_norm']:.4f} | "
            f"Max |w|: {results[name]['coefficient_stats']['max_abs_coef']:.4f}"
        )

        if noisy_metrics["rmse"] < best_noisy_rmse:
            best_noisy_rmse = noisy_metrics["rmse"]
            best_model_name = name

    models_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(models_dir, exist_ok=True)

    best_bundle = {
        "model_name": best_model_name,
        "model": trained_models[best_model_name],
        "scaler": scaler,
        "features": extended_features,
        "target": REGRESSION_TARGET,
        "test_noisy_rmse": best_noisy_rmse,
    }
    joblib.dump(best_bundle, os.path.join(models_dir, "best_regression_model.joblib"))

    lasso_name = "Lasso Regression (L1)"
    lasso_bundle = {
        "model_name": lasso_name,
        "model": trained_models[lasso_name],
        "scaler": scaler,
        "features": extended_features,
        "target": REGRESSION_TARGET,
        "test_noisy_rmse": results[lasso_name]["test_noisy_ocr"]["rmse"],
    }
    joblib.dump(lasso_bundle, os.path.join(models_dir, "lasso_quality_score_model.joblib"))

    output_meta = {
        "target": REGRESSION_TARGET,
        "best_model_noisy_ocr": best_model_name,
        "features": extended_features,
        "sample_count": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test_clean),
        "models": results,
    }
    metrics_path = os.path.join(models_dir, "regression_comparison_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(output_meta, f, indent=2)
    print(f"\nSaved regression metrics to {metrics_path}")
    return output_meta


if __name__ == "__main__":
    train_and_evaluate_regression()
