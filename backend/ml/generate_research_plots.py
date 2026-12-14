"""
Research Figure Generator (300 DPI, Publication-Ready)
Strictly follows paper formatting rules:
- NO figure title or description text at the top of any figure.
- Generates Figures 2-9 from real code outputs (research_metrics.json & transformer_comparison_metrics.json).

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
from train_models import CLASS_NAMES, FEATURE_COLS, TARGET_COL, add_engineered_features

sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
FIG_DIR = os.path.join(os.path.dirname(__file__), "figures")


def plot_regression_comparison(metrics: dict):
    """Fig 2: Regression Model Performance Comparison (MAE, RMSE, R^2) - No top title."""
    reg = metrics["regression"]
    models = list(reg.keys())
    mae = [reg[m]["noisy_ocr"]["mae"] for m in models]
    rmse = [reg[m]["noisy_ocr"]["rmse"] for m in models]
    r2 = [reg[m]["noisy_ocr"]["r2"] for m in models]

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    palette = sns.color_palette("viridis", len(models))

    for ax, vals, ylabel in zip(axes, [mae, rmse, r2], ["MAE (Lower is Better)", "RMSE (Lower is Better)", "R² Score (Higher is Better)"]):
        bars = ax.bar(range(len(models)), vals, color=palette, edgecolor="black", linewidth=0.7)
        ax.set_xticks(range(len(models)))
        ax.set_xticklabels(models, rotation=20, ha="right")
        ax.set_ylabel(ylabel)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v, f"{v:.3f}", ha="center", va="bottom", fontsize=9)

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


def plot_confusion_matrices(metrics: dict):
    """Fig 4: Classification Confusion Matrices (4 Tabular Models) - No top title."""
    clf = metrics["classification_noisy_ocr"]
    models = list(clf.keys())
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8.5))
    short_labels = ["Low", "Moderate", "High"]

    for ax, name in zip(axes.flat, models):
        cm = np.asarray(clf[name]["confusion_matrix"])
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            cbar=False,
            xticklabels=short_labels,
            yticklabels=short_labels,
            ax=ax,
        )
        ax.set_xlabel(f"Predicted ({name})")
        ax.set_ylabel("Actual")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_confusion_matrices.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_classification_comparison(metrics: dict):
    """Fig 5: Classification Performance (Accuracy, Precision, Recall, Macro-F1) - No top title."""
    clf = metrics["classification_noisy_ocr"]
    rows = []
    for model_name, vals in clf.items():
        for metric_key, label in [
            ("accuracy", "Accuracy"),
            ("precision", "Precision"),
            ("recall", "Recall"),
            ("macro_f1", "Macro-F1"),
        ]:
            rows.append({"Model": model_name, "Metric": label, "Score": vals[metric_key]})
    df_plot = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    sns.barplot(data=df_plot, x="Model", y="Score", hue="Metric", palette="Set2", edgecolor="black", linewidth=0.6, ax=ax)
    ax.set_ylim(0.5, 1.02)
    ax.set_xlabel("")
    ax.set_ylabel("Score")
    ax.legend(loc="lower right", ncol=4, frameon=True)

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
    # Handle 3D array (samples, features, classes) or list of arrays for multiclass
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
    """Fig 7: ModernBERT vs. DeBERTa-v3 Performance Comparison - No top title."""
    t_path = os.path.join(os.path.dirname(__file__), "models", "transformer_comparison_metrics.json")
    if not os.path.exists(t_path):
        print("[Skip Fig 7] transformer_comparison_metrics.json not found. Run transformer training on Colab GPU first.")
        return

    with open(t_path, "r", encoding="utf-8") as f:
        t_data = json.load(f)["models"]

    rows = []
    for name, vals in t_data.items():
        macro_f1 = vals["classification_report"]["macro avg"]["f1-score"]
        for label, score in [
            ("Accuracy", vals["accuracy"]),
            ("Precision", vals["precision"]),
            ("Recall", vals["recall"]),
            ("Macro-F1", macro_f1),
            ("ROC-AUC", vals["roc_auc"]),
        ]:
            rows.append({"Model": name, "Metric": label, "Score": score})

    df_t = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    sns.barplot(data=df_t, x="Metric", y="Score", hue="Model", palette="coolwarm", edgecolor="black", linewidth=0.6, ax=ax)
    ax.set_ylim(0.5, 1.02)
    ax.set_xlabel("")
    ax.set_ylabel("Score")
    ax.legend(loc="lower right", frameon=True)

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
    """Fig 9: Data Leakage Comparison (Leaky vs. Leak-Free) - No top title."""
    leak = metrics["data_leakage"]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4))

    cls_df = pd.DataFrame([
        {"Pipeline": "Leak-Free", "Metric": "Accuracy", "Score": leak["leak_free"]["classification_rf"]["accuracy"]},
        {"Pipeline": "Leaky", "Metric": "Accuracy", "Score": leak["leaky"]["classification_rf"]["accuracy"]},
        {"Pipeline": "Leak-Free", "Metric": "Macro-F1", "Score": leak["leak_free"]["classification_rf"]["macro_f1"]},
        {"Pipeline": "Leaky", "Metric": "Macro-F1", "Score": leak["leaky"]["classification_rf"]["macro_f1"]},
    ])
    sns.barplot(data=cls_df, x="Metric", y="Score", hue="Pipeline", palette=["#2b8cbe", "#e34a33"], edgecolor="black", ax=axes[0])
    axes[0].set_ylim(0.7, 1.02)
    axes[0].set_ylabel("Random Forest Score")
    axes[0].set_xlabel("")

    reg_df = pd.DataFrame([
        {"Pipeline": "Leak-Free", "Metric": "RMSE", "Value": leak["leak_free"]["regression_elastic_net"]["rmse"]},
        {"Pipeline": "Leaky", "Metric": "RMSE", "Value": leak["leaky"]["regression_elastic_net"]["rmse"]},
        {"Pipeline": "Leak-Free", "Metric": "MAE", "Value": leak["leak_free"]["regression_elastic_net"]["mae"]},
        {"Pipeline": "Leaky", "Metric": "MAE", "Value": leak["leaky"]["regression_elastic_net"]["mae"]},
    ])
    sns.barplot(data=reg_df, x="Metric", y="Value", hue="Pipeline", palette=["#2b8cbe", "#e34a33"], edgecolor="black", ax=axes[1])
    axes[1].set_ylabel("Elastic Net Error (Lower = Optimistically Biased)")
    axes[1].set_xlabel("")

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
    plot_confusion_matrices(metrics)
    plot_classification_comparison(metrics)
    plot_shap_summary()
    plot_transformer_comparison()
    plot_ocr_noise_robustness(metrics)
    plot_data_leakage_comparison(metrics)
    print(f"Generated figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
