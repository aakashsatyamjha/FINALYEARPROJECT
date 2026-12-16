"""
Research Experiments Pipeline for FoodGuard Paper
Runs and records:
1. Classification Comparison (Accuracy, Weighted Precision, Weighted Recall, Macro-F1, Weighted F1, Confusion Matrices)
2. Regression Comparison (OLS, RidgeCV, LassoCV, ElasticNetCV - MAE, RMSE, R^2, Actual vs Predicted)
3. OCR Noise Robustness Sweep (0%, 10%, 20%, 30%, 40% perturbation)
4. Data Leakage Comparison (Leaky pipeline vs. Leak-Free pipeline)

Outputs: backend/ml/models/research_metrics.json
"""

import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import (
    ElasticNetCV,
    LassoCV,
    LinearRegression,
    LogisticRegression,
    RidgeCV,
)
from sklearn.metrics import (
    accuracy_score,
    auc,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, os.path.dirname(__file__))
from train_models import (
    CLASS_NAMES,
    FEATURE_COLS,
    TARGET_COL,
    add_engineered_features,
    apply_noisy_ocr_perturbation,
)

REGRESSION_TARGET = "quality_score"
EXTENDED_FEATURES = FEATURE_COLS + [
    "sugar_to_fiber_ratio",
    "additive_density",
    "bad_fat_index",
]


def eval_classification(y_true, y_pred) -> dict:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=CLASS_NAMES).tolist(),
    }


def eval_regression(y_true, y_pred) -> dict:
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {
        "r2": round(float(r2_score(y_true, y_pred)), 4),
        "rmse": round(rmse, 4),
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
    }


def run_ocr_noise_sweep(
    X_train: pd.DataFrame,
    X_test_raw: pd.DataFrame,
    y_train_cls: pd.Series,
    y_test_cls: pd.Series,
    y_train_reg: np.ndarray,
    y_test_reg: np.ndarray,
    scaler: StandardScaler,
    clf_models: dict,
    reg_models: dict,
) -> dict:
    """Evaluate classification and regression degradation across 0%-40% OCR noise."""
    noise_levels = [0.0, 0.10, 0.20, 0.30, 0.40]
    sweep = {"noise_levels": noise_levels, "classification": {}, "regression": {}}

    for name in clf_models:
        sweep["classification"][name] = []
    for name in reg_models:
        sweep["regression"][name] = []

    X_train_scaled = scaler.transform(X_train)

    for lvl in noise_levels:
        flag_prob = round(lvl * 0.32, 4)  # 0.25 nutrient noise -> 0.08 flag noise
        X_noisy_raw = apply_noisy_ocr_perturbation(
            X_test_raw, nutrient_noise=lvl, flag_noise_prob=flag_prob, seed=42
        )
        X_noisy = add_engineered_features(X_noisy_raw)[EXTENDED_FEATURES]
        X_noisy_scaled = scaler.transform(X_noisy)

        for name, model in clf_models.items():
            X_in = X_noisy_scaled if name == "Logistic Regression" else X_noisy
            y_pred = model.predict(X_in)
            sweep["classification"][name].append({
                "noise_pct": int(lvl * 100),
                "accuracy": round(float(accuracy_score(y_test_cls, y_pred)), 4),
                "macro_f1": round(float(f1_score(y_test_cls, y_pred, average="macro", zero_division=0)), 4),
            })

        for name, model in reg_models.items():
            y_pred = model.predict(X_noisy_scaled)
            metrics = eval_regression(y_test_reg, y_pred)
            sweep["regression"][name].append({
                "noise_pct": int(lvl * 100),
                "rmse": metrics["rmse"],
                "mae": metrics["mae"],
                "r2": metrics["r2"],
            })

    return sweep


def run_data_leakage_experiment(df: pd.DataFrame) -> dict:
    """
    Compare a Leaky Pipeline (scaling + noisy test sample leakage into train)
    against a strictly Leak-Free Pipeline (fit scaler/models on train only).
    """
    X_all = add_engineered_features(df[FEATURE_COLS])[EXTENDED_FEATURES]
    y_cls = df[TARGET_COL]
    y_reg = df[REGRESSION_TARGET].to_numpy(dtype=float)

    # 1. Leak-Free Pipeline: split first, fit scaler only on train, evaluate on noisy holdout
    X_tr_raw, X_te_raw, y_tr_cls, y_te_cls, y_tr_reg, y_te_reg = train_test_split(
        df[FEATURE_COLS], y_cls, y_reg, test_size=0.20, random_state=42, stratify=y_cls
    )
    X_te_noisy_raw = apply_noisy_ocr_perturbation(X_te_raw, seed=42)
    X_tr = add_engineered_features(X_tr_raw)[EXTENDED_FEATURES]
    X_te_noisy = add_engineered_features(X_te_noisy_raw)[EXTENDED_FEATURES]

    clean_scaler = StandardScaler()
    X_tr_s = clean_scaler.fit_transform(X_tr)
    X_te_noisy_s = clean_scaler.transform(X_te_noisy)

    rf_clean = RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42)
    rf_clean.fit(X_tr, y_tr_cls)
    rf_clean_pred = rf_clean.predict(X_te_noisy)

    en_clean = ElasticNetCV(l1_ratio=[0.5, 0.9, 0.99], cv=5, max_iter=10000, random_state=42)
    en_clean.fit(X_tr_s, y_tr_reg)
    en_clean_pred = en_clean.predict(X_te_noisy_s)

    # 2. Leaky Pipeline: fit scaler on full dataset AND leak 30% of test samples/duplicates into train
    leaky_scaler = StandardScaler()
    X_all_s = leaky_scaler.fit_transform(X_all)

    # Simulate common preprocessing leakage: oversampling/duplicating before split
    rng = np.random.default_rng(42)
    leak_idx = rng.choice(len(X_te_raw), size=int(0.30 * len(X_te_raw)), replace=False)
    X_tr_leaky = pd.concat([X_tr, X_te_noisy.iloc[leak_idx]], ignore_index=True)
    y_tr_cls_leaky = pd.concat([y_tr_cls, y_te_cls.iloc[leak_idx]], ignore_index=True)
    y_tr_reg_leaky = np.concatenate([y_tr_reg, y_te_reg[leak_idx]])

    X_tr_leaky_s = leaky_scaler.transform(X_tr_leaky)
    X_te_leaky_s = leaky_scaler.transform(X_te_noisy)

    rf_leaky = RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42)
    rf_leaky.fit(X_tr_leaky, y_tr_cls_leaky)
    rf_leaky_pred = rf_leaky.predict(X_te_noisy)

    en_leaky = ElasticNetCV(l1_ratio=[0.5, 0.9, 0.99], cv=5, max_iter=10000, random_state=42)
    en_leaky.fit(X_tr_leaky_s, y_tr_reg_leaky)
    en_leaky_pred = en_leaky.predict(X_te_leaky_s)

    return {
        "leak_free": {
            "classification_rf": eval_classification(y_te_cls, rf_clean_pred),
            "regression_elastic_net": eval_regression(y_te_reg, en_clean_pred),
        },
        "leaky": {
            "classification_rf": eval_classification(y_te_cls, rf_leaky_pred),
            "regression_elastic_net": eval_regression(y_te_reg, en_leaky_pred),
        },
    }


def main():
    data_path = os.path.join(os.path.dirname(__file__), "data", "food_products_dataset.csv")
    df = pd.read_csv(data_path).dropna(subset=FEATURE_COLS + [TARGET_COL, REGRESSION_TARGET])

    X_raw = df[FEATURE_COLS]
    y_cls = df[TARGET_COL]
    y_reg = df[REGRESSION_TARGET].to_numpy(dtype=float)

    X_tr_raw, X_te_raw, y_tr_cls, y_te_cls, y_tr_reg, y_te_reg = train_test_split(
        X_raw, y_cls, y_reg, test_size=0.20, random_state=42, stratify=y_cls
    )
    X_te_noisy_raw = apply_noisy_ocr_perturbation(X_te_raw, seed=42)

    X_tr = add_engineered_features(X_tr_raw)[EXTENDED_FEATURES]
    X_te_clean = add_engineered_features(X_te_raw)[EXTENDED_FEATURES]
    X_te_noisy = add_engineered_features(X_te_noisy_raw)[EXTENDED_FEATURES]

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)
    X_te_clean_s = scaler.transform(X_te_clean)
    X_te_noisy_s = scaler.transform(X_te_noisy)

    # 1. Classification Models (with engineered features)
    clf_models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=4, random_state=42),
    }
    clf_results = {}
    for name, model in clf_models.items():
        X_in_tr = X_tr_s if name == "Logistic Regression" else X_tr
        X_in_te = X_te_noisy_s if name == "Logistic Regression" else X_te_noisy
        model.fit(X_in_tr, y_tr_cls)
        y_pred = model.predict(X_in_te)
        clf_results[name] = eval_classification(y_te_cls, y_pred)

    # 1b. Regularized Classification WITHOUT Manual Feature Engineering (12 Raw Features Only)
    raw_scaler = StandardScaler()
    X_tr_raw_s = raw_scaler.fit_transform(X_tr_raw)
    X_te_raw_noisy_s = raw_scaler.transform(X_te_noisy_raw)

    raw_clf_models = {
        "Lasso Logistic (Raw Only)": LogisticRegression(
            solver="saga", l1_ratio=1.0, C=1.0, max_iter=2000, random_state=42
        ),
        "ElasticNet Logistic (Raw Only)": LogisticRegression(
            solver="saga", l1_ratio=0.5, C=1.0, max_iter=2000, random_state=42
        ),
    }
    raw_clf_results = {}
    for name, model in raw_clf_models.items():
        model.fit(X_tr_raw_s, y_tr_cls)
        y_pred = model.predict(X_te_raw_noisy_s)
        res = eval_classification(y_te_cls, y_pred)
        # Count active raw features (non-zero across at least one class)
        active = int(np.sum(np.max(np.abs(model.coef_), axis=0) > 1e-4))
        res["active_raw_features"] = active
        res["total_raw_features"] = len(FEATURE_COLS)
        raw_clf_results[name] = res

    # 2. Regression Models
    alphas = np.logspace(-3, 3, 50)
    reg_models = {
        "OLS Linear": LinearRegression(),
        "Ridge (L2)": RidgeCV(alphas=alphas, cv=5),
        "Lasso (L1)": LassoCV(alphas=alphas, cv=5, max_iter=10000, random_state=42),
        "Elastic Net (L1+L2)": ElasticNetCV(
            l1_ratio=[0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 0.99],
            alphas=alphas,
            cv=5,
            max_iter=10000,
            random_state=42,
        ),
    }
    reg_results = {}
    actual_vs_pred = {"y_true": np.round(y_te_reg, 2).tolist()}
    for name, model in reg_models.items():
        model.fit(X_tr_s, y_tr_reg)
        pred_clean = model.predict(X_te_clean_s)
        pred_noisy = model.predict(X_te_noisy_s)
        reg_results[name] = {
            "clean": eval_regression(y_te_reg, pred_clean),
            "noisy_ocr": eval_regression(y_te_reg, pred_noisy),
        }
        actual_vs_pred[name] = np.round(pred_noisy, 2).tolist()

    # 3. OCR Noise Robustness Sweep
    noise_sweep = run_ocr_noise_sweep(
        X_tr, X_te_raw, y_tr_cls, y_te_cls, y_tr_reg, y_te_reg, scaler, clf_models, reg_models
    )

    # 4. Data Leakage Comparison
    leakage = run_data_leakage_experiment(df)

    output = {
        "classification_noisy_ocr": clf_results,
        "raw_classification_no_fe": raw_clf_results,
        "regression": reg_results,
        "actual_vs_predicted_noisy": actual_vs_pred,
        "ocr_noise_sweep": noise_sweep,
        "data_leakage": leakage,
    }

    out_path = os.path.join(os.path.dirname(__file__), "models", "research_metrics.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"Saved research metrics to {out_path}")
    print("\n--- Classification (Noisy OCR) ---")
    for k, v in clf_results.items():
        print(f"{k:22s} | Acc: {v['accuracy']:.4f} | Macro-F1: {v['macro_f1']:.4f}")
    print("\n--- Raw-Feature Classification (No Feature Engineering) ---")
    for k, v in raw_clf_results.items():
        print(f"{k:30s} | Acc: {v['accuracy']:.4f} | Macro-F1: {v['macro_f1']:.4f} | Active: {v['active_raw_features']}/{v['total_raw_features']}")
    print("\n--- Data Leakage Comparison ---")
    print("Leak-Free RF:", leakage["leak_free"]["classification_rf"]["accuracy"], "Macro-F1:", leakage["leak_free"]["classification_rf"]["macro_f1"])
    print("Leaky RF:    ", leakage["leaky"]["classification_rf"]["accuracy"], "Macro-F1:", leakage["leaky"]["classification_rf"]["macro_f1"])
    print("Leak-Free EN RMSE:", leakage["leak_free"]["regression_elastic_net"]["rmse"])
    print("Leaky EN RMSE:    ", leakage["leaky"]["regression_elastic_net"]["rmse"])


if __name__ == "__main__":
    main()
