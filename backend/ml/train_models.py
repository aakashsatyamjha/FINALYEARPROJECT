"""
Model Training and Comparison Pipeline
Trains and benchmarks:
1. Logistic Regression
2. Decision Tree Classifier
3. Random Forest Classifier
4. Gradient Boosting Classifier

Evaluates accuracy, precision, recall, F1-score, confusion matrix, and feature importances.
Saves the best model to disk along with comparison metrics.
"""

import json
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)

NUTRIENT_COLS = [
    "energy_kcal",
    "sugar_g",
    "sodium_mg",
    "saturated_fat_g",
    "trans_fat_g",
    "protein_g",
    "fiber_g",
]

OCR_COUNT_COLS = [
    "additives_count",
    "artificial_colors_count",
    "artificial_sweeteners_count",
    "preservatives_count",
]

FEATURE_COLS = NUTRIENT_COLS + OCR_COUNT_COLS + ["is_suspected_adulterant"]

TARGET_COL = "risk_level"
CLASS_NAMES = ["Low Risk", "Moderate Risk", "High Risk"]

NUTRIENT_NOISE_PCT = 0.25
OCR_FLAG_NOISE_PROB = 0.08


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute domain-specific engineered features from raw nutrient and additive columns."""
    out = df.copy()
    out["sugar_to_fiber_ratio"] = (out["sugar_g"] / (out["fiber_g"] + 1.0)).round(3)
    out["additive_density"] = (
        out["additives_count"]
        + out["artificial_colors_count"] * 2
        + out["preservatives_count"] * 1.5
    )
    out["bad_fat_index"] = out["saturated_fat_g"] + (out["trans_fat_g"] * 5.0)
    return out


def apply_noisy_ocr_perturbation(
    X_df: pd.DataFrame,
    nutrient_noise: float = NUTRIENT_NOISE_PCT,
    flag_noise_prob: float = OCR_FLAG_NOISE_PROB,
    seed: int = 42,
) -> pd.DataFrame:
    """Simulate realistic OCR extraction noise (±25% nutrient variance, 8% flag noise) on holdout data."""
    rng = np.random.default_rng(seed)
    noisy = X_df.copy()

    # ±25% multiplicative noise on continuous nutrient values
    for col in NUTRIENT_COLS:
        factors = rng.uniform(1.0 - nutrient_noise, 1.0 + nutrient_noise, size=len(noisy))
        noisy[col] = np.clip(noisy[col].to_numpy(dtype=float) * factors, 0.0, None)

    # 8% OCR flag noise on binary adulterant flag and additive counts
    adulterant_flip = rng.random(len(noisy)) < flag_noise_prob
    noisy["is_suspected_adulterant"] = np.where(
        adulterant_flip,
        1 - noisy["is_suspected_adulterant"].to_numpy(dtype=int),
        noisy["is_suspected_adulterant"].to_numpy(dtype=int),
    )

    for col in OCR_COUNT_COLS:
        mask = rng.random(len(noisy)) < flag_noise_prob
        delta = rng.choice([-1, 1], size=len(noisy))
        vals = noisy[col].to_numpy(dtype=int) + np.where(mask, delta, 0)
        noisy[col] = np.clip(vals, 0, None)

    return noisy


def train_and_evaluate_models():
    data_path = os.path.join(os.path.dirname(__file__), "data", "food_products_dataset.csv")
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}. Run dataset_generator.py first.")

    df = pd.read_csv(data_path)
    print(f"Loaded dataset with {len(df)} rows and {len(df.columns)} columns.")

    # Data Cleaning
    df = df.dropna(subset=FEATURE_COLS + [TARGET_COL])

    X_raw = df[FEATURE_COLS]
    y = df[TARGET_COL]

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_raw, y, test_size=0.20, random_state=42, stratify=y
    )

    # Apply realistic OCR noise only to the holdout test set, then engineer features
    X_test_noisy_raw = apply_noisy_ocr_perturbation(X_test_raw)
    X_train = add_engineered_features(X_train_raw)
    X_test = add_engineered_features(X_test_noisy_raw)

    extended_features = FEATURE_COLS + ["sugar_to_fiber_ratio", "additive_density", "bad_fat_index"]
    X_train = X_train[extended_features]
    X_test = X_test[extended_features]

    # Z-score scaling fitted strictly on the 2,800 training rows
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Initialize candidate algorithms
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=4, random_state=42)
    }

    comparison_results = {}
    best_model_name = None
    best_f1 = -1.0
    trained_model_objs = {}

    for name, model in models.items():
        print(f"\n--- Training {name} ---")
        if name == "Logistic Regression":
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
            y_proba = model.predict_proba(X_test_scaled)
        else:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            y_proba = model.predict_proba(X_test)

        # Align probability columns with CLASS_NAMES order for Macro AUC
        class_idx = [list(model.classes_).index(c) for c in CLASS_NAMES]
        y_proba_aligned = y_proba[:, class_idx]
        y_test_idx = np.array([CLASS_NAMES.index(label) for label in y_test])

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
        rec = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
        f1 = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
        macro_auc = float(roc_auc_score(y_test_idx, y_proba_aligned, multi_class="ovr", average="macro"))
        errors = int(np.sum(y_pred != y_test.to_numpy()))
        cm = confusion_matrix(y_test, y_pred, labels=CLASS_NAMES).tolist()
        report = classification_report(y_test, y_pred, target_names=CLASS_NAMES, output_dict=True, zero_division=0)

        # Feature importances or coefficients
        feat_imp = {}
        if hasattr(model, "feature_importances_"):
            for feat, imp in zip(extended_features, model.feature_importances_):
                feat_imp[feat] = round(float(imp), 4)
        elif hasattr(model, "coef_"):
            # Average absolute coefficients across classes
            mean_coefs = np.mean(np.abs(model.coef_), axis=0)
            for feat, coef in zip(extended_features, mean_coefs):
                feat_imp[feat] = round(float(coef), 4)

        comparison_results[name] = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(macro_auc, 4),
            "errors": errors,
            "confusion_matrix": cm,
            "classification_report": report,
            "feature_importance": feat_imp
        }

        print(
            f"Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | "
            f"F1: {f1:.4f} | AUC: {macro_auc:.4f} | Errors: {errors}/{len(y_test)}"
        )

        trained_model_objs[name] = model
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name

    print(f"\nBest Model: {best_model_name} with F1-score: {best_f1:.4f}")

    # Save artifacts
    models_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(models_dir, exist_ok=True)

    # Save best model bundle
    best_bundle = {
        "model_name": best_model_name,
        "model": trained_model_objs[best_model_name],
        "scaler": scaler if best_model_name == "Logistic Regression" else None,
        "features": extended_features,
        "class_names": CLASS_NAMES,
        "f1_score": best_f1
    }
    model_save_path = os.path.join(models_dir, "best_food_quality_model.joblib")
    joblib.dump(best_bundle, model_save_path)
    print(f"Saved best model bundle to {model_save_path}")

    # Save comparison metrics JSON for frontend exploration
    metrics_save_path = os.path.join(models_dir, "model_comparison_metrics.json")
    output_meta = {
        "best_model": best_model_name,
        "class_names": CLASS_NAMES,
        "features": extended_features,
        "sample_count": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "noise_config": {
            "nutrient_noise_pct": NUTRIENT_NOISE_PCT,
            "ocr_flag_noise_prob": OCR_FLAG_NOISE_PROB,
        },
        "models": comparison_results
    }
    with open(metrics_save_path, "w", encoding="utf-8") as f:
        json.dump(output_meta, f, indent=2)
    print(f"Saved comparison metrics to {metrics_save_path}")

    return output_meta

if __name__ == "__main__":
    train_and_evaluate_models()
