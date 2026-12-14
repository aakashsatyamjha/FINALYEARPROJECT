# 2. Database Setup & Architecture (Local & Global)
## FoodGuard AI — Relational, NoSQL, Catalog & Dataset Mapping

---

## 1. Multi-Layer Database & Data Architecture

FoodGuard AI uses a **hybrid local + cloud database architecture** combined with **in-memory indexed regulatory CSV datasets** and a **live global product API**:

| Layer | Local Mode (Default / Offline) | Global / Cloud Mode (Production) | Purpose |
| :--- | :--- | :--- | :--- |
| **Relational DB** | SQLite (`backend/db/food_quality.db`) | Supabase / PostgreSQL (`DATABASE_URL`) | Primary persistence of `scan_history` records |
| **NoSQL DB** | Automatic fallback to SQLite | MongoDB Atlas (`MONGODB_URI`) | Cloud document storage for `scan_history` |
| **Product Catalog** | `OFFLINE_PRODUCT_CATALOG` (38 items) | Open Food Facts Global REST API | Barcode-to-ingredient & nutrition lookup |
| **Regulatory & Hazard Data** | Local CSVs in `dataset/` | Standardized against FSSAI, US FDA, EU EFSA, FSANZ, Codex INS | Cross-border legal status & hazard screening |

---

## 2. Relational Database Setup (`backend/app/database.py` & `models.py`)

### How Configuration Works (`database.py`)
1. Automatically creates `backend/db/` if it does not exist.
2. Reads `DATABASE_URL` or `SUPABASE_DB_URL` from environment variables.
3. **If no cloud URL is set**, it defaults to local SQLite:
   ```python
   sqlite:///<project_root>/backend/db/food_quality.db
   ```
4. **If a cloud URL is set** (e.g., Supabase PostgreSQL), it automatically normalizes `postgres://` to `postgresql://` for SQLAlchemy and opens a pooled connection (`pool_pre_ping=True`).
5. On startup, `backend/app/main.py` executes `Base.metadata.create_all(bind=engine)` to create tables automatically.

### Schema: `scan_history` Table (`models.py` -> `ScanRecord`)
| Column | Type | Details |
| :--- | :--- | :--- |
| `id` | `Integer` | Primary key, indexed |
| `product_name` | `String(255)` | Product title |
| `brand` | `String(255)` | Manufacturer / brand |
| `barcode` | `String(64)` | Indexed GTIN / EAN / UPC code (nullable) |
| `scan_type` | `String(64)` | `'barcode'`, `'ocr'`, `'manual'` |
| `category` | `String(128)` | Food category |
| `quality_score` | `Integer` | Computed 0–100 safety score |
| `risk_level` | `String(64)` | Final verdict / risk tier |
| `ingredients` | `Text` | Comma-separated parsed ingredients |
| `adulteration_flags` | `Text` | JSON string of adulteration indicators |
| `concerning_additives` | `Text` | JSON string of flagged additives |
| `allergens` | `Text` | JSON string of detected allergens |
| `nutritional_data` | `Text` | JSON string of nutrition metrics |
| `image_url` | `String(512)` | Product image URL (optional) |
| `explanation` | `Text` | Final decision explanation |
| `created_at` | `DateTime` | UTC timestamp |

---

## 3. Cloud NoSQL Setup: MongoDB Atlas (`backend/app/mongo_db.py`)

### How Configuration Works
1. Loads `.env` via `python-dotenv` and reads:
   - `MONGODB_URI`: MongoDB Atlas connection string
   - `MONGODB_DB_NAME`: Defaults to `food_quality_db`
2. **Fault-Tolerant Connection (`get_mongo_db`):**
   - Uses `pymongo.MongoClient(MONGODB_URI, serverSelectionTimeoutMS=4000)` and sends a `ping` command.
   - If `MONGODB_URI` is empty or connection fails, it prints a notice and **silently falls back to SQLite** so the app never crashes.
3. **Collection Used:** `scan_history`
   - `save_mongo_scan(record)` inserts a scan document.
   - `get_mongo_history(limit=50)` sorts by `created_at` descending and converts `_id` to string `id`.
   - In `GET /api/history` (`main.py`), if `is_mongo_connected()` is `True` and returns records, it serves from MongoDB Atlas; otherwise it queries SQLite/PostgreSQL.

---

## 4. How Local & Global Product Lookup Works (`openfoodfacts_service.py`)

When a user scans a barcode (`GET /api/barcode/{code}`):
1. **Local Catalog Check (Priority 1):** Checks `OFFLINE_PRODUCT_CATALOG` (38 pre-curated popular Indian & global packaged foods across Safe, Low, Moderate, High, and Banned tiers, e.g., Amul Ghee, Parle-G, Tata Salt).
2. **Global Open Food Facts API (Priority 2):** If not in the local catalog, queries `https://world.openfoodfacts.org/api/v2/product/{barcode}.json` via `requests`.
3. **Graceful Fallback (Priority 3):** If both miss (e.g., offline + unknown barcode), `main.py` synthesizes a baseline packaged food record so the pipeline still executes cleanly without throwing a 500 error.

---

## 5. How Local & Global Regulatory Datasets Map (`dataset/` & `dataset_service.py`)

### Dataset Files in `dataset/`
1. **`dataset/300_packaged_food_dataset.csv`** (300 records): Maps food items and additives across **Codex INS**, **EU E-Numbers**, **India FSSAI**, **US FDA**, **EU EFSA**, and **Australia/NZ FSANZ**.
2. **`dataset/restricted_substances_hazards_dataset.csv`** (40+ substances, also mirrored in `.json` and `frontend/src/data/restricted_substances_hazards.json`): Detailed organ toxicity, mechanisms, statutory citations, and safer permitted alternatives.
3. **`dataset/food_products_dataset.csv`** (3,500 records, also in `backend/ml/data/`): ML training and evaluation dataset with 15 features and `Low Risk` / `Moderate Risk` / `High Risk` labels.

### How `dataset_service.py` Maps Local Input to Global Rules
1. On load, `load_dataset()` reads `dataset/300_packaged_food_dataset.csv` and builds two $O(1)$ in-memory hash indices:
   - `_INS_INDEX`: Normalized Codex INS numbers (`500(ii)` -> `500ii`, `102`, `171`) and EU E-numbers (`e102`, `e171`).
   - `_NAME_INDEX`: Lowercased `common_label_name` and slash-separated synonyms (e.g., `"Erythrosine / Red No. 3"`).
2. During scanning, `match_ingredients_against_dataset(ingredients_text)` runs regex patterns to extract `INS` / `E-` codes and matches ingredient names.
3. `evaluate_dataset_permissions()` checks all 4 regulatory columns (`fssai_reference_status`, `usa_reference_status`, `eu_reference_status`, `australia_nz_code`) and raises a **Cross-Border Regulatory Alert** if any jurisdiction bans or revokes an additive (even if permitted locally).

---

## 6. Environment Variables Summary (`.env`)

| Variable | Local Default | Global / Cloud Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite:///backend/db/food_quality.db` | `postgresql://user:pass@db.supabase.co:5432/postgres` |
| `SUPABASE_DB_URL` | *(optional alias)* | Same as above |
| `MONGODB_URI` | `""` *(disabled, uses SQLite)* | `mongodb+srv://user:pass@cluster.mongodb.net/` |
| `MONGODB_DB_NAME` | `food_quality_db` | `food_quality_db` |
