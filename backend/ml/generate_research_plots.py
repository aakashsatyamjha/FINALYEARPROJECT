"""
Research Figure Generator (300 DPI, Publication-Ready)
Strictly follows mentor/IEEE formatting rules:
- NO figure title or description text at the top of any figure.
- Avoids repetitive bar plots: uses horizontal lollipop/dot-stem plots,
  side-by-side normalized confusion matrices (ModernBERT & DeBERTa-v3 only),
  connected dumbbell plots, and multi-line robustness curves.

Requirements:
    pip install matplotlib seaborn shap numpy pandas scikit-learn
"""

import json
import os
import sys
import numpy as np
import pandas as pd

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns
except ImportError as exc:
    print(f"[Missing Dependency] {exc}. Install with: pip install matplotlib seaborn")
    sys.exit(1)

sys.path.insert(0, os.path.dirname(__file__))
from train_models import FEATURE_COLS, TARGET_COL, add_engineered_features

sns.set_theme(style="whitegrid", context="paper", font_scale=1.12)
FIG_DIR = os.path.join(os.path.dirname(__file__), "figures")


def _horizontal_lollipop_panel(ax, labels, values, xlabel, color, xlim=None):
    """Draw a clean horizontal lollipop (stem + dot) plot on a single axis."""
    y_pos = np.arange(len(labels))
    x_start = xlim[0] if xlim else 0.0
    ax.hlines(y=y_pos, xmin=x_start, xmax=values, color=color, alpha=0.65, linewidth=2.2)
    ax.scatter(values, y_pos, color=color, s=70, zorder=3, edgecolors="black", linewidth=0.6)
    for y, v in zip(y_pos, values):
        ax.text(v, y + 0.18, f"{v:.4f}", va="bottom", ha="center", fontsize=8.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    if xlim:
        ax.set_xlim(xlim)
    ax.grid(axis="x", linestyle="--", alpha=0.5)


def plot_regression_comparison(metrics: dict):
    """Fig 2: Regression Comparison via Horizontal Lollipop Plots (MAE, RMSE, R^2) - No top title."""
    reg = metrics["regression"]
    models = list(reg.keys())
    mae = [reg[m]["noisy_ocr"]["mae"] for m in models]
    rmse = [reg[m]["noisy_ocr"]["rmse"] for m in models]
    r2 = [reg[m]["noisy_ocr"]["r2"] for m in models]

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.8), sharey=True)
    _horizontal_lollipop_panel(axes[0], models, mae, "MAE (Lower is Better)", "#1f77b4", xlim=(7.4, 7.75))
    _horizontal_lollipop_panel(axes[1], models, rmse, "RMSE (Lower is Better)", "#d95f02", xlim=(12.2, 12.4))
    _horizontal_lollipop_panel(axes[2], models, r2, "R² Score (Higher is Better)", "#2ca02c", xlim=(0.878, 0.883))

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_regression_comparison.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_actual_vs_predicted(metrics: dict):
    """Fig 3: Actual vs. Predicted Quality Score Plot (OLS vs. Elastic Net) - No top title."""
    avp = metrics["actual_vs_predicted_noisy"]
    y_true = np.asarray(avp["y_true"])
    y_ols = np.asarray(avp["OLS Linear"])
    y_en = np.asarray(avp["Elastic Net (L1+L2)"])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, y_pred, label, color in zip(
        axes,
        [y_ols, y_en],
        ["OLS Linear Regression", "Elastic Net (L1 + L2)"],
        ["#d95f02", "#1b9e77"],
    ):
        ax.scatter(y_true, y_pred, alpha=0.45, s=22, color=color, edgecolors="none", label=label)
        lims = [0, 105]
        ax.plot(lims, lims, "k--", linewidth=1.2, label="Ideal (y = x)")
        ax.set_xlim(lims)
        ax.set_ylim(lims)
        ax.set_xlabel("Actual Quality Score")
        ax.legend(loc="upper left", frameon=True)
    axes[0].set_ylabel("Predicted Quality Score")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_actual_vs_predicted.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_confusion_matrices():
    """Fig 4: Side-by-Side Normalized Confusion Matrices for ModernBERT & DeBERTa-v3 Only - No top title."""
    t_path = os.path.join(os.path.dirname(__file__), "models", "transformer_comparison_metrics.json")
    if not os.path.exists(t_path):
        print("[Skip Fig 4] transformer_comparison_metrics.json not found. Run transformer training or place JSON in models/.")
        return

    with open(t_path, "r", encoding="utf-8") as f:
        t_data = json.load(f)["models"]

    models = [m for m in ["ModernBERT", "DeBERTa-v3"] if m in t_data]
    fig, axes = plt.subplots(1, len(models), figsize=(10.5, 4.4))
    if len(models) == 1:
        axes = [axes]
    short_labels = ["Low Risk", "Moderate Risk", "High Risk"]

    for ax, name in zip(axes, models):
        cm = np.asarray(t_data[name]["confusion_matrix"], dtype=float)
        cm_norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1.0)
        sns.heatmap(
            cm_norm,
            annot=True,
            fmt=".2f",
            cmap="Blues",
            vmin=0.0,
            vmax=1.0,
            cbar=True,
            xticklabels=short_labels,
            yticklabels=short_labels,
            ax=ax,
        )
        ax.set_xlabel(f"Predicted Label ({name})")
        ax.set_ylabel("True Label")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_confusion_matrices.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_classification_comparison(metrics: dict):
    """Fig 5: Classification Comparison via 4-Panel Horizontal Lollipop Plots - No top title."""
    combined = {}
    for k, v in metrics.get("raw_classification_no_fe", {}).items():
        combined[k] = v
    for k, v in metrics["classification_noisy_ocr"].items():
        combined[k] = v

    t_path = os.path.join(os.path.dirname(__file__), "models", "transformer_comparison_metrics.json")
    if os.path.exists(t_path):
        with open(t_path, "r", encoding="utf-8") as f:
            t_data = json.load(f)["models"]
        for name, vals in t_data.items():
            combined[name] = {
                "accuracy": vals["accuracy"],
                "precision": vals["precision"],
                "recall": vals["recall"],
                "macro_f1": vals["classification_report"]["macro avg"]["f1-score"],
            }

    labels = list(combined.keys())
    acc = [combined[m]["accuracy"] for m in labels]
    prec = [combined[m]["precision"] for m in labels]
    rec = [combined[m]["recall"] for m in labels]
    mf1 = [combined[m]["macro_f1"] for m in labels]

    fig, axes = plt.subplots(1, 4, figsize=(16, 4.6), sharey=True)
    _horizontal_lollipop_panel(axes[0], labels, acc, "Accuracy", "#1f77b4", xlim=(0.82, 1.01))
    _horizontal_lollipop_panel(axes[1], labels, prec, "Weighted Precision", "#ff7f0e", xlim=(0.82, 1.01))
    _horizontal_lollipop_panel(axes[2], labels, rec, "Weighted Recall", "#2ca02c", xlim=(0.82, 1.01))
    _horizontal_lollipop_panel(axes[3], labels, mf1, "Macro-F1", "#9467bd", xlim=(0.82, 1.01))

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_classification_comparison.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_shap_summary():
    """Fig 6: SHAP Summary Plot (Random Forest) - No top title."""
    try:
        import shap
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
    except ImportError:
        print("[Skip Fig 6] shap is not installed. Run: pip install shap")
        return

    data_path = os.path.join(os.path.dirname(__file__), "data", "food_products_dataset.csv")
    df = pd.read_csv(data_path).dropna(subset=FEATURE_COLS + [TARGET_COL])
    ext_cols = FEATURE_COLS + ["sugar_to_fiber_ratio", "additive_density", "bad_fat_index"]
    X = add_engineered_features(df[FEATURE_COLS])[ext_cols]
    y = df[TARGET_COL]
    X_train, X_test, y_train, _ = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

    rf = RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42)
    rf.fit(X_train, y_train)

    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X_test.iloc[:250])
    if isinstance(shap_values, list):
        vals = shap_values[2] if len(shap_values) > 2 else shap_values[0]
    elif shap_values.ndim == 3:
        vals = shap_values[:, :, 2]
    else:
        vals = shap_values

    plt.figure(figsize=(9, 5.5))
    shap.summary_plot(vals, X_test.iloc[:250], show=False)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig6_shap_summary.png"), dpi=300, bbox_inches="tight")
    plt.close()


def plot_transformer_comparison():
    """Fig 7: ModernBERT vs. DeBERTa-v3 Connected Dumbbell Comparison - No top title."""
    t_path = os.path.join(os.path.dirname(__file__), "models", "transformer_comparison_metrics.json")
    if not os.path.exists(t_path):
        print("[Skip Fig 7] transformer_comparison_metrics.json not found. Run transformer training on Colab GPU first.")
        return

    with open(t_path, "r", encoding="utf-8") as f:
        t_data = json.load(f)["models"]

    if "ModernBERT" not in t_data or "DeBERTa-v3" not in t_data:
        return

    mb = t_data["ModernBERT"]
    db = t_data["DeBERTa-v3"]
    metric_labels = [
        "Accuracy",
        "Weighted Precision",
        "Macro-F1",
        "Macro ROC-AUC",
        "Low Risk F1",
        "Moderate Risk F1",
        "High Risk F1",
    ]
    mb_vals = [
        mb["accuracy"],
        mb["precision"],
        mb["classification_report"]["macro avg"]["f1-score"],
        mb["roc_auc"],
        mb["classification_report"]["Low Risk"]["f1-score"],
        mb["classification_report"]["Moderate Risk"]["f1-score"],
        mb["classification_report"]["High Risk"]["f1-score"],
    ]
    db_vals = [
        db["accuracy"],
        db["precision"],
        db["classification_report"]["macro avg"]["f1-score"],
        db["roc_auc"],
        db["classification_report"]["Low Risk"]["f1-score"],
        db["classification_report"]["Moderate Risk"]["f1-score"],
        db["classification_report"]["High Risk"]["f1-score"],
    ]

    y_pos = np.arange(len(metric_labels))
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    for y, v1, v2 in zip(y_pos, mb_vals, db_vals):
        ax.plot([v1, v2], [y, y], color="gray", linewidth=2.0, alpha=0.6, zorder=1)
    ax.scatter(mb_vals, y_pos, color="#1f77b4", s=85, label="ModernBERT-base", zorder=3, edgecolors="black")
    ax.scatter(db_vals, y_pos, color="#d95f02", s=85, marker="D", label="DeBERTa-v3-base", zorder=3, edgecolors="black")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(metric_labels)
    ax.invert_yaxis()
    ax.set_xlim(0.90, 1.005)
    ax.set_xlabel("Score")
    ax.legend(loc="lower left", frameon=True)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig7_modernbert_vs_deberta.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_ocr_noise_robustness(metrics: dict):
    """Fig 8: OCR Noise Robustness Comparison (0%-40% Noise) - No top title."""
    sweep = metrics["ocr_noise_sweep"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))

    for name, pts in sweep["regression"].items():
        axes[0].plot([p["noise_pct"] for p in pts], [p["rmse"] for p in pts], marker="o", linewidth=2, label=name)
    axes[0].set_xlabel("OCR Nutrient Noise Level (%)")
    axes[0].set_ylabel("Regression RMSE (Lower is Better)")
    axes[0].legend(frameon=True)

    for name, pts in sweep["classification"].items():
        axes[1].plot([p["noise_pct"] for p in pts], [p["macro_f1"] for p in pts], marker="s", linewidth=2, label=name)
    axes[1].set_xlabel("OCR Nutrient Noise Level (%)")
    axes[1].set_ylabel("Classification Macro-F1 (Higher is Better)")
    axes[1].legend(frameon=True)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig8_ocr_noise_robustness.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_data_leakage_comparison(metrics: dict):
    """Fig 9: Data Leakage Comparison via Connected Dumbbell Plot - No top title."""
    leak = metrics["data_leakage"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))

    # Panel 1: Classification (Accuracy, Macro-F1)
    cls_labels = ["RF Accuracy", "RF Macro-F1"]
    lf_cls = [leak["leak_free"]["classification_rf"]["accuracy"], leak["leak_free"]["classification_rf"]["macro_f1"]]
    lk_cls = [leak["leaky"]["classification_rf"]["accuracy"], leak["leaky"]["classification_rf"]["macro_f1"]]
    y_cls = np.arange(len(cls_labels))
    for y, v1, v2 in zip(y_cls, lf_cls, lk_cls):
        axes[0].plot([v1, v2], [y, y], color="gray", linewidth=2.2, alpha=0.7)
        axes[0].text((v1 + v2) / 2, y - 0.14, f"+{(v2 - v1) * 100:.2f}%", ha="center", fontsize=8.5, color="#b2182b")
    axes[0].scatter(lf_cls, y_cls, color="#2b8cbe", s=90, label="Leak-Free (Valid)", zorder=3, edgecolors="black")
    axes[0].scatter(lk_cls, y_cls, color="#e34a33", s=90, marker="s", label="Leaky (Biased)", zorder=3, edgecolors="black")
    axes[0].set_yticks(y_cls)
    axes[0].set_yticklabels(cls_labels)
    axes[0].set_ylim(-0.6, 1.6)
    axes[0].set_xlim(0.94, 0.99)
    axes[0].set_xlabel("Classification Score")
    axes[0].legend(loc="lower right", frameon=True)

    # Panel 2: Regression (Elastic Net RMSE, MAE)
    reg_labels = ["Elastic Net RMSE", "Elastic Net MAE"]
    lf_reg = [leak["leak_free"]["regression_elastic_net"]["rmse"], leak["leak_free"]["regression_elastic_net"]["mae"]]
    lk_reg = [leak["leaky"]["regression_elastic_net"]["rmse"], leak["leaky"]["regression_elastic_net"]["mae"]]
    y_reg = np.arange(len(reg_labels))
    for y, v1, v2 in zip(y_reg, lf_reg, lk_reg):
        axes[1].plot([v2, v1], [y, y], color="gray", linewidth=2.2, alpha=0.7)
        axes[1].text((v1 + v2) / 2, y - 0.14, f"-{v1 - v2:.3f}", ha="center", fontsize=8.5, color="#b2182b")
    axes[1].scatter(lf_reg, y_reg, color="#2b8cbe", s=90, label="Leak-Free (Valid)", zorder=3, edgecolors="black")
    axes[1].scatter(lk_reg, y_reg, color="#e34a33", s=90, marker="s", label="Leaky (Biased)", zorder=3, edgecolors="black")
    axes[1].set_yticks(y_reg)
    axes[1].set_yticklabels(reg_labels)
    axes[1].set_ylim(-0.6, 1.6)
    axes[1].set_xlabel("Regression Error (Lower = Optimistically Biased)")
    axes[1].legend(loc="lower right", frameon=True)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig9_data_leakage_comparison.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    m_path = os.path.join(os.path.dirname(__file__), "models", "research_metrics.json")
    if not os.path.exists(m_path):
        raise FileNotFoundError(f"Run research_experiments.py first to generate {m_path}")

    with open(m_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    plot_regression_comparison(metrics)
    plot_actual_vs_predicted(metrics)
    plot_confusion_matrices()
    plot_classification_comparison(metrics)
    plot_shap_summary()
    plot_transformer_comparison()
    plot_ocr_noise_robustness(metrics)
    plot_data_leakage_comparison(metrics)
    print(f"Generated figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
