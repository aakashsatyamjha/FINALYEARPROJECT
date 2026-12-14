# 3. Backend Setup, API Reference & Core Services
## FoodGuard AI — FastAPI, Computer Vision, ML & Decision Engine

---

## 1. Overview & Tech Stack
The backend is an asynchronous Python REST API built with **FastAPI** and **Uvicorn**. It orchestrates computer vision OCR, barcode resolution, 300-record regulatory cross-matching, Scikit-Learn ML risk classification, consumer allergen profiling, and database persistence.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Web Framework** | `FastAPI 2.0.0` | REST endpoints, Pydantic validation, CORS middleware, OpenAPI docs |
| **ASGI Server** | `Uvicorn` | Runs app locally on `http://127.0.0.1:8000` |
| **Computer Vision & OCR** | `OpenCV (cv2)` + `PaddleOCR` + `PyTesseract` | CLAHE contrast, bilateral denoising, text extraction |
| **Machine Learning** | `Scikit-Learn` (`GradientBoostingClassifier`, etc.) | 3-class risk prediction (`Low`, `Moderate`, `High Risk`) |
| **Persistence** | `SQLAlchemy` (SQLite / PostgreSQL) + `PyMongo` | Scan history storage |
| **Serverless Entry** | `api/index.py` | Exposes `backend.app.main.app` for Vercel / cloud deployment |

---

## 2. Backend Folder Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                          # FastAPI app, CORS, table creation & all REST routes
│   ├── database.py                      # SQLAlchemy engine (SQLite / Supabase PostgreSQL)
│   ├── models.py                        # ScanRecord ORM model
│   ├── mongo_db.py                      # Optional MongoDB Atlas connector & fallback
│   ├── schemas.py                       # Pydantic request & response models
│   └── services/
│       ├── ocr_service.py               # OpenCV CLAHE + PaddleOCR + Tesseract fallback
│       ├── openfoodfacts_service.py     # 38-item offline catalog + OpenFoodFacts API
│       ├── dataset_service.py           # 300-record CSV loader & INS/E-number matcher
│       ├── ingredient_intelligence.py   # 39-ingredient knowledge base & 5-country metadata
│       ├── adulteration_service.py      # Chemical dye & toxic adulterant regex screener
│       ├── regulatory_service.py        # Country compliance & cross-country comparison
│       ├── consumer_service.py          # Allergen & chronic condition (diabetes/BP) rules
│       ├── decision_engine.py           # Master 4-pillar evaluation & workflow pipeline
│       └── chat_service.py              # Context-aware ingredient Q&A chatbot
└── ml/
    ├── predict.py                       # Loads trained ML model & runs inference
    ├── data/food_products_dataset.csv   # 3,500-row ML dataset
    └── models/model_comparison_metrics.json  # Saved benchmark metrics (99.86% best accuracy)
```

---

## 3. How to Set Up & Run the Backend

### Option A: Run Backend Only
```powershell
cd C:\Users\lapto\Desktop\FINALYEARPROJECT
python -m uvicorn backend.app.main:app --reload --port 8000
```
* **API Base URL:** `http://127.0.0.1:8000`
* **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`

### Option B: Run Full Stack (Backend + Frontend)
Run `.\start_project.bat` from the project root to launch both FastAPI (`8000`) and Vite (`3000`) in separate windows.

---

## 4. Complete REST API Endpoints (`backend/app/main.py`)

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Returns service health, DB mode, ingredient count (`39`), and country count (`5`) |
| `GET` | `/api/samples` | Returns curated sample barcodes for quick UI testing |
| `GET` | `/api/barcode/{code}?country=IN` | Looks up barcode (local catalog / OpenFoodFacts), runs 4-pillar evaluation, saves to DB |
| `GET` | `/api/barcode/{code}/workflow` | Runs step-by-step workflow pipeline trace for a barcode |
| `POST` | `/api/analyze` & `/api/analyze/full` | Evaluates manual ingredient text & nutrition JSON, saves to DB |
| `POST` | `/api/analyze/workflow` | Runs workflow pipeline trace for manual input |
| `POST` | `/api/ocr/extract` | Accepts uploaded image (`UploadFile`), runs OpenCV + OCR, returns raw & cleaned text |
| `POST` | `/api/ocr/analyze` | Extracts text from uploaded label image, runs full safety evaluation, saves to DB |
| `GET` | `/api/ingredients?query=...` | Lists or searches the standardized ingredient intelligence database |
| `GET` | `/api/ingredients/{ingredient_id}` | Returns full details for a single ingredient/INS code |
| `GET` | `/api/regulatory/countries` | Lists supported regulatory jurisdictions (`IN`, `US`, `EU`, `DE`, `UK`) |
| `GET` | `/api/regulatory/compare/{ingredient_id}` | Builds side-by-side cross-country regulatory comparison |
| `GET` | `/api/consumer/rules` | Returns dietary & allergen evaluation rules |
| `POST` | `/api/consumer/evaluate` | Evaluates ingredient suitability against user preferences & custom thresholds |
| `POST` | `/api/chat` | Processes chatbot query using active UI tab and current scan context |
| `GET` | `/api/history?limit=50` | Returns scan history from MongoDB Atlas (if connected) or SQLite/PostgreSQL |
| `GET` | `/api/history/{record_id}` | Re-evaluates and returns full detailed report for a saved scan record |

---

## 5. Core Processing Pipelines

### A. OCR & Computer Vision (`backend/app/services/ocr_service.py`)
1. `preprocess_image_cv(image_bytes)` converts image to grayscale, upscales if width `< 900px` (`cv2.INTER_CUBIC`), applies **CLAHE** (`clipLimit=2.5, tileGridSize=(8, 8)`), and smooths noise with `cv2.bilateralFilter(..., 9, 75, 75)`.
2. `extract_text_from_image(image_bytes)` uses a **3-tier fault-tolerant chain**:
   - **Tier 1:** `PaddleOCR(use_angle_cls=True, lang='en')` if installed and supported on the Python runtime.
   - **Tier 2:** `PyTesseract` (`--oem 3 --psm 6`) with adaptive Gaussian thresholding.
   - **Tier 3:** Standardized fallback text for valid unreadable test snapshots so demos never crash.
3. `clean_ocr_text()` normalizes punctuation and isolates text after `Ingredients:`, `Composition:`, or `Contains:`.

### B. 4-Pillar Decision Engine (`backend/app/services/decision_engine.py`)
`run_multi_criteria_evaluation(...)` coordinates all 4 pillars without short-circuiting:
1. **Ingredient & Dataset Normalization:** Matches standardized ingredients and cross-references `dataset/300_packaged_food_dataset.csv` via `dataset_service.py`.
2. **Adulteration Screening (`adulteration_service.py`):** Scans for synthetic dyes and industrial adulterants (e.g., Metanil Yellow, Sudan dyes, Titanium Dioxide).
3. **ML Risk Classification (`backend/ml/predict.py`):** Computes risk tier and confidence probabilities using 15 nutritional & additive features (Gradient Boosting: **99.86% accuracy** on 700 test samples).
4. **Regulatory & Consumer Intelligence (`regulatory_service.py` & `consumer_service.py`):** Audits compliance for the selected country and flags allergens / diabetic / hypertensive risks.
