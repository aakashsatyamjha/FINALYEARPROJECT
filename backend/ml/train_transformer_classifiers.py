"""
Transformer Classification Pipeline: ModernBERT & DeBERTa-v3
Fine-tunes and benchmarks:
1. ModernBERT (answerdotai/ModernBERT-base)
2. DeBERTa-v3 (microsoft/deberta-v3-base)

Classifies food products into: Low Risk, Moderate Risk, High Risk
using product name, category, ingredients list, and nutritional profile text.

Requirements (GPU recommended):
    pip install torch transformers accelerate sentencepiece protobuf scikit-learn pandas numpy
"""

import argparse
import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

CLASS_NAMES = ["Low Risk", "Moderate Risk", "High Risk"]
LABEL2ID = {label: idx for idx, label in enumerate(CLASS_NAMES)}
ID2LABEL = {idx: label for idx, label in enumerate(CLASS_NAMES)}

TRANSFORMER_MODELS = {
    "ModernBERT": "answerdotai/ModernBERT-base",
    "DeBERTa-v3": "microsoft/deberta-v3-base",
}


def build_product_text(row: pd.Series) -> str:
    """Serialize product metadata, ingredients, and nutrition into a single text input."""
    return (
        f"Product: {row['product_name']} | "
        f"Category: {row['category']} | "
        f"Ingredients: {row['ingredients']} | "
        f"Nutrition per 100g: Energy {row['energy_kcal']} kcal, "
        f"Sugar {row['sugar_g']}g, Sodium {row['sodium_mg']}mg, "
        f"Saturated Fat {row['saturated_fat_g']}g, Trans Fat {row['trans_fat_g']}g, "
        f"Protein {row['protein_g']}g, Fiber {row['fiber_g']}g | "
        f"Additives: {row['additives_count']} total, "
        f"{row['artificial_colors_count']} colors, "
        f"{row['artificial_sweeteners_count']} sweeteners, "
        f"{row['preservatives_count']} preservatives."
    )


def train_and_evaluate_transformers(
    epochs: int = 3,
    batch_size: int = 16,
    learning_rate: float = 2e-5,
    max_length: int = 256,
):
    """Fine-tune ModernBERT and DeBERTa-v3 on food_products_dataset.csv."""
    try:
        import torch
        from torch.utils.data import Dataset
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            DebertaV2Tokenizer,
            Trainer,
            TrainingArguments,
        )
    except ImportError as exc:
        print(
            f"[Missing Dependency] {exc}.\n"
            "Install required packages before running transformer training:\n"
            "  pip install torch transformers accelerate sentencepiece protobuf"
        )
        sys.exit(1)

    class FoodTextDataset(Dataset):
        def __init__(self, texts, labels, tokenizer):
            self.encodings = tokenizer(
                texts,
                truncation=True,
                padding=True,
                max_length=max_length,
            )
            self.labels = labels

        def __len__(self):
            return len(self.labels)

        def __getitem__(self, idx):
            item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
            item["labels"] = torch.tensor(self.labels[idx], dtype=torch.long)
            return item

    data_path = os.path.join(os.path.dirname(__file__), "data", "food_products_dataset.csv")
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}.")

    df = pd.read_csv(data_path).dropna(subset=["product_name", "category", "ingredients", "risk_level"])
    texts = df.apply(build_product_text, axis=1).tolist()
    labels = [LABEL2ID[val] for val in df["risk_level"]]

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.20, random_state=42, stratify=labels
    )

    models_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(models_dir, exist_ok=True)

    comparison_results = {}
    best_model_name = None
    best_f1 = -1.0

    for display_name, hf_checkpoint in TRANSFORMER_MODELS.items():
        print(f"\n=== Fine-tuning {display_name} ({hf_checkpoint}) ===")
        if "deberta" in hf_checkpoint.lower():
            tokenizer = DebertaV2Tokenizer.from_pretrained(hf_checkpoint)
        else:
            tokenizer = AutoTokenizer.from_pretrained(hf_checkpoint)
        model = AutoModelForSequenceClassification.from_pretrained(
            hf_checkpoint,
            num_labels=len(CLASS_NAMES),
            id2label=ID2LABEL,
            label2id=LABEL2ID,
        )

        train_ds = FoodTextDataset(X_train, y_train, tokenizer)
        test_ds = FoodTextDataset(X_test, y_test, tokenizer)

        out_dir = os.path.join(
            models_dir, f"{display_name.lower().replace('-', '_')}_classifier"
        )
        training_args = TrainingArguments(
            output_dir=out_dir,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size * 2,
            learning_rate=learning_rate,
            weight_decay=0.01,
            eval_strategy="epoch",
            save_strategy="epoch",
            load_best_model_at_end=True,
            metric_for_best_model="f1",
            fp16=torch.cuda.is_available(),
            logging_steps=50,
            seed=42,
            report_to="none",
        )

        def compute_metrics(eval_pred):
            logits, eval_labels = eval_pred
            preds = np.argmax(logits, axis=-1)
            return {
                "accuracy": float(accuracy_score(eval_labels, preds)),
                "f1": float(f1_score(eval_labels, preds, average="weighted", zero_division=0)),
            }

        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_ds,
            eval_dataset=test_ds,
            compute_metrics=compute_metrics,
        )
        trainer.train()

        pred_output = trainer.predict(test_ds)
        logits = pred_output.predictions
        probs = torch.softmax(torch.tensor(logits), dim=-1).numpy()
        y_pred = np.argmax(probs, axis=-1)
        y_test_arr = np.asarray(y_test)

        acc = float(accuracy_score(y_test_arr, y_pred))
        prec = float(precision_score(y_test_arr, y_pred, average="weighted", zero_division=0))
        rec = float(recall_score(y_test_arr, y_pred, average="weighted", zero_division=0))
        f1 = float(f1_score(y_test_arr, y_pred, average="weighted", zero_division=0))
        macro_auc = float(roc_auc_score(y_test_arr, probs, multi_class="ovr", average="macro"))
        cm = confusion_matrix(y_test_arr, y_pred).tolist()
        report = classification_report(
            y_test_arr, y_pred, target_names=CLASS_NAMES, output_dict=True, zero_division=0
        )

        comparison_results[display_name] = {
            "checkpoint": hf_checkpoint,
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(macro_auc, 4),
            "errors": int(np.sum(y_pred != y_test_arr)),
            "confusion_matrix": cm,
            "classification_report": report,
        }

        print(
            f"{display_name} -> Accuracy: {acc:.4f} | Precision: {prec:.4f} | "
            f"Recall: {rec:.4f} | F1: {f1:.4f} | AUC: {macro_auc:.4f}"
        )

        trainer.save_model(out_dir)
        tokenizer.save_pretrained(out_dir)

        if f1 > best_f1:
            best_f1 = f1
            best_model_name = display_name

    metrics_path = os.path.join(models_dir, "transformer_comparison_metrics.json")
    output_meta = {
        "best_model": best_model_name,
        "class_names": CLASS_NAMES,
        "sample_count": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "models": comparison_results,
    }
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(output_meta, f, indent=2)
    print(f"\nSaved transformer comparison metrics to {metrics_path}")
    return output_meta


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train ModernBERT and DeBERTa-v3 classifiers.")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--max-length", type=int, default=256)
    args = parser.parse_args()
    train_and_evaluate_transformers(
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        max_length=args.max_length,
    )
