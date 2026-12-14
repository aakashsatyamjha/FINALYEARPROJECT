# FoodGuard Research Experiments & Methodology Documentation (Phase 1)

## 1. Overview & Research Objectives
This phase implements the complete experimental, statistical, and plotting pipeline required for the FoodGuard research paper:
- **Regression Task:** Predicting continuous food `quality_score` (5–99) using **Ordinary Least Squares (OLS)**, **Ridge (`RidgeCV`)**, **Lasso (`LassoCV`)**, and **Elastic Net (`ElasticNetCV`)**.
- **Classification Task:** Predicting 3-class `risk_level` (`Low Risk`, `Moderate Risk`, `High Risk`) using **Logistic Regression**, **Decision Tree**, **Random Forest**, and **Gradient Boosting**, alongside **ModernBERT** (`answerdotai/ModernBERT-base`) and **DeBERTa-v3** (`microsoft/deberta-v3-base`).
- **Robustness & Integrity Studies:** Multi-level **OCR Noise Robustness Sweep** (`0%–40%`) and **Data Leakage Comparison** (Leaky vs. Leak-Free preprocessing).
- **Publication-Ready Plotting:** Automated 300-DPI figure generation with **no titles at the top of any figure**, ready for Google Colab T4 GPU execution.

---

## 2. Dataset & Experimental Setup
- **Dataset:** `backend/ml/data/food_products_dataset.csv` (`3,500` food product records).
- **Split:** Stratified `80/20` split (`2,800` training / `700` holdout test) with `random_state=42`.
- **Features (`15` total):**
  - *Raw Nutrients (7):* `energy_kcal`, `sugar_g`, `sodium_mg`, `saturated_fat_g`, `trans_fat_g`, `protein_g`, `fiber_g`
  - *OCR Additive & Adulteration Flags (5):* `additives_count`, `artificial_colors_count`, `artificial_sweeteners_count`, `preservatives_count`, `is_suspected_adulterant`
  - *Engineered Domain Features (3):* `sugar_to_fiber_ratio`, `additive_density`, `bad_fat_index`
- **Scaling:** `StandardScaler` fitted strictly on the `2,800` training rows (in the leak-free pipeline) to ensure uniform L1/L2 regularization across features of different scales.
- **OCR Noise Simulation:** Holdout test inputs are perturbed with $\pm 25\%$ multiplicative nutrient noise and $8\%$ additive/adulterant flag flip noise (and swept from `0%` to `40%` in the robustness study).

---

## 3. Implemented Codebase Files

| File | Purpose |
| :--- | :--- |
| `backend/ml/train_models.py` | Trains and benchmarks Logistic Regression, Decision Tree, Random Forest, and Gradient Boosting; saves `best_food_quality_model.joblib`. |
| `backend/ml/train_regression_models.py` | Benchmarks OLS, RidgeCV, LassoCV, and ElasticNetCV on `quality_score`; saves `lasso_quality_score_model.joblib` and `best_regression_model.joblib`. |
| `backend/ml/research_experiments.py` | Runs Macro-F1 classification, regression comparison, `0%–40%` OCR noise robustness sweep, and Data Leakage comparison; outputs `research_metrics.json`. |
| `backend/ml/train_transformer_classifiers.py` | Fine-tunes `answerdotai/ModernBERT-base` and `microsoft/deberta-v3-base` on serialized product/ingredient text (to be executed on Colab T4 GPU). |
| `backend/ml/generate_research_plots.py` | Generates 300-DPI PNG figures (`fig2`–`fig9`) with **no top titles** from `research_metrics.json`, `transformer_comparison_metrics.json`, and SHAP. |
| `backend/ml/FoodGuard_Colab_Research_Pipeline.ipynb` | Self-contained Google Colab notebook to run all experiments, ModernBERT/DeBERTa-v3, SHAP, and export all figures as `foodguard_research_figures.zip`. |
| `backend/ml/predict.py` | Live inference engine using **Random Forest** for `risk_level` and **LassoCV** for `quality_score`. |

---

## 4. Observed Experimental Results (Executed Locally)

### 4.1 Regression Performance (`quality_score`)
Evaluated on `700` holdout test samples (`Clean` vs. `Noisy OCR` at $\pm 25\%$ nutrient / $8\%$ flag noise):

| Model | Clean $R^2$ | Clean RMSE | Clean MAE | Noisy OCR $R^2$ | Noisy OCR RMSE | Noisy OCR MAE | Active Features |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **OLS Linear** | `0.9682` | `6.3380` | `4.6985` | `0.8797` | `12.3389` | `7.6304` | `15 / 15` |
| **Ridge (L2)** | **`0.9683`** | **`6.3378`** | **`4.6932`** | `0.8803` | `12.3067` | `7.6120` | `15 / 15` |
| **Lasso (L1)** | `0.9681` | `6.3502` | `4.6965` | **`0.8807`** | `12.2866` | `7.5945` | `12 / 15` |
| **Elastic Net (L1+L2)** | `0.9681` | `6.3497` | `4.6956` | **`0.8807`** | **`12.2830`** | **`7.5928`** | `12 / 15` |

**Key Findings:**
- **Multicollinearity & Sparsity:** `LassoCV` and `ElasticNetCV` automatically zeroed out `3` redundant features (`saturated_fat_g`, `artificial_colors_count`, `additive_density`) whose signal is already captured by `bad_fat_index`, `additives_count`, and `preservatives_count`.
- **Noise Robustness:** Under OCR noise, **Elastic Net** achieved the lowest RMSE (`12.2830`) and MAE (`7.5928`), outperforming unregularized OLS (`12.3389` RMSE).

### 4.2 Classification Performance (`risk_level` under Noisy OCR)

| Model | Accuracy | Macro-F1 |
| :--- | :---: | :---: |
| **Logistic Regression** | `0.9257` | `0.9201` |
| **Decision Tree** | `0.9243` | `0.9169` |
| **Random Forest** | **`0.9629`** | **`0.9592`** |
| **Gradient Boosting** | `0.9229` | `0.9152` |

### 4.3 OCR Noise Robustness Sweep (`0%` to `40%`)
- **Regression RMSE (OLS vs. Elastic Net):**
  - `0%` noise: OLS `6.3380` vs. Elastic Net `6.3497`
  - `10%` noise: OLS `9.2066` vs. Elastic Net `9.1782`
  - `20%` noise: OLS `11.7132` vs. Elastic Net `11.6597`
  - `30%` noise: OLS `12.7736` vs. Elastic Net `12.7135`
  - `40%` noise: OLS `14.2663` vs. Elastic Net `14.1918`
  - Elastic Net consistently outperforms OLS across all noisy regimes (`10%–40%`).
- **Random Forest Classification Macro-F1:**
  - `0%`: `0.9967` $\rightarrow$ `10%`: `0.9856` $\rightarrow$ `20%`: `0.9670` $\rightarrow$ `30%`: `0.9528` $\rightarrow$ `40%`: `0.9332`.

### 4.4 Data Leakage Comparison
Comparing a **Leak-Free Pipeline** (scaler and models fitted strictly on `X_train`) against a **Leaky Pipeline** (global scaler fitted on full dataset + `30%` test leakage into training):

| Pipeline | Random Forest Accuracy | Random Forest Macro-F1 | Elastic Net RMSE |
| :--- | :---: | :---: | :---: |
| **Leak-Free (Valid)** | `0.9629` | `0.9592` | `12.2833` |
| **Leaky (Biased)** | `0.9800` | `0.9792` | `11.6561` |

This demonstrates that data leakage artificially inflates Random Forest Accuracy by `+1.71%` (`+2.00%` Macro-F1) and optimistically lowers Elastic Net RMSE by `0.6272`, validating the necessity of strict train/test isolation.

---

## 5. Phase 2: Running in Google Colab (T4 GPU) to Generate All Paper Figures
1. Open `backend/ml/FoodGuard_Colab_Research_Pipeline.ipynb` in Google Colab and set **Runtime → Change runtime type → T4 GPU**.
2. Run all cells and upload `backend/ml/data/food_products_dataset.csv` along with:
   - `backend/ml/train_models.py`
   - `backend/ml/research_experiments.py`
   - `backend/ml/train_transformer_classifiers.py`
   - `backend/ml/generate_research_plots.py`
3. Colab will execute all experiments, fine-tune **ModernBERT** and **DeBERTa-v3**, compute **SHAP** values, and download `foodguard_research_figures.zip` containing Figures 2–9 (300 DPI PNGs, with **zero top titles**).
